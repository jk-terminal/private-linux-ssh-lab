# Architecture and threat model

## Logical topology

The intended architecture avoids requiring direct public inbound SSH. Tor client-authenticated onion services deliver private transport connections to OpenSSH listeners, with dedicated IPv4-loopback binding as the target configuration. Endpoint B's native listener was independently verified as loopback-only. Endpoint A's exact listener address and perimeter were not independently verified. SSH performs its own host and client authentication end to end.

```mermaid
flowchart LR
  subgraph Clients["Authorized client roles"]
    A1["Fedora A"]
    B1["Fedora B"]
    M["Mobile"]
  end

  subgraph Transport["Logical private transport"]
    V["Client outbound VPN path"]
    T["Tor client-authenticated transport"]
    V --> T
  end

  subgraph DestinationA["Fedora A destination"]
    TA["Private onion service"]
    SA["OpenSSH: loopback intended; actual bind unverified"]
    TA --> SA
  end

  subgraph DestinationB["Fedora B destination"]
    TB["Private onion service"]
    SB["OpenSSH: loopback verified"]
    TB --> SB
  end

  A1 --> V
  B1 --> V
  M --> V
  T --> TA
  T --> TB
```

The transport box is a logical representation of the client-side connection stages. It is not a single shared VPN device, router, physical network, or SSH termination point. Each client uses its own appropriate private route. The exact upstream NAT topology is unknown and is not inferred by this diagram.

The verified application-layer route matrix is separate from transport design:

```mermaid
flowchart LR
  A["Endpoint A"]
  B["Endpoint B"]
  M["Mobile client"]
  A -->|"SSH authenticated"| B
  B -->|"SSH authenticated"| A
  M -->|"SSH authenticated"| A
  M -->|"SSH authenticated"| B
```

## Identity and boundaries

Distinct cryptographic identities serve different purposes:

1. **Tor client authorization** controls which enrolled clients may access the private onion service. This is not a replacement for SSH application authentication. See the [Tor Project client-authorization documentation](https://community.torproject.org/onion-services/advanced/client-auth/).
2. **SSH client authentication** authorizes a client session to the intended ordinary account under the server's accepted-key policy.
3. **SSH server identity** is independently trusted by the client through host-key verification. A transport connection does not waive host verification.

Private keys, actual service identifiers and client enrollment records must remain separate and owner-controlled. The two credential systems are distinct authorization gates, but credentials stored on a single enrolled device are not independent compromise factors: an attacker controlling that device may acquire both. The receiving SSH process sees its local transport peer rather than the original remote network address, so origin-IP attribution is limited; correlate authorized client identities and carefully scoped operational evidence instead. The public architecture omits actual addresses and material.

Endpoint B's dedicated listener was independently verified as IPv4-loopback-only. Endpoint A's exact bind and perimeter remain unverified. Native systemd service execution on the verified deployment preserves the operating system's security transition. SELinux remained Enforcing during the tested deployment. No new public inbound forwarding was introduced for this path; the complete exposure of unrelated services and upstream network policy was not independently audited. Relevant policy and inspection concepts are described in the Fedora Project's [SELinux configuration](https://fedoraproject.org/wiki/SELinux/Config) and [semanage](https://fedoraproject.org/wiki/SELinux/semanage) documentation. OpenSSH's [sshd_config manual](https://man.openbsd.org/sshd_config.5) defines listener and authentication policy, but the installed version's effective configuration must be independently inspected. The public case study does not assert that every other listener or application on the endpoints was independently assessed.

## Threat model

**Protected assets:** remote administrative access, endpoint integrity and the confidentiality of locally stored data and authorization material.

**Trust assumptions:** the endpoint OS, verified service configuration and enrolled client devices remain trusted. The operator independently controls authentication material. The VPN and Tor paths provide different network and transport properties; neither is a guarantee of anonymity or comprehensive protection.

| Threat or failure mode | Relevant design control | Boundary of evidence |
| --- | --- | --- |
| Unsolicited public connection attempts | No new direct public SSH forwarding introduced for the tested path; dedicated loopback binding intended | Private path demonstrated; Endpoint B bind verified, Endpoint A bind and perimeter unverified; no complete exposure audit |
| Unauthorized service access | Tor client authentication before reaching the private service | Approved routes tested; comprehensive negative authorization exercise remains pending |
| Unauthorized SSH login or server impersonation | Distinct SSH client credentials and independently trusted server identity | Successful authorized sessions tested; full wrong-key/password/host-pin negative matrix planned |
| Network change or uncertain upstream NAT | Outbound private transport rather than reliance on public inbound translation | Successful tested reconnects; upstream NAT depth not established; no seamless session guarantee |
| VPN transport interruption | Existing VPN protections retained | Full fail-closed outage test not performed |
| Host-policy incompatibility | SELinux Enforcing and native service execution; explicit port-label prerequisite | Known configuration/label failures were resolved without disabling enforcement; authorized administrators and trusted OS compromise are not excluded by this observation |
| Physical loss or offline disk access | LUKS-backed system storage observed on Fedora endpoints | Does not defend an already-unlocked authorized session; no full physical attack test |
| Local wireless access | WPA3 observed on the relevant Wi-Fi configuration | Does not establish behavior of every future network or prove endpoint security |
| Compromised enrolled client or unlocked endpoint | Identity separation, restricted authorization and independent service boundaries | Defense in depth only; compromise of trusted endpoints or their unlocked credentials remains a material risk, not something these controls prove prevented |

## Design tradeoffs

- Tor client authorization and SSH authentication create separate access checks compared with direct inbound SSH, not independent compromise factors. They increase setup complexity, connection latency and dependency on the private transport; Tor relays, introduction/rendezvous paths or local services can be unavailable.
- Outbound connectivity allows the tested private route without introducing a public inbound forwarding rule. It does not prove the exact upstream network topology or guarantee availability during network or provider outages.
- Native service supervision helps recovery after a reboot. One successful reboot establishes that case only, after the OS was available; it does not establish unattended cold-boot unlock, uninterrupted operation or a formal availability target.
- Enforcing host security policy can expose deployment mistakes early. A read-only syntax pass is not sufficient proof of a correct native bind or authorization.
- Encrypted storage and a private wireless security mode contribute to defense in depth. Neither substitutes for secured credentials, patched software or trust in a current unlocked session.

## Alternatives considered

| Approach | Useful properties | Engineering tradeoff |
| --- | --- | --- |
| Plain WireGuard | Direct encrypted network tunnels; typically attractive when peer connectivity is manageable | Reachable peers or a separately managed relay, key/routing configuration and NAT behavior still need engineering; not every network permits a direct tunnel |
| Managed mesh VPN | Coordinated discovery, NAT traversal and relay fallback reduce operational setup | Adds a coordination/control-plane relationship and policy/service dependencies. Some paths may remain usable during a control-plane interruption; this depends on the implementation |
| Client-authenticated Tor onion service plus SSH | Application-specific private service without an inbound public SSH forwarding rule | Extra transport latency, layered authentication and additional troubleshooting; relay/service availability can fail. No claim of anonymity, leakproof kill switch or HA |

The Tor-based design was selected for an application-specific private access path when upstream inbound translation and routing are outside the operator's control. The exact number of upstream NAT layers is unverified and not required for an outbound Tor path to work, provided the required transport itself is available. No benchmark comparing alternatives was performed.

Reference context: [WireGuard quick start](https://www.wireguard.com/quickstart/), [managed mesh example: control and data planes](https://tailscale.com/docs/concepts/control-data-planes), and [Tor Project onion-service overview](https://community.torproject.org/onion-services/overview/). These are architecture references, not identification of a deployed VPN provider.

The included [rootless OpenSSH lab](../lab/README.md) reproduces scoped listener and authentication behavior separately. The next practical transport milestone is a disposable isolated Fedora/Tor guest reproduction. See [the checklist](reproducibility-checklist.md) for the separation between already-completed static checks and proposed native acceptance.
