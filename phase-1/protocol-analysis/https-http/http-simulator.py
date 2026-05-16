import requests, time

#HTTP Targets
http_targets = [
    "http://localhost:80",
    "http://http.badssl.com/",
    "http://192.168.1.1",
    
]

#HTTPS Targets
https_targets = [
    "https://www.google.com",
    "https://github.com",
    "https://cloudflare.com",
]

print("=== Generating HTTP {plaintext} traffic ===")
for url in http_targets:
    try:
        r = requests.get(url, timeout = 5)
        print(f"[HTTP] {url} -> {r.status_code}")
    except Exception as e:
        print(f"[x] {url}: {e}")
    time.sleep(1)


print("\n\n=== Generating HTTPS {encrypted} traffic ===")
for url in https_targets:
    try:
        r = requests.get(url, timeout = 5)
        print(f"[HTTPS] {url} -> {r.status_code}")
    except Exception as e:
        print(f"[x] {url}: {e}")
    time.sleep(1)

#Simulating a POST request with credential over HTTP
print("\n=== Simulating insecure login over HTTP ===")
try:
    r = requests.post(
            "http://localhost:80/login",
            data = {"username":"admin", "password":"password123"},
            timeout = 5
        )
    print(f"[!] Credential sent in plaintext - status : {r.status_code}")
except Exception as e:
    print(f"[!] {e}")

