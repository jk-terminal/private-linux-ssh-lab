"""Disposable Linux OpenSSH configuration assurance, not host deployment."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import shutil
import signal
import socket
import subprocess
import tempfile
import time

class Refusal(RuntimeError):
    pass

def require(ok,category):
    if not ok:
        raise Refusal(category)

REQUIRED={
    "addressfamily":"inet","pubkeyauthentication":"yes","authenticationmethods":"publickey",
    "passwordauthentication":"no","kbdinteractiveauthentication":"no","permitrootlogin":"no",
    "disableforwarding":"yes","allowtcpforwarding":"no","allowagentforwarding":"no",
    "x11forwarding":"no","gatewayports":"no","permittunnel":"no","permittty":"no",
    "maxsessions":"0","permituserenvironment":"no","usepam":"no","usedns":"no",
    "strictmodes":"yes","authorizedkeyscommand":"none","authorizedprincipalscommand":"none",
}

def effective_failures(text,port,user,hostkey,authorized):
    """Check exactly one effective value per required directive, no input echo."""
    fields={}
    for line in text.splitlines():
        if not line.strip(): continue
        parts=line.split(None,1)
        if len(parts)==2:
            fields.setdefault(parts[0].lower(),[]).append(parts[1])
    expected={**REQUIRED,"port":str(port),"listenaddress":f"127.0.0.1:{port}",
              "allowusers":user,"hostkey":str(hostkey),"authorizedkeysfile":str(authorized)}
    return sorted(k for k,v in expected.items() if fields.get(k)!=[v])

def available(name):
    path=shutil.which(name)
    require(path is not None,"missing-required-program")
    return path

def proc(args,timeout=5,**kwargs):
    return subprocess.run(args,capture_output=True,timeout=timeout,**kwargs)

def terminate(p):
    if p is None or p.poll() is not None: return
    try: os.killpg(p.pid,signal.SIGTERM)
    except ProcessLookupError: pass
    try: p.wait(timeout=3)
    except subprocess.TimeoutExpired:
        try: os.killpg(p.pid,signal.SIGKILL)
        except ProcessLookupError: pass
        p.wait(timeout=3)

def config(folder,port,user):
    return f"""Port {port}
ListenAddress 127.0.0.1
AddressFamily inet
HostKey {folder/'host'}
PidFile {folder/'pid'}
AuthorizedKeysFile {folder/'allow.pub'}
AuthorizedKeysCommand none
AuthorizedPrincipalsCommand none
UsePAM no
UseDNS no
PubkeyAuthentication yes
AuthenticationMethods publickey
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
AllowUsers {user}
DisableForwarding yes
AllowTcpForwarding no
AllowAgentForwarding no
X11Forwarding no
GatewayPorts no
PermitTunnel no
PermitTTY no
PermitUserEnvironment no
StrictModes yes
MaxSessions 0
LogLevel VERBOSE
ForceCommand /bin/false
"""

def run_lab():
    require(os.geteuid()!=0,"run-unprivileged")
    sshd,ssh,keygen,ss=(available(n) for n in ("sshd","ssh","ssh-keygen","ss"))
    user=pwd.getpwuid(os.getuid()).pw_name
    require(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_-]{0,31}",user) is not None,"unsupported-local-account")
    ver=proc([sshd,"-V"])
    match=re.search(rb"OpenSSH_[0-9.]+p[0-9]+",ver.stdout+ver.stderr)
    require(match is not None,"version-unrecognized")
    with tempfile.TemporaryDirectory(prefix="ssh-assurance-") as t:
        folder=Path(t)
        for name in ("host","allow","deny"):
            result=proc([keygen,"-q","-t","ed25519","-N","","-C","disposable-lab","-f",str(folder/name)])
            require(result.returncode==0,"key-generation-refused")
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            port=sock.getsockname()[1]
        valid=config(folder,port,user)
        parsed=[]
        for name,contents,expect in (
            ("valid",valid,[]),
            ("wildcard-listener",valid.replace("ListenAddress 127.0.0.1","ListenAddress 0.0.0.0"),["listenaddress"]),
            ("password-enabled",valid.replace("PasswordAuthentication no","PasswordAuthentication yes"),["passwordauthentication"]),
            ("forwarding-enabled",valid.replace("DisableForwarding yes","DisableForwarding no").replace("AllowTcpForwarding no","AllowTcpForwarding yes"),["allowtcpforwarding","disableforwarding"]),
            ("syntax-error",valid+"\nNotAValidDirective yes\n",None),
        ):
            path=folder/(name+".conf")
            path.write_text(contents)
            pre=proc([sshd,"-t","-f",str(path)])
            if expect is None:
                require(pre.returncode!=0,"syntax-negative-unexpected-pass")
                parsed.append({"candidate":name,"syntax":"refused","policy":"not-run","activated":False})
                continue
            require(pre.returncode==0,"syntax-refused")
            result=proc([sshd,"-T","-f",str(path)])
            require(result.returncode==0,"effective-config-refused")
            failure=effective_failures(result.stdout.decode("ascii"),port,user,folder/"host",folder/"allow.pub")
            require(failure==expect,"unexpected-policy-result")
            parsed.append({"candidate":name,"syntax":"pass","policy":"refused" if failure else "pass",
                           "mismatched_fields":failure,"activated":name=="valid"})
        path=folder/"valid.conf"
        require(path.read_bytes()==valid.encode(),"valid-candidate-changed")
        known=folder/"known_hosts"
        known.write_text(f"[127.0.0.1]:{port} "+(folder/"host.pub").read_text())
        wrong_host=folder/"wrong_known_hosts"
        wrong_host.write_text(f"[127.0.0.1]:{port} "+(folder/"deny.pub").read_text())
        log=folder/"daemon.log"
        def current():
            require(log.stat().st_size<=65536,"capture-cap")
            return log.read_bytes()
        def client(key,mode,host_pin=known):
            return [ssh,"-F","/dev/null","-p",str(port),"-T","-o","BatchMode=yes","-o","ConnectTimeout=3",
                   "-o","StrictHostKeyChecking=yes","-o",f"UserKnownHostsFile={host_pin}","-o","GlobalKnownHostsFile=/dev/null",
                   "-o","IdentitiesOnly=yes","-o","IdentityAgent=none","-o","PreferredAuthentications=publickey",
                   "-o","ProxyCommand=none","-o","ProxyJump=none","-o","ControlMaster=no","-o","ExitOnForwardFailure=yes",
                   "-i",str(folder/key),*mode,f"{user}@127.0.0.1"]
        daemon=None
        try:
            with log.open("wb") as stream:
                daemon=subprocess.Popen([sshd,"-D","-e","-f",str(path)],stdout=subprocess.DEVNULL,
                                        stderr=stream,start_new_session=True)
                for _ in range(40):
                    if daemon.poll() is not None or b"Server listening on 127.0.0.1" in current(): break
                    time.sleep(.1)
                require(daemon.poll() is None and b"Server listening on 127.0.0.1" in current(),"listener-refused")
                listener=proc([ss,"-H","-ltn","sport","=",f":{port}"])
                require(listener.returncode==0,"ss-refused")
                rows=listener.stdout.decode("ascii").splitlines()
                require(len(rows)==1 and rows[0].split()[3]==f"127.0.0.1:{port}","listener-not-exact-loopback")
                # Wrong host pin must refuse before any key-auth event occurs.
                def auth_count():
                    return sum(line.startswith((b"Accepted publickey ",b"Failed publickey ")) for line in current().splitlines())
                prior=auth_count()
                mismatch=proc(client("allow",["-N"],wrong_host),timeout=6)
                require(mismatch.returncode==255 and b"Host key verification failed" in mismatch.stderr
                        and auth_count()==prior,"host-pin-mismatch-not-proven")
                denied=proc(client("deny",["-N"]),timeout=6)
                require(denied.returncode==255 and b"Permission denied" in denied.stderr
                        and b"Failed publickey " in current(),"unexpected-key-denial")
                with open(os.devnull,"wb") as sink:
                    approved=subprocess.Popen(client("allow",["-N"]),stdin=subprocess.DEVNULL,stdout=sink,stderr=sink,start_new_session=True)
                    try:
                        for _ in range(40):
                            if b"Accepted publickey " in current() or approved.poll() is not None: break
                            time.sleep(.1)
                        require(b"Accepted publickey " in current(),"approved-key-not-accepted")
                    finally: terminate(approved)
                # Approved key still cannot initiate direct-tcpip or remote listener.
                direct=proc(client("allow",["-W",f"127.0.0.1:{port}"]),input=b"",timeout=6)
                require(direct.returncode!=0 and b"administratively prohibited" in direct.stderr,
                        "direct-forward-not-proven-denied")
                remote=proc(client("allow",["-N","-R",f"127.0.0.1:0:127.0.0.1:{port}"]),timeout=6)
                require(remote.returncode!=0 and b"remote port forwarding failed" in remote.stderr,
                        "remote-forward-not-proven-denied")
        finally: terminate(daemon)
        require(daemon is not None and daemon.poll() is not None,"daemon-not-reaped")
        with socket.socket() as check:
            check.settimeout(.3)
            require(check.connect_ex(("127.0.0.1",port))!=0,"listener-still-reachable")
        result={"openssh":match.group().decode(),"preflight":parsed,"runtime":{
                "exact_loopback_listener":"pass","mismatched_pinned_host_key":"denied-before-auth","unknown_generated_key":"denied","approved_generated_key":"authenticated-no-session",
                "direct_tcpip_forward":"denied","remote_tcpip_forward":"denied"},
                "cleanup":"owned processes reaped, listener unreachable, private temporary directory removed",
                "scope":"unprivileged disposable OpenSSH, no production config, no Fedora SELinux or Tor validation"}
    return result

if __name__=="__main__":
    parser=argparse.ArgumentParser(description="Disposable loopback SSH configuration assurance.")
    parser.add_argument("--run-loopback-lab",action="store_true",required=True)
    parser.parse_args()
    try:
        result=run_lab()
    except Refusal as exc:
        print(json.dumps({"status":"refused","category":str(exc)}))
        raise SystemExit(2) from None
    except (OSError,ValueError,subprocess.SubprocessError):
        print(json.dumps({"status":"refused","category":"environment-or-timeout"}))
        raise SystemExit(2) from None
    print(json.dumps(result,sort_keys=True,indent=2))
