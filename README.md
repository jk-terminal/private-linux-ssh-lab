# Private Linux SSH: Field Observations and a Repeatable Loopback Lab

**Reliable private remote access across network boundaries, with verified connection outcomes and a reproducible lab plan.**

This project grew from a practical infrastructure problem: two real private Fedora endpoints needed to reach each other, and a mobile client needed to administer both, even when available networks changed. Endpoint labels and topology are generalized to protect the underlying deployment. The design avoids creating a public-facing SSH port or relying on control of upstream network translation.

## What was demonstrated

| Acceptance check | Observed result |
| --- | --- |
| Endpoint A → Endpoint B | Authenticated SSH session passed |
| Endpoint B → Endpoint A | Authenticated SSH session passed |
| Mobile → Endpoint A | Authenticated SSH session passed |
| Mobile → Endpoint B | Authenticated SSH session passed |
| Mobile reconnect over cellular with VPN retained | Passed |
| One endpoint reboot and subsequent authenticated mobile access | Passed |

The underlying design uses Tor client-authenticated onion services and aims to deliver access to dedicated IPv4-loopback-only OpenSSH listeners. The native listener on Endpoint B was independently verified as loopback-only; Endpoint A's exact listener address and perimeter were not independently verified. The Tor client-auth identity, SSH client authentication key and trusted server host identity serve separate roles. SELinux enforcement was retained; encrypted system storage and WPA3 Wi-Fi were observed on the relevant endpoints.

No new public inbound forwarding was introduced for the tested private access path; this is a scoped deployment observation, not independent verification of either endpoint's complete exposure or upstream perimeter. An authenticated session demonstrates that a route worked under the tested conditions; it does not demonstrate immunity to every network, host or credential failure. The reboot was a point-in-time service-recovery exercise after the operating system became available, not a proof of unattended cold boot or high availability.

## Architecture and validation

- [Architecture and threat model](docs/architecture.md): logical paths, trust boundaries, security controls and tradeoffs.
- [Evidence and limitations](docs/evidence-and-limitations.md): observed tests, failure discoveries and outstanding verification.
- [Disposable lab reproduction checklist](docs/reproducibility-checklist.md): planned isolated reproduction, positive and negative tests, and rollback.

## Standalone reproducibility lab

A separate isolated configuration-assurance experiment used OpenSSH 10.0p2 in a disposable, rootless Debian x86_64 environment (not Fedora). It supplies a concrete, repeatable test of the configuration approach, independently of the private cross-network deployment:

- 25 effective configuration directives checked, not 25 independently tested runtime behaviors. Wildcard binding, a password-authentication directive and forwarding mutations passed native OpenSSH syntax validation but were refused by the lab's policy checker; malformed native syntax was refused by OpenSSH. The password mutation was configuration-only and no password login was attempted.
- A real loopback-only listener was verified. An unexpected disposable client key was denied; the approved disposable key authenticated without opening a remote session. A deliberately mismatched pinned host identity was refused before authentication (SSH exit 255, daemon public-key authentication event count unchanged). Local direct-TCP/IP forwarding and remote forwarding requests were refused.
- Cleanup was verified. All seven unit tests passed; the runtime evidence was reproduced byte-identically from a fresh archive on the same Debian x86_64 environment.

The complete [standalone lab](lab/README.md), including [source](lab/assure.py), [tests](lab/tests/test_assure.py) and [recorded result](lab/docs/result.json), is included in this repository. Run the following from the repository root as an ordinary user:

```bash
cd lab
python3 -B -m unittest discover -s tests -v
python3 -B assure.py --run-loopback-lab
```

The experiment was not a Fedora, SELinux, Tor or Ansible deployment, and did not reproduce the cross-network connection matrix.

## Current scope

The original connectivity tests are complete for the four directional routes above. The sanitized read-only preflight passed 23 toy tests. Separately, the rootless OpenSSH lab passed its scoped native checks and seven tests as described above. A fresh disposable Fedora deployment and end-to-end Ansible execution have **not** been completed. A full VPN-outage fail-closed exercise is also pending. This repository is a case study and carefully scoped validation plan, not a turnkey installer or a security certification.

## Engineering lessons

- Test the transport, identity and application layers independently.
- Inspect merged native SSH configuration rather than assuming a static file describes actual behavior.
- Treat SELinux port and process context as prerequisites, not controls to disable when deployment fails.
- Verify a fresh authenticated connection after network change or reboot; distinguish successful reconnect from uninterrupted sessions.
- Record exact scope, failure conditions and rollback before calling a design complete.

AI tools assisted with design exploration, implementation drafts, diagnostics and independent review. The evidence here distinguishes observed results from planned tests. All endpoints are abstract and no actual configuration, credential, address, or operational receipt is included. The included rootless lab provides repeatable local instructions and passed repeated same-environment execution; independent cross-environment validation has not been performed. The private cross-network results remain distinct from it, and an isolated Fedora/Tor deployment is still pending.

## License

Licensed under the [MIT License](LICENSE), including the bundled standalone assurance lab. The nested lab README and its manifest preserve the verified pre-release snapshot; the top-level license supersedes the earlier licensing-status note in that README. Third-party software retains its own licensing terms.
