# Firewall ACL Rules — NovaBridge Technologies

This document defines all inter-VLAN and perimeter firewall rules for the NovaBridge network design. Every rule includes an explicit justification. Rules are processed top-to-bottom; the final rule in each section is an implicit deny-all.

---

## Rule Conventions

| Symbol | Meaning                        |
|--------|--------------------------------|
| ALLOW  | Traffic is permitted           |
| DENY   | Traffic is silently dropped    |
| →      | Source to Destination direction |

Port references use TCP unless stated otherwise. "All" means all ports and protocols.

---

## Section 1 — Internet Perimeter Rules (Inbound)

Rules controlling traffic arriving from the internet toward internal networks.

| Rule # | Source     | Destination   | Port / Protocol | Action    | Justification                                                                 |
|--------|------------|---------------|-----------------|-----------|-------------------------------------------------------------------------------|
| 1      | Internet   | DMZ (50)      | 80, 443 TCP     | **ALLOW** | Public users must reach the web server. Only HTTP and HTTPS are permitted.     |
| 2      | Internet   | All VLANs     | Any             | **DENY**  | No unsolicited inbound connections to internal networks. Default deny inbound. |

---

## Section 2 — Internet Perimeter Rules (Outbound)

Rules controlling traffic leaving internal VLANs toward the internet.

| Rule # | Source       | Destination | Port / Protocol    | Action    | Justification                                                           |
|--------|--------------|-------------|--------------------|-----------|-------------------------------------------------------------------------|
| 3      | Dev (10)     | Internet    | 80, 443, 22 TCP    | **ALLOW** | Developers need web access, package managers (npm/pip), and GitHub SSH. |
| 4      | HR (20)      | Internet    | 80, 443 TCP        | **ALLOW** | Cloud HR platforms and email access over HTTPS.                         |
| 5      | IT (30)      | Internet    | 80, 443 TCP        | **ALLOW** | Security updates, vendor portals, documentation.                        |
| 6      | Servers (40) | Internet    | 80, 443 TCP        | **ALLOW** | OS updates and patching only. Outbound restricted to web traffic.       |
| 7      | DMZ (50)     | Internet    | 80, 443 TCP        | **ALLOW** | Web server may need to fetch external APIs or CDN content.              |
| 8      | Guest (99)   | Internet    | 80, 443 TCP        | **ALLOW** | Guests get basic web browsing only.                                     |
| 9      | Guest (99)   | Internet    | Any other port     | **DENY**  | Block DNS tunnelling, VPN protocols, and non-web traffic from guests.   |

---

## Section 3 — Inter-VLAN Rules (Development — VLAN 10)

| Rule # | Source   | Destination   | Port / Protocol | Action    | Justification                                                                                          |
|--------|----------|---------------|-----------------|-----------|--------------------------------------------------------------------------------------------------------|
| 10     | Dev (10) | Servers (40)  | 22 TCP          | **ALLOW** | Developers SSH into dev servers for deployments and testing.                                           |
| 11     | Dev (10) | Servers (40)  | 443 TCP         | **ALLOW** | Internal HTTPS access to self-hosted apps (e.g. GitLab, CI/CD dashboards).                            |
| 12     | Dev (10) | Servers (40)  | Any other       | **DENY**  | Developers do not need raw database access, RDP, or other server protocols.                            |
| 13     | Dev (10) | HR (20)       | Any             | **DENY**  | Developer machines are high-risk endpoints. No path to payroll or employee data under any condition.   |
| 14     | Dev (10) | IT (30)       | Any             | **DENY**  | Developers do not need access to management infrastructure.                                            |
| 15     | Dev (10) | DMZ (50)      | Any             | **DENY**  | No developer machine should connect directly into the DMZ.                                             |
| 16     | Dev (10) | Guest (99)    | Any             | **DENY**  | No cross-VLAN access to the guest segment.                                                             |

---

## Section 4 — Inter-VLAN Rules (HR & Finance — VLAN 20)

| Rule # | Source  | Destination   | Port / Protocol | Action    | Justification                                                                                              |
|--------|---------|-----------------|-----------------|-----------|------------------------------------------------------------------------------------------------------------|
| 17     | HR (20) | Servers (40)  | 445 TCP         | **ALLOW** | SMB file share access to the file server (192.168.40.20) for shared documents.                            |
| 18     | HR (20) | Servers (40)  | 443 TCP         | **ALLOW** | HTTPS access to internal HR applications hosted on the server VLAN.                                       |
| 19     | HR (20) | Servers (40)  | Any other       | **DENY**  | HR staff do not require SSH, RDP, or database access to servers.                                          |
| 20     | HR (20) | Dev (10)      | Any             | **DENY**  | HR machines must not communicate with developer workstations — no legitimate business need exists.         |
| 21     | HR (20) | IT (30)       | Any             | **DENY**  | HR should not reach management infrastructure directly.                                                    |
| 22     | HR (20) | DMZ (50)      | Any             | **DENY**  | No HR machine should route into the DMZ segment.                                                          |
| 23     | HR (20) | Guest (99)    | Any             | **DENY**  | No cross-VLAN access to the guest segment.                                                                 |

---

## Section 5 — Inter-VLAN Rules (IT & Management — VLAN 30)

| Rule # | Source  | Destination  | Port / Protocol | Action    | Justification                                                                                              |
|--------|---------|--------------|-----------------|-----------|-----------------------------------------------------------------------------------------------------------  |
| 24     | IT (30) | Dev (10)     | Any             | **ALLOW** | IT manages developer workstations — patching, imaging, helpdesk access.                                    |
| 25     | IT (30) | HR (20)      | Any             | **ALLOW** | IT manages HR workstations. Access is administrative, not data-oriented.                                   |
| 26     | IT (30) | Servers (40) | Any             | **ALLOW** | Full server management — RDP, SSH, monitoring agents, backup tools.                                        |
| 27     | IT (30) | DMZ (50)     | 22, 443 TCP     | **ALLOW** | IT manages the web server via SSH and HTTPS admin panels.                                                  |
| 28     | IT (30) | Guest (99)   | Any             | **ALLOW** | IT manages the guest WiFi controller and captive portal.                                                   |

> IT & Management VLAN has intentionally broad access. Access to this VLAN must be tightly controlled — only IT staff devices should be assigned VLAN 30 ports. Multi-factor authentication is required for all IT admin accounts.

---

## Section 6 — Inter-VLAN Rules (Server VLAN — VLAN 40)

| Rule # | Source       | Destination  | Port / Protocol | Action    | Justification                                                                                      |
|--------|--------------|--------------|-----------------|-----------|----------------------------------------------------------------------------------------------------|
| 29     | Servers (40) | Dev (10)     | Any             | **DENY**  | Servers do not initiate connections to workstations. Deny by default.                              |
| 30     | Servers (40) | HR (20)      | Any             | **DENY**  | Same principle — servers respond, they do not initiate.                                            |
| 31     | Servers (40) | DMZ (50)     | Any             | **DENY**  | Internal servers must not communicate with the DMZ segment.                                        |
| 32     | Servers (40) | Guest (99)   | Any             | **DENY**  | No server-initiated traffic to the guest segment.                                                  |

---

## Section 7 — Inter-VLAN Rules (DMZ — VLAN 50)

| Rule # | Source   | Destination   | Port / Protocol | Action    | Justification                                                                                                       |
|--------|----------|---------------|-----------------|-----------|---------------------------------------------------------------------------------------------------------------------|
| 33     | DMZ (50) | Servers (40)  | Any             | **DENY**  | This is the most critical DMZ rule. If the web server is compromised, the attacker must not reach the internal LAN. |
| 34     | DMZ (50) | Dev (10)      | Any             | **DENY**  | DMZ has no legitimate need to reach developer workstations.                                                         |
| 35     | DMZ (50) | HR (20)       | Any             | **DENY**  | Absolute isolation of DMZ from HR data.                                                                             |
| 36     | DMZ (50) | IT (30)       | Any             | **DENY**  | DMZ cannot initiate connections to management infrastructure.                                                       |
| 37     | DMZ (50) | Guest (99)    | Any             | **DENY**  | No cross-segment DMZ routing.                                                                                       |

---

## Section 8 — Inter-VLAN Rules (Guest — VLAN 99)

| Rule # | Source     | Destination  | Port / Protocol | Action    | Justification                                                                               |
|--------|------------|--------------|-----------------|-----------|-------------------------------------------------------------------------------------------  |
| 38     | Guest (99) | Dev (10)     | Any             | **DENY**  | Guests are untrusted. Absolute isolation from all internal VLANs.                           |
| 39     | Guest (99) | HR (20)      | Any             | **DENY**  | Guests must never reach sensitive business data under any circumstance.                     |
| 40     | Guest (99) | IT (30)      | Any             | **DENY**  | Guests must not reach management infrastructure.                                            |
| 41     | Guest (99) | Servers (40) | Any             | **DENY**  | No guest access to internal servers.                                                        |
| 42     | Guest (99) | DMZ (50)     | Any             | **DENY**  | Guests access the web server via the internet — not through an internal route to the DMZ.   |

---

## Default Policy

The firewall operates on a **default-deny** policy for all inter-VLAN traffic. Any traffic not explicitly permitted by a rule above is silently dropped. This ensures that new devices or new VLANs added in the future are isolated by default until rules are explicitly created for them.

---

*Document maintained as part of the NovaBridge Technologies network design project.*
