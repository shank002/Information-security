import dns.resolver, time

domains = ["google.com", "github.com", "amazon.com", "cloudflare.com", "microsoft.com", "x.com"]
query_types = ["A", "MX", "TXT", "AAAA", "NS"]

resolver = dns.resolver.Resolver()
resolver.nameservers = ["9.9.9.9", "1.1.1.1"]

for domain in domains:
    print(f"-------------[{domain}]-------------")
    for qtype in query_types:
        try:
            answers = resolver.resolve(domain, qtype)
            print(f"[+]{qtype} {domain} : {[str(r) for r in answers]}")
        except Exception as e:
            print(f"[x] {qtype} {domain}: {e}")
        time.sleep(0.5) 
    print("\n")

