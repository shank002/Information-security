import paramiko
import time

HOST = "192.168.122.1"
USER = "watchman"
PASS = "watchman@111"

commands = [
    "hotname",
    "uname -a",
    "whomai",
    "ip addr show",
    "netstat -tuln",
    "cat /etc/os-release",
    ]

print(f"[+] Connecting to {HOST} via SSH....")
client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

try:
    client.connect(HOST, username=USER, password=PASS, timeout=10)
    print("[+] SSH Connection Established\n")

    for cmd in commands:
        print(f"[>] Running: {cmd}")
        stdin, stdout, stderr = client.exec_command(cmd)
        output = stdout.read().decode().strip()
        print(f"    {output[:80]}")
        time.sleep(1)

    client.close()
    print("\n[+] SSH session closed")
except Exception as e:
    print(f"[!] Error: {e}")

        
