# Evidence and limitations

**Evidence checkpoint:** December 2026  
**Scope:** two Fedora endpoint roles and a mobile SSH client. The labels represent real observed private endpoint roles in generalized form, not fictional observations or disclosed identifiers.

This inventory distinguishes a real authenticated session, an observed control state, an offline toy test, and a future validation exercise. It contains aggregate observed results supported by retained owner-run evidence only, not raw logs or original receipt contents. Readers cannot independently reproduce the private operational route observations from this draft. The completed rootless OpenSSH lab is included separately; fresh disposable Fedora/Tor reproduction remains pending.

## Observed application-layer connectivity

| Test ID | Direction | Verified outcome |
| --- | --- | --- |
| C1 | Fedora A → Fedora B | Authenticated private SSH session |
| C2 | Fedora B → Fedora A | Authenticated private SSH session |
| C3 | Mobile → Fedora A | Authenticated private SSH session; cellular access with VPN retained independently verified |
| C4 | Mobile → Fedora B | Authenticated private SSH session over Wi-Fi and cellular with VPN retained |
| C5 | Mobile network change | Disconnected/reconnected and established a fresh session under the tested VPN conditions |
| C6 | Fedora B reboot | Persistent private services started automatically; fresh mobile authentication succeeded in the new boot |

These were actual point-in-time session outcomes. There is no claim that an existing TCP connection migrated uninterrupted across network changes, that a cold boot completes without owner unlock, or that the private path remains available during every outage.

## Observed control state

| Control | Evidence category | Limit |
| --- | --- | --- |
| Dedicated Tor client-authenticated private service | Configured service and successful authorized routes | Separate invalid Tor-client authorization test not performed |
| Endpoint B: loopback-only dedicated SSH listener | Native listener verification on Endpoint B | Endpoint A's exact bind and perimeter were not independently verified; no broad assertion about unrelated services |
| No new public inbound port forwarding introduced for the tested path | Scoped deployment observation | Endpoint exposure, upstream NAT depth and router configuration were not independently established |
| Tor client-auth, SSH client and server identities separate | Reviewed design and enrollment | No disclosure of key material or real identifiers; co-located credentials are not independent compromise factors |
| Fedora SELinux Enforcing on both endpoints | Observed mode during successful implementation | No comprehensive policy/escape audit |
| LUKS-backed root/home storage on both Fedora endpoints | Observed active storage mappings | Not a claim that every partition or unlocked session is encrypted/protected |
| WPA3 Wi-Fi on relevant endpoints | Observed Wi-Fi configuration | Not a guarantee about every network |
| VPN retained during tested reconnects | Observed route behavior | Full VPN-loss fail-closed behavior not tested |

## Offline validation evidence

The existing sanitized read-only candidate validated the expected configuration shape and two distinct public-pin inputs with 23/23 toy tests passing. It used synthetic inputs and no live socket, authentication store or actual credentials. This draft does not bundle the original validator or claim a fresh Ansible run.

Important scope mismatch: that candidate only accepts an unused dedicated high port and checks the static configuration shape. It does not classify SELinux port types and does not cover the intended standard-SSH-port native deployment. The planned disposable lab must separately verify the native standard port and actual effective configuration. A static candidate PASS must not be cited as native port acceptance.

## Separate standalone OpenSSH assurance lab

This reproducible experiment is distinct from the prior operational route tests and the high-port Ansible static candidate. It ran with disposable identities in a rootless Debian x86_64 environment using OpenSSH 10.0p2 (not Fedora). It did not involve the private Tor transport, Fedora SELinux policy, or Ansible.

| Check | Observed result |
| --- | --- |
| Effective policy | 25 effective configuration directives passed; not 25 live behaviors |
| Syntax-valid wildcard binding mutation | Refused by the lab policy checker, never launched |
| Syntax-valid password-authentication directive mutation | Refused by the lab policy checker, never launched; no password attempt |
| Syntax-valid forwarding mutation | Refused by the lab policy checker, never launched |
| Malformed native configuration | Native syntax refused |
| Actual listener | Loopback-only bind verified using native socket inspection |
| Unexpected disposable SSH key | Authentication denied |
| Approved disposable SSH key | Authentication passed without opening a remote session |
| Deliberately mismatched pinned host identity | SSH exit 255 before authentication; daemon public-key authentication event count unchanged |
| Local direct-TCP/IP / remote forwarding | Both refused |
| Created fixture cleanup | Verified |
| Automated unit tests | 7 of 7 passed |
| Fresh archive repeat | Runtime evidence reproduced byte-identically on same Debian x86_64 environment |

A focused mutation experiment removed only the required password-authentication policy guard from a disposable copy; the expected forwarding/password-drift unit test failed. The original source was unchanged and passed. This demonstrates sensitivity to one guard removal, not comprehensive mutation testing.

This demonstrates actual native behavior beyond static text validation, within the limited environment above. It is not an independent reproduction of the Fedora private transport design or a comprehensive authorization matrix. The completed standalone lab is included under [lab/](../lab/README.md) with its [recorded result](../lab/docs/result.json).

## Troubleshooting lessons

1. A validation assumption about effective-configuration keyword case caused a false refusal. The fix was to normalize the native output parser while retaining the intended policy comparisons. The lesson: validate actual native output semantics rather than presentation formatting.
2. A proposed nonstandard SSH listener port conflicted with SELinux policy. Endpoint B's working design used the already permitted standard SSH port with verified loopback binding and kept SELinux Enforcing. The lesson: inspect the actual port type and process transition before a native bind, rather than attempting to bypass security enforcement.
3. Service enablement and route authentication are different evidence. The reboot exercise verified one actual automatic recovery and fresh connection rather than treating enabled units as proof.

## Not established

- Full VPN failure and correlated fail-closed behavior; no leakproof kill-switch claim.
- Independent verification of Endpoint A's exact listener binding and perimeter.
- Exhaustive deployed-path negative Tor client-auth, wrong SSH key, wrong pinned host identity, direct nonloopback refusal, and SSH authentication/forwarding acceptance (the included rootless experiment verifies only its own scoped negatives). Separate revocation and post-restart refusal exercises remain proposed.
- Upstream NAT or carrier-network translation depth.
- Network, OS, Tor or OpenSSH vulnerability audit; no claim that SELinux shields data from an authorized administrator or that LUKS protects the contents of an already unlocked host.
- Uninterrupted TCP session migration or long-duration availability/latency targets.
- Fresh disposable Fedora guest reproduction and actual Ansible syntax/runtime acceptance. The separate rootless OpenSSH experiment is not a substitute.
- Cold disaster recovery of the private access design.

The project therefore establishes scoped operational connectivity and configuration lessons, not an exhaustive security guarantee. No claim should be expanded without a corresponding newly executed test and recorded evidence.
