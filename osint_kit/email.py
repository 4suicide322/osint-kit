import re
import socket

import dns.resolver

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def email_info(email: str):
    if not EMAIL_RE.match(email):
        return {"error": "invalid email"}

    local, domain = email.split("@", 1)
    out = {"email": email, "domain": domain}

    for rtype in ("MX", "A", "AAAA", "TXT"):
        try:
            answers = dns.resolver.resolve(domain, rtype, lifetime=5)
            out[rtype.lower()] = [str(a) for a in answers]
        except Exception:
            out[rtype.lower()] = []

    try:
        out["ip"] = socket.gethostbyname(domain)
    except Exception:
        out["ip"] = None

    txt = " ".join(out.get("txt", []))
    out["spf"] = "v=spf1" in txt
    out["dmarc"] = None
    try:
        dmarc = dns.resolver.resolve(f"_dmarc.{domain}", "TXT", lifetime=5)
        out["dmarc"] = any("v=DMARC1" in str(x) for x in dmarc)
    except Exception:
        out["dmarc"] = False

    if HAS_REQUESTS:
        try:
            r = requests.get(f"https://api.hackertarget.com/hostsearch/?q={domain}", timeout=10)
            if r.status_code == 200 and "error" not in r.text.lower():
                out["hostsearch"] = r.text.splitlines()[:20]
        except Exception:
            pass

    return out