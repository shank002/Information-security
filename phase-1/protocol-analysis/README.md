# Protocol Traffic Capture & Analysis

> **Phase 1 — Project 1** | IT & Networking Fundamentals  
> Tools: Wireshark · tcpdump · Python · Scapy · Paramiko

---

## Overview

This project captures and manually dissects live network traffic across 4 core protocols using `tcpdump` and Wireshark. For each protocol, traffic was generated using custom Python simulator scripts, captured to `.pcap` files, and analysed packet-by-packet to document exactly what happens at each layer of the network stack.

The goal is not just to prove the tools work — but to explain *why* each protocol behaves the way it does, what security implications exist, and what an analyst would look for in a real capture.

---

## Protocols Covered

| Protocol     | Port(s)    | Transport | Key Finding                                              |
|--------------|------------|-----------|----------------------------------------------------------|
| DNS          | 53         | UDP       | Queries and responses are plaintext — fully readable in capture |
| HTTP vs HTTPS| 80 / 443   | TCP       | HTTP credentials visible in plaintext; HTTPS payload is encrypted |
| DHCP         | 67 / 68    | UDP       | Full DORA exchange captured — broadcast-based IP assignment |
| SSH          | 22         | TCP       | Handshake metadata visible; session payload fully encrypted |

---

## Project Structure

```
phase1/project-1-traffic-analysis/
│
├── dns/
│   ├── dns-simulator.py          # Python script to generate A, MX, TXT, AAAA, NS queries
│   ├── tcpdump-save/
│   │   └── dns_capture.pcap      # Raw capture file — open in Wireshark
│   └── dns-ss/
│       ├── dns-tcpdump.png        # tcpdump live terminal output
│       ├── dns-request.png        # Wireshark — DNS query packet detail
│       ├── dns-responese.png      # Wireshark — DNS response packet detail
│       ├── dns-response-request.png # Query vs response side-by-side
│       ├── dns-qry-github.png     # DNS query filtered for github.com
│       └── dns-packet-stats.png   # Statistics → Protocol Hierarchy
│
├── https-http/
│   ├── fake-website.py            # Local Flask server simulating POST login (plaintext HTTP)
│   ├── http-simulator.py          # Sends HTTP GET/POST and HTTPS requests
│   ├── http_capture.pcap          # HTTP traffic capture
│   ├── https_capture.pcap         # HTTPS traffic capture
│   └── Http-s ss/
│       ├── http-flow.png          # Follow TCP Stream — plaintext POST credentials
│       ├── TCP-handshape.png      # TCP 3-way handshake sequence
│       ├── TLS-Client-hello.png   # TLS ClientHello — cipher suites, SNI
│       ├── TLS-Server-hello.png   # TLS ServerHello — chosen cipher + certificate
│       └── HTTPS-encData.png      # Encrypted Application Data — contrast to HTTP
│
├── dhcp/
│   ├── dhcp-simulator.py          # Scapy script to send DHCP Discover packet
│   ├── dhcp-capture-sim.pcap      # Capture from simulator run
│   ├── dhcp_dora.pcap             # Full DORA exchange from dhclient renewal
│   └── dhcp-ss/
│       ├── dhcp-tcpdump.png       # tcpdump live output during DORA exchange
│       ├── dhcp-dora.png          # Wireshark — all 4 DORA packets in sequence
│       ├── dhcp-discover.png      # DHCP Discover — broadcast src/dst addresses
│       └── dhcp-request.png       # DHCP Offer — options expanded (IP, mask, DNS, lease)
│
└── ssh/
    ├── ssh-simulator.py           # Paramiko script running remote commands over SSH
    ├── ssh_capture.pcap           # Main SSH session capture
    ├── ssh_capture-sim.pcap       # Capture from simulator script
    ├── ssh_full.pcap              # Full session with extended packet payload
    ├── ssh_timed.pcap             # Capture with timestamps
    ├── ssh-verbose.out            # ssh -v terminal output (text)
    ├── ssh-very-verbose.out       # ssh -vvv terminal output (text)
    └── sshd-ss/
        ├── ssh-protocol-banner.png  # Version string visible in plaintext
        ├── ssh-kex-init.png         # KEXINIT — algorithm negotiation expanded
        ├── ssh-enc-pkt.png          # Encrypted packet — payload unreadable post-KEX
        ├── ssh-complete.png         # Full session flow in packet list
        ├── ssh-very-verbose1.png    # ssh -vvv output — part 1
        └── ssh-very-verbose2.png    # ssh -vvv output — part 2
```

---

## Tools & Setup

| Tool         | Purpose                                           | Install                        |
|--------------|---------------------------------------------------|--------------------------------|
| Wireshark    | GUI packet analysis — filter, inspect, dissect    | `sudo apt install wireshark`   |
| tcpdump      | CLI capture — write .pcap files                   | `sudo apt install tcpdump`     |
| Python 3     | Traffic simulation scripts                        | Pre-installed on most distros  |
| dnspython    | DNS query generation in Python                    | `pip install dnspython`        |
| scapy        | Raw packet crafting (DHCP Discover)               | `pip install scapy`            |
| paramiko     | SSH session automation                            | `pip install paramiko`         |
| requests     | HTTP/HTTPS traffic generation                     | `pip install requests`         |
| Flask        | Local fake web server for HTTP POST demo          | `pip install flask`            |

---

## DNS — Port 53 / UDP

### What was captured

DNS traffic was generated using `dns-simulator.py`, which sends A, MX, TXT, AAAA, and NS queries to `8.8.8.8` across multiple domains. Traffic was captured simultaneously using `tcpdump`.

### Capture command

```bash
sudo tcpdump -i eth0 -n port 53 -w tcpdump-save/dns_capture.pcap
```

### Simulator

```bash
python3 dns-simulator.py
```

The script resolves 6 domains across 5 query types (30 total requests), with a 0.3s delay between each to produce clean, readable packet sequences in Wireshark.

### Wireshark filters used

| Filter | Purpose |
|--------|---------|
| `dns` | Show all DNS traffic |
| `dns.flags.response == 0` | Queries only |
| `dns.flags.response == 1` | Responses only |
| `dns.qry.name contains "github"` | Filter by domain |

### Key observations

- DNS queries and responses are transmitted in **plaintext over UDP** — every queried domain name is fully readable in the capture without any decryption
- Each query/response pair is linked by a **Transaction ID** — matching IDs in the request and response confirm they belong to the same lookup
- The **QR bit** in the Flags field distinguishes queries (0) from responses (1)
- Response packets are consistently larger than query packets — they carry the answer section with IP addresses, TTL values, and in some cases CNAME chains
- DNS uses **UDP by default** for queries under 512 bytes; larger responses (e.g. DNSSEC or zone transfers) fall back to TCP

### Security implication

Because DNS is unencrypted, any attacker on the same network segment can observe every domain a user queries — including sensitive internal services, SaaS tools, and health-check endpoints. This is the basis for attacks like DNS spoofing and is why DNS-over-HTTPS (DoH) and DNS-over-TLS (DoT) exist.

### Screenshots

**DNS tcpdump — live terminal output**
![DNS tcpdump](dns/dns-ss/dns-tcpdump.png)

**DNS query — packet detail pane (Transaction ID, Flags, Question section)**
![DNS request](dns/dns-ss/dns-request.png)

**DNS response — answer section with IP and TTL**
![DNS response](dns/dns-ss/dns-responese.png)

**Query vs response — matching Transaction IDs**
![DNS response-request](dns/dns-ss/dns-response-request.png)

**Filtered query for github.com**
![DNS qry github](dns/dns-ss/dns-qry-github.png)

**Statistics → Protocol Hierarchy — DNS as percentage of total traffic**
![DNS packet stats](dns/dns-ss/dns-packet-stats.png)

---

## HTTP vs HTTPS — Port 80 / 443 / TCP

### What was captured

Two captures were taken separately — one for plaintext HTTP traffic and one for HTTPS. A local Flask server (`fake-website.py`) was used to receive HTTP POST requests with simulated login credentials. `http-simulator.py` generated both the HTTP POST and HTTPS GET traffic.

### Fake website server

```bash
python3 fake-website.py
# Starts a local Flask server on http://127.0.0.1:5000
# Accepts POST requests to /login with fields: username, password
```

### Capture commands

```bash
# HTTP capture
sudo tcpdump -i lo -n -s 0 port 5000 -w http_capture.pcap

# HTTPS capture
sudo tcpdump -i eth0 -n -s 0 port 443 -w https_capture.pcap
```

### Simulator

```bash
python3 http-simulator.py
```

Sends a POST request with `username=admin&password=password123` to the local Flask server over HTTP, then makes HTTPS GET requests to external sites.

### Wireshark filters used

| Filter | Purpose |
|--------|---------|
| `http` | All HTTP traffic |
| `http.request.method == "POST"` | POST requests only |
| `tls.handshake` | TLS handshake packets |
| `tls.handshake.type == 1` | ClientHello only |
| `tcp.port == 443` | All HTTPS traffic |

### Key observations

**HTTP (plaintext):**
- The POST request body is fully readable in Wireshark — `username=admin&password=password123` appears as ASCII text in the packet payload
- Using *Right-click → Follow → TCP Stream* on any HTTP packet reveals the complete raw HTTP conversation including all headers and the request body
- There is no indication to the sender that their credentials are being captured — the connection succeeds normally

**HTTPS (encrypted):**
- The TLS handshake sequence is observable: ClientHello → ServerHello → Certificate → Finished
- The **Server Name Indication (SNI)** field in the ClientHello reveals the target domain even over HTTPS — this is visible in plaintext before encryption begins
- After the handshake, all application data is transmitted as encrypted blobs — *Follow TCP Stream* shows garbled ciphertext, not readable content
- The **cipher suite** negotiated during the handshake is visible (e.g. TLS_AES_256_GCM_SHA384)

### Security implication

HTTP is fundamentally insecure for any authenticated session. An attacker on the same network (or performing ARP spoofing) can trivially capture and read credentials, session tokens, and any data submitted via forms. HTTPS does not prevent traffic analysis (metadata like domain names, packet sizes, and timing is still visible) but it does prevent payload inspection.

### Screenshots

**HTTP — Follow TCP Stream showing POST credentials in plaintext**
![HTTP flow](https-http/Http-s%20ss/http-flow.png)

**TCP 3-way handshake sequence (SYN → SYN-ACK → ACK)**
![TCP handshake](https-http/Http-s%20ss/TCP-handshape.png)

**TLS ClientHello — cipher suites and SNI extension**
![TLS Client Hello](https-http/Http-s%20ss/TLS-Client-hello.png)

**TLS ServerHello — chosen cipher and server certificate**
![TLS Server Hello](https-http/Http-s%20ss/TLS-Server-hello.png)

**HTTPS Application Data — encrypted payload (contrast to HTTP screenshot above)**
![HTTPS encrypted data](https-http/Http-s%20ss/HTTPS-encData.png)

---

## DHCP — Port 67/68 / UDP

### What was captured

Two captures were taken: one using `dhcp-simulator.py` (Scapy-based Discover packet) and one by forcing a full DHCP lease renewal via `dhclient`, which triggers the complete DORA sequence (Discover → Offer → Request → ACK).

### Capture command

```bash
# Start capture first, then trigger renewal in a second terminal
sudo tcpdump -i eth0 -n 'udp and (port 67 or port 68)' -w dhcp_dora.pcap
```

### Renewal trigger (DORA exchange)

```bash
sudo dhclient -v -r eth0 && sudo dhclient -v eth0
```

### Simulator

```bash
sudo python3 dhcp-simulator.py
# Sends a crafted DHCP Discover packet using Scapy
```

### Wireshark filters used

| Filter | Purpose |
|--------|---------|
| `dhcp` | All DHCP traffic |
| `dhcp.option.dhcp == 1` | Discover packets |
| `dhcp.option.dhcp == 2` | Offer packets |
| `dhcp.option.dhcp == 3` | Request packets |
| `dhcp.option.dhcp == 5` | ACK packets |

### Key observations

- The DORA sequence consists of exactly 4 packets and follows a strict order — any deviation (e.g. missing Offer) indicates a DHCP misconfiguration or a rogue DHCP server on the network
- The **Discover** packet is sent from `0.0.0.0` to `255.255.255.255` — the client has no IP yet and must broadcast to find a server. The Ethernet frame destination is `ff:ff:ff:ff:ff:ff`
- The **Offer** packet from the server contains the proposed IP address, subnet mask, default gateway, DNS servers, and lease duration — all in the DHCP Options section
- The **Request** is also a broadcast — the client re-broadcasts the requested IP so all DHCP servers on the segment know which offer was accepted
- The **ACK** from the server confirms the lease. The client's IP is now officially assigned for the duration of the lease time

### Security implication

DHCP has no built-in authentication. Any device on the network can respond to a Discover with an Offer — this is the basis for the **Rogue DHCP server** attack, where an attacker intercepts Discovers and issues Offers with a malicious gateway IP (themselves), enabling man-in-the-middle attacks. DHCP snooping on managed switches mitigates this.

### Screenshots

**tcpdump — DORA packets printing live in terminal**
![DHCP tcpdump](dhcp/dhcp-ss/dhcp-tcpdump.png)

**Wireshark — DORA sequence (all 4 packets in order)**
![DHCP DORA](dhcp/dhcp-ss/dhcp-dora.png)

**DHCP Discover — broadcast source (0.0.0.0) and destination (255.255.255.255)**
![DHCP Discover](dhcp/dhcp-ss/dhcp-discover.png)

**DHCP Offer — options expanded (IP, subnet mask, router, DNS, lease time)**
![DHCP Request/Offer](dhcp/dhcp-ss/dhcp-request.png)

---

## SSH — Port 22 / TCP

### What was captured

SSH traffic was captured between two hosts in the home lab during an active session. `ssh-simulator.py` automated the connection and ran a series of remote commands using Paramiko. Verbose output was saved to `ssh-verbose.out` and `ssh-very-verbose.out` for documentation.

### Capture command

```bash
sudo tcpdump -i eth0 -n -s 0 'host 192.168.1.100 and port 22' -w ssh_full.pcap
```

### Simulator

```bash
python3 ssh-simulator.py
# Connects to lab VM via SSH, runs: hostname, uname -a, whoami, ip addr, netstat -tuln
```

### Verbose output capture

```bash
ssh -v user@192.168.1.100 2>&1 | tee ssh-verbose.out
ssh -vvv user@192.168.1.100 2>&1 | tee ssh-very-verbose.out
```

### Wireshark filters used

| Filter | Purpose |
|--------|---------|
| `ssh` | All SSH traffic |
| `tcp.port == 22` | SSH by port |
| `ssh.message_code == 20` | Key Exchange Init |
| `tcp.flags.syn==1 and tcp.flags.ack==0 and tcp.port==22` | TCP SYN (connection start) |

### Key observations

- The **TCP 3-way handshake** (SYN → SYN-ACK → ACK) occurs before any SSH traffic — SSH runs on top of an established TCP connection
- Both client and server exchange **protocol version strings** in the first SSH packets — e.g. `SSH-2.0-OpenSSH_8.9p1`. This is visible in **plaintext** before any encryption begins and leaks software version information
- The **KEXINIT** packet contains the full list of algorithms each side supports: key exchange methods, host key types, encryption ciphers, and MAC algorithms — all readable before encryption
- After the key exchange completes, all subsequent packets are marked as **"Encrypted Packet (len=...)"** — the only visible information is packet length and timing. The payload is completely unreadable
- Comparing the `ssh -vvv` terminal output against the Wireshark capture shows the same handshake steps from two perspectives simultaneously

### Security implication

SSH is well-designed — the encrypted session effectively protects command input and output from interception. However, the **version string leak** (visible before encryption) can be used for fingerprinting. Attackers who know the exact OpenSSH version can check for known CVEs against that version. Setting `DebannerLogging` and using a reverse proxy can obscure this.

### Screenshots

**SSH protocol version banner — version string in plaintext before encryption**
![SSH protocol banner](ssh/sshd-ss/ssh-protocol-banner.png)

**KEXINIT packet — full algorithm negotiation list expanded**
![SSH kex init](ssh/sshd-ss/ssh-kex-init.png)

**Encrypted packet — payload is unreadable after key exchange**
![SSH encrypted packet](ssh/sshd-ss/ssh-enc-pkt.png)

**Full SSH session in packet list (TCP SYN → handshake → encrypted session)**
![SSH complete](ssh/sshd-ss/ssh-complete.png)

**ssh -vvv output — part 1 (connection and host key verification)**
![SSH very verbose 1](ssh/sshd-ss/ssh-very-verbose1.png)

**ssh -vvv output — part 2 (cipher negotiation and session establishment)**
![SSH very verbose 2](ssh/sshd-ss/ssh-very-verbose2.png)

---

## Key Takeaways

| Protocol | Encryption | Credentials visible? | Metadata visible? | Recommendation |
|----------|------------|---------------------|-------------------|----------------|
| DNS      | None       | N/A                 | All queries readable | Use DoH or DoT |
| HTTP     | None       | Yes — plaintext     | Yes               | Never use HTTP for auth |
| HTTPS    | TLS        | No                  | Domain (SNI) visible | Use HTTPS everywhere |
| DHCP     | None       | N/A                 | Full lease details | Enable DHCP snooping |
| SSH      | Yes (post-KEX) | No             | Version string, timing | Harden banner, patch regularly |

---

## How to Reproduce

1. Clone this repo
2. Install dependencies: `pip install dnspython scapy paramiko requests flask`
3. Install system tools: `sudo apt install wireshark tcpdump`
4. Run any simulator script in one terminal while capturing in a second:
   ```bash
   # Terminal 1 — start capture
   sudo tcpdump -i eth0 -n port 53 -w my_capture.pcap

   # Terminal 2 — generate traffic
   python3 dns/dns-simulator.py
   ```
5. Open the `.pcap` file in Wireshark and apply the filters listed in each section

---

*Part of a structured cybersecurity learning path — Phase 1: IT & Networking Fundamentals.*
