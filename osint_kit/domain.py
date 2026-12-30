import socket
import requests

try:
    import whois
    HAS_WHOIS = True
except ImportError:
    HAS_WHOIS = False

try:
    import dns.resolver
    HAS_DNS = True
except ImportError:
    HAS_DNS = False


def whois_lookup(domain: str):
    if not HAS_WHOIS:
        return {"error": "python-whois not installed"}
    try:
        w = whois.whois(domain)
        return {
            "registrar": w.registrar,
            "created": str(w.creation_date) if w.creation_date else None,
            "expires": str(w.expiration_date) if w.expiration_date else None,
            "name_servers": w.name_servers,
            "status": w.status,
        }
    except Exception as e:
        return {"error": str(e)}


def dns_lookup(domain: str):
    if not HAS_DNS:
        return {"error": "dnspython not installed"}
    out = {}
    for rtype in ("A", "AAAA", "MX", "NS", "TXT"):
        try:
            answers = dns.resolver.resolve(domain, rtype, lifetime=5)
            out[rtype] = [str(a) for a in answers]
        except Exception:
            out[rtype] = []
    return out


def subdomains(domain: str):
    url = f"https://crt.sh/?q=%25.{domain}&output=json"
    try:
        r = requests.get(url, timeout=15)
        if r.status_code != 200:
            return []
        data = r.json()
        subs = set()
        for entry in data:
            name_value = entry.get("name_value", "")
            for line in name_value.splitlines():
                line = line.strip().lower()
                if line.endswith(domain) and "*" not in line:
                    subs.add(line)
        return sorted(subs)
    except Exception:
        return []


def geo_ip(ip: str):
    try:
        r = requests.get(f"https://ipinfo.io/{ip}/json", timeout=8)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return {}


def ip_info(domain: str):
    try:
        ip = socket.gethostbyname(domain)
    except Exception as e:
        return {"error": str(e)}
    return {"ip": ip, "geo": geo_ip(ip)}


def robots_sitemap(domain: str):
    out = {}
    for path in ("/robots.txt", "/sitemap.xml"):
        try:
            r = requests.get(f"https://{domain}{path}", timeout=8, headers={"User-Agent": "Mozilla/5.0"})
            if r.status_code == 200:
                out[path] = r.text[:1000]
        except Exception:
            pass
    return out


def wayback(domain: str):
    try:
        r = requests.get(
            "http://archive.org/wayback/available",
            params={"url": domain},
            timeout=10,
        )
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return {}