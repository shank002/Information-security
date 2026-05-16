from scapy.all import *

#Send a DHCP Discover packet to observer the DORA sequence
def send_dhcp_discover(iface="eth0"):
    mac = get_if_hwaddr(iface)
    dhcp_discover = (
        Ether(dst="ff:ff:ff:ff:ff:ff") /
        IP(src="0.0.0.0", dst="255.255.255.255") /
        UDP(sport=68, dport=67) /
        BOOTP(chaddr=mac) /
        DHCP(options=[
            ("message-type", "discover"),
            ("hostname", b"vigilante"),
            ("param_req_list", [1,3,6,15]),
            "end"
        ])
    )

    print(f"[+] Sending DHCP Discover on {iface}")
    sendp(dhcp_discover, iface=iface, verbose=True)
    print("[+] Discover sent - check wireshark for offer response")

send_dhcp_discover("eth0");

