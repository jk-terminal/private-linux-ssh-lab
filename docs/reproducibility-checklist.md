# Reproduce safely in an expendable Fedora lab

**Status: this is a planned reproduction checklist, not an executed deployment.**

The standalone OpenSSH experiment described in the [evidence inventory](evidence-and-limitations.md) has already passed its separate rootless scope; it does not establish the Fedora-specific host controls or Tor transport acceptance below. Do not run these steps against operational machines. Use independently authorized disposable guests and synthetic identities only. The existing connectivity proof must remain separate from evidence produced by a new lab run.

## 0. Prepare isolated test targets

- [ ] Select two expendable Fedora guests with known local console access and a restorable snapshot. A third temporary client may exercise the mobile-role logic, but must not be called an actual cellular test.
- [ ] Obtain an official Fedora image and verify its signed checksum with the independently trusted publisher signing key. Pin image digest and package versions in the lab-only record.
- [ ] Start without external network attachment. Disable host shared folders, clipboard, host credential mounts, agent forwarding and public inbound forwarding. Use no existing operational keys, authorization stores, service identifiers or configuration.
- [ ] Establish the ordinary guest account, security policy and baseline OpenSSH state independently. Generate only disposable lab-specific identities inside the guests. Keep local key material out of this repository.
- [ ] Verify required guest packages: OpenSSH client/server, Python, systemd, policycoreutils, IP routing tools and SELinux port-query tooling. If evaluating Ansible, stage a separate local controller and reviewed read-only candidate. Package installation requires separate lab authorization.
- [ ] Record baseline listener count/address family, service/socket activation, config/unit hashes and SELinux mode/labels privately. Keep a rollback plan and local console before a native service transition.

## 1. Static validation is not native acceptance

The prior sanitized static validator required an unused high port and checked expected directives and independent public pins. Its existing toy tests passed, but it cannot validate the intended standard SSH port or actual SELinux port classification. Do not alter the validator's approved checks to make a different native deployment appear verified.

- [ ] Re-run the reviewed toy tests against their exact pinned source when that code is available; do not represent the test fixture as a production configuration.
- [ ] Check the exact source digest before entering any future Ansible preflight. A mismatch must stop before the candidate is used.
- [ ] If authorized, run the reviewed read-only candidate against an isolated guest only; pin the exact playbook, inventory and local test inputs. Check-mode and zero reported changes are necessary, but not sufficient for native deployment.
- [ ] Record syntax/runtime result separately from static tests. A future standard-port-specific Ansible role remains separately scoped work.

## 2. Native guest-only listener acceptance

Use guest-local synthetic parameters and inspect native tools. The examples below are read-only and intentionally refer to placeholder candidate paths; resolve them only inside the disposable guest.

```bash
getenforce
rpm -q openssh-server openssh-clients policycoreutils iproute systemd
systemctl is-active sshd.service
systemctl is-active sshd.socket
systemctl list-sockets --all --no-pager
semanage port -l
ss -H -ltn
sshd -t -f <SYNTHETIC_GUEST_CONFIG>
sshd -T -f <SYNTHETIC_GUEST_CONFIG>
systemd-analyze verify <REVIEWED_GUEST_UNIT>
```

- [ ] Verify SELinux Enforcing, the exact standard SSH port's existing permitted type, and no conflicting native listener or socket activation before deployment. HOLD if the expected label or free port cannot be independently confirmed.
- [ ] Review merged effective configuration in the appropriate connection context: ordinary synthetic account, public-key-only authentication, trusted host identity, no password or interactive-password authentication, no privileged login or forwarding, IPv4 loopback-only bind.
- [ ] Separately authorize the exact guest-only candidate unit and config. Do not modify a host's ordinary SSH daemon, real network rules or SELinux policy to make the test pass. If a guest-only transition is needed, record its original state and exact rollback scope.
- [ ] After authorized start, verify one expected dedicated IPv4 loopback listener, no wildcard or IPv6 bind, native SSH process context, no unexpected socket activation and retained SELinux enforcement.
- [ ] Demonstrate a positive synthetic pinned-host-key session and harmless constant-output command. Capture only local exit code and marker; do not publish key files or raw identities.
- [ ] Test wrong client key refusal, wrong pinned host identity refusal, forced password-only and interactive-password-only refusal, privileged login refusal and forwarding-request refusal while the positive authorized path stays healthy. Separately attempt direct nonloopback access within the isolated guest-only test segment and require it to fail without a new listener. Do not confuse timeout or listener failure with authentication refusal.
- [ ] Optional negative port-label demonstration only with separately approved expendable guest, actual label evidence and matching positive control. No SELinux permissive-mode, broad exception or relabeling workaround.

## 3. Private transport and cross-network tests

Local listener acceptance does not establish the full Tor route. Perform external transport tests only after separate authorization of the synthetic lab egress. No public inbound forwarding or host-device sharing is required. Never reuse a live service identifier or credential from another environment.

- [ ] Create disposable, separately scoped Tor service/client authorization and SSH identities under reviewed guest-only procedures. Verify that a private Tor service forwards to the intended loopback listener, rather than a wildcard listener.
- [ ] Test four independent directional authorized sessions: A → B, B → A, temporary client → A, temporary client → B.
- [ ] Verify unauthorized Tor client access fails; verify approved Tor client can reach a service but a wrong SSH client identity cannot authenticate. Keep the two layers separate in the evidence.
- [ ] Separately exercise guest-only revocation: remove only a synthetic Tor client authorization, perform its required controlled guest service restart, and verify the revoked client fails while another enrolled client still works. Exercise SSH client key revocation separately using fresh sessions. These are future tests; consult the [Tor Project client-authorization documentation](https://community.torproject.org/onion-services/advanced/client-auth/) for restart behavior, not a live-operation instruction.
- [ ] For an actual mobile test, use separately authorized disposable mobile-role credentials. Test Wi-Fi and cellular while the intended VPN remains active; disconnect and establish a fresh session after network change. Do not claim a virtual client proves cellular behavior.
- [ ] Reboot one disposable destination and prove that native services recover followed by a fresh authenticated connection. Reboot proof must include the new boot/session, not just enabled-unit status; record whether any owner unlock was required before the OS and services became available.
- [ ] Optional full VPN-outage test with a controlled isolated guest and owner approval: define expected denied leakage, safely remove only the synthetic VPN path, observe actual traffic/route behavior, restore it, and prove positive access again. Never interrupt a working operational connection for this demonstration.

## 4. Evidence and exact rollback

For each test, record a test ID, intended behavior, static or native check category, actual result, sanitized evidence summary and PASS/FAIL/HOLD/NOT_RUN. Track versions and digest of each sanitized public fixture or report. Keep raw endpoint data, actual config, private receipt hashes that could link environments and authentication material outside a public project.

- [ ] Stop only reviewed guest-created units and remove only verified guest-created artifacts within the recorded scope. Preserve unrelated guest services.
- [ ] Compare original and restored listener state, service/socket activation, file hashes, relevant security labels and SELinux enforcement. If exact rollback is uncertain, restore the disposable snapshot or destroy the guest rather than reuse it.
- [ ] Verify no public forwarding, retained isolation, and removal of disposable credentials.
- [ ] Repeat safe read-only checks to demonstrate the expected stable state and no further mutation required.
- [ ] Publish only a sanitized aggregate report and synthetic code that has been separately reviewed for privacy and reproducibility.

## Expected reporting template

| Test ID | Expected | Observed | Status | Evidence type |
| --- | --- | --- | --- | --- |
| Static candidate | Correct policy shape | Not run in new guest | NOT_RUN | Offline preflight |
| Native listener | Sole loopback bind with SELinux Enforcing | Not run | NOT_RUN | Native guest |
| Auth matrix | Authorized succeeds, unauthorized refused | Not run | NOT_RUN | Native guest |
| Network/boot | Fresh authenticated sessions after controlled changes | Not run | NOT_RUN | Transport/guest |
| Rollback | Original state restored or guest destroyed | Not run | NOT_RUN | Native guest |

The new lab is complete only when required results are actually observed and the rollback and remaining limits are documented. No static test, diagram, or prior operational success substitutes for that execution.
