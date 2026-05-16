# NovaBridge Technologies — Network Design Documentation

> **Phase 1 Project 3** — Subnet & Network Design Documentation  
> Designed by: Elliot | [GitHub Profile](https://github.com/)

---

## Table of Contents

1. [Company Overview](#company-overview)
2. [Design Objectives](#design-objectives)
3. [Network Diagram](#network-diagram)
4. [VLAN Design](#vlan-design)
5. [IP Address Plan](#ip-address-plan)
6. [DHCP Scope Plan](#dhcp-scope-plan)
7. [Static IP Assignments](#static-ip-assignments)
8. [Firewall ACL Rules](#firewall-acl-rules)
9. [VLAN & Switch Configuration](#vlan--switch-configuration)
10. [Design Decisions & Justifications](#design-decisions--justifications)
11. [Subnet Verification](#subnet-verification)
12. [Tools Used](#tools-used)

---

## Company Overview

**NovaBridge Technologies** is a fictional 50-person software company used as the scenario for this network design exercise. The goal is to design a segmented, secure, and scalable network from scratch — covering IP schema, VLANs, firewall zones, DMZ placement, and inter-VLAN access control.

| Department       | Staff Count | Network Requirements                                     |
|------------------|-------------|----------------------------------------------------------|
| Development      | 20          | Internet, internal Git/dev servers, SSH to server VLAN  |
| HR & Finance     | 10          | Internet, file server, isolated from Dev                 |
| IT & Operations  | 5           | Full access to all VLANs for management                  |
| Guest / Lobby    | 15 slots    | Internet only — no internal access whatsoever            |
| Server Room      | —           | Domain Controller, File Server, DHCP — static IPs only  |
| DMZ              | —           | Public-facing web server — isolated from internal VLANs  |

---

## Design Objectives

- Segment each department into its own VLAN to limit blast radius in the event of a breach
- Isolate HR & Finance data from Development — a compromised dev machine must not reach payroll systems
- Place the public-facing web server inside a DMZ, fully separated from the internal server VLAN
- Restrict Guest WiFi to internet-only with no route to any internal subnet
- Allow IT & Operations full management access across all VLANs
- Assign static IPs to all servers and infrastructure devices; use DHCP for workstations only
- Document every design decision with a written security justification

---

## Network Diagram

![NovaBridge Network Diagram](Network-design.png)

> Source file: [`NetworkDesign.drawio`](NetworkDesign.drawio) — open with [app.diagrams.net](https://app.diagrams.net) to edit.

The diagram shows:
- Edge Firewall as the single internet-facing device
- DMZ zone (VLAN 50) sitting between the firewall and the internal core switch
- Core Layer-3 switch fanning out to all department VLANs
- Server VLAN (40) with internal servers behind the core switch
- Guest VLAN (99) fully isolated with no routing to internal subnets

---

## VLAN Design

| VLAN ID | Name        | Purpose                                          | Colour Code |
|---------|-------------|--------------------------------------------------|-------------|
| 10      | Development | Engineering workstations and developer access    | Blue        |
| 20      | HR-Finance  | Sensitive business data — payroll, HR systems    | Red         |
| 30      | IT-Mgmt     | Sysadmin management traffic — full access scope  | Orange      |
| 40      | Servers     | Internal servers: DC, File, DHCP                 | Green       |
| 50      | DMZ         | Public-facing web server — isolated zone         | Grey        |
| 99      | Guest       | Visitor and contractor WiFi — internet only      | Light grey  |

All VLANs are trunked between the firewall and core switch using IEEE 802.1Q tagging. Access ports on each department switch carry only the assigned VLAN.

---

## IP Address Plan

> Full table: [`ip-plan/ip-address-plan.csv`](ip-plan/ip-address-plan.csv)

| VLAN | Name        | Network Address  | CIDR | Subnet Mask     | Broadcast      | Gateway       | Usable Range               | Max Hosts |
|------|-------------|------------------|------|-----------------|----------------|---------------|----------------------------|-----------|
| 10   | Development | 192.168.10.0     | /24  | 255.255.255.0   | 192.168.10.255 | 192.168.10.1  | 192.168.10.1 – .254        | 254       |
| 20   | HR-Finance  | 192.168.20.0     | /24  | 255.255.255.0   | 192.168.20.255 | 192.168.20.1  | 192.168.20.1 – .254        | 254       |
| 30   | IT-Mgmt     | 192.168.30.0     | /24  | 255.255.255.0   | 192.168.30.255 | 192.168.30.1  | 192.168.30.1 – .254        | 254       |
| 40   | Servers     | 192.168.40.0     | /24  | 255.255.255.0   | 192.168.40.255 | 192.168.40.1  | 192.168.40.1 – .254        | 254       |
| 50   | DMZ         | 192.168.50.0     | /24  | 255.255.255.0   | 192.168.50.255 | 192.168.50.1  | 192.168.50.1 – .254        | 254       |
| 99   | Guest       | 192.168.99.0     | /24  | 255.255.255.0   | 192.168.99.255 | 192.168.99.1  | 192.168.99.1 – .254        | 254       |

**Parent block:** `192.168.0.0/16` — carved into /24 subnets per VLAN.  
**Convention:** `.1–.49` reserved for static infrastructure (gateways, printers, APs). DHCP pools start from `.50`.

---

## DHCP Scope Plan

| VLAN | Name        | DHCP Pool               | Lease Time | Notes                            |
|------|-------------|-------------------------|------------|----------------------------------|
| 10   | Development | 192.168.10.50 – .200    | 8 hours    | Issued by DHCP server on VLAN 40 via relay |
| 20   | HR-Finance  | 192.168.20.50 – .100    | 8 hours    | Issued by DHCP server on VLAN 40 via relay |
| 30   | IT-Mgmt     | Static only             | —          | IT staff assign their own IPs    |
| 40   | Servers     | Static only             | —          | All servers use fixed IPs        |
| 50   | DMZ         | Static only             | —          | Web server has a fixed IP        |
| 99   | Guest       | 192.168.99.100 – .200   | 2 hours    | Short lease — high turnover      |

DHCP is served centrally from the Domain Controller (192.168.40.10) and relayed across VLANs using DHCP relay (IP helper-address on the core switch).

---

## Static IP Assignments

| Device                  | VLAN | IP Address      | Role                              |
|-------------------------|------|-----------------|-----------------------------------|
| Edge Firewall (VLAN 10) | 10   | 192.168.10.1    | Default gateway — Dev VLAN        |
| Edge Firewall (VLAN 20) | 20   | 192.168.20.1    | Default gateway — HR VLAN         |
| Edge Firewall (VLAN 30) | 30   | 192.168.30.1    | Default gateway — IT VLAN         |
| Edge Firewall (VLAN 40) | 40   | 192.168.40.1    | Default gateway — Server VLAN     |
| Edge Firewall (VLAN 50) | 50   | 192.168.50.1    | Default gateway — DMZ             |
| Edge Firewall (VLAN 99) | 99   | 192.168.99.1    | Default gateway — Guest VLAN      |
| Core Switch (mgmt)      | 30   | 192.168.30.2    | Layer-3 switch management IP      |
| Domain Controller       | 40   | 192.168.40.10   | Active Directory, DNS, DHCP       |
| DHCP Server             | 40   | 192.168.40.11   | DHCP relay target for all VLANs   |
| File Server             | 40   | 192.168.40.20   | SMB file shares (port 445)        |
| Web Server              | 50   | 192.168.50.10   | Public-facing site in DMZ         |

---

## Firewall ACL Rules

> Full table with detailed justifications: [`acl-rules/firewall-rules.md`](acl-rules/firewall-rules.md)

**Summary of key rules:**

| Source       | Destination  | Action              | Reason                                              |
|--------------|--------------|---------------------|-----------------------------------------------------|
| Dev (10)     | Internet     | Allow               | Devs need npm, GitHub, APIs                         |
| Dev (10)     | Servers (40) | Allow 22, 443       | SSH to dev servers, HTTPS to internal apps          |
| Dev (10)     | HR (20)      | **Deny all**        | No lateral access to sensitive business data        |
| HR (20)      | Internet     | Allow               | Cloud HR tools, email access                        |
| HR (20)      | Servers (40) | Allow 445, 443      | File share and internal app access                  |
| HR (20)      | Dev (10)     | **Deny all**        | No cross-department routing                         |
| IT (30)      | All VLANs    | Allow all           | Sysadmins require full management access            |
| Guest (99)   | Internet     | Allow 80, 443 only  | Web access only — no other protocols permitted      |
| Guest (99)   | All internal | **Deny all**        | Guests must never reach any internal resource       |
| Internet     | DMZ (50)     | Allow 80, 443       | Public web traffic to web server only               |
| DMZ (50)     | Servers (40) | **Deny all**        | Compromised web server cannot pivot to internal LAN |
| Internet     | All VLANs    | **Deny all**        | No unsolicited inbound connections to internal nets |

---

## VLAN & Switch Configuration

> Full configs: [`configs/core-switch.txt`](configs/core-switch.txt) | [`configs/vlan-config.txt`](configs/vlan-config.txt)

Planned configuration for the core Layer-3 switch using Cisco IOS syntax. No physical device is required — this represents the intended production configuration.

```
! Trunk uplink from core switch to edge firewall
interface GigabitEthernet0/1
  description Uplink-to-Firewall
  switchport mode trunk
  switchport trunk allowed vlan 10,20,30,40,50,99
  switchport trunk native vlan 999

! Inter-VLAN routing — SVI interfaces on core switch
interface Vlan10
  description Development
  ip address 192.168.10.1 255.255.255.0
  ip helper-address 192.168.40.11

interface Vlan20
  description HR-Finance
  ip address 192.168.20.1 255.255.255.0
  ip helper-address 192.168.40.11
```

---

## Design Decisions & Justifications

### Why a DMZ?

The public-facing web server (192.168.50.10) is exposed to the internet and is therefore the highest-risk device on the network. Placing it in a DMZ means that if an attacker compromises the web server, they land in the 192.168.50.0/24 subnet — which has no route to the internal server VLAN (192.168.40.0/24). The firewall enforces a hard deny between VLAN 50 and VLAN 40. Without a DMZ, a single RCE on the web server could give an attacker direct access to the Domain Controller.

### Why isolate HR & Finance from Development?

Developer machines are inherently high-risk endpoints. They run untrusted third-party code, have broad internet access, and are commonly targeted via supply chain attacks and malicious packages. A compromised developer machine should have zero network path to payroll data, employee records, or financial systems. VLAN segmentation enforced by firewall ACLs ensures this — even if a developer's laptop is fully compromised, the attacker cannot reach VLAN 20.

### Why static IPs on VLAN 40 (Servers)?

Servers require predictable, stable addresses because DNS records, firewall ACL rules, monitoring agents, and DHCP relay configurations all reference specific IPs. A DHCP-assigned server that gets a new IP after a lease expiry breaks DNS resolution, breaks ACL rules that reference the old IP, and creates alert noise in monitoring. Static assignment eliminates this risk entirely.

### Why is the Guest VLAN restricted to ports 80 and 443 only?

Allowing unrestricted internet access from the Guest VLAN would permit DNS tunnelling, VPN connections, and other protocols that could be used to exfiltrate data or maintain a covert channel. Restricting to HTTP/HTTPS only limits the guest network to basic web browsing while blocking most abuse vectors. A captive portal on the Guest SSID also provides basic accountability.

### Why is the native VLAN set to 999?

Setting the trunk native VLAN to an unused VLAN (999) is a security best practice that prevents VLAN hopping attacks. By default, untagged traffic on a trunk travels in the native VLAN. If the native VLAN were set to a production VLAN (e.g. VLAN 10), an attacker with physical switch access could craft double-tagged frames to inject traffic into that VLAN without going through the firewall.

### Why /24 for all subnets?

A /24 gives 254 usable hosts per VLAN — well above the maximum headcount in any single department. Using consistent /24 blocks across all VLANs keeps the IP scheme readable and easy to manage. The third octet directly maps to the VLAN ID (e.g. VLAN 10 = 192.168.**10**.0/24), making subnets immediately identifiable from an IP address alone.

---

## Subnet Verification

All subnets were verified using `ipcalc` on Linux. Screenshots of the tool output are in the `ipcalc-ss/` folder.

```
$ ipcalc 192.168.10.0/24
Address:   192.168.10.0
Netmask:   255.255.255.0 = 24
Wildcard:  0.0.0.255
Network:   192.168.10.0/24
HostMin:   192.168.10.1
HostMax:   192.168.10.254
Broadcast: 192.168.10.255
Hosts/Net: 254
```

| Screenshot | Subnet verified          |
|------------|--------------------------|
| ss1.png    | VLAN 10 — Development    |
| ss2.png    | VLAN 20 — HR & Finance   |
| ss3.png    | VLAN 30 — IT Management  |

> Remaining subnets (VLAN 40, 50, 99) follow identical /24 structure — verified with the same command substituting the network address.

---

## Tools Used

| Tool                    | Purpose                                    | Cost |
|-------------------------|--------------------------------------------|------|
| draw.io (diagrams.net)  | Network diagram — topology and zone layout | Free |
| ipcalc                  | Subnet calculation and verification        | Free |
| sipcalc                 | Binary subnet breakdown                    | Free |
| Google Sheets           | IP address plan table                      | Free |
| VS Code                 | Markdown authoring and Git commits         | Free |

---

*This project is part of a structured cybersecurity learning path — Phase 1: IT & Networking Fundamentals.*
