import socket
import requests


def reverse_dns(ip: str):
    try:
        return socket.gethostbyaddr(ip)[0]
    except Exception:
        return None


def ip_lookup(ip: str):
    try:
        r = requests.get(f"https://ipinfo.io/{ip}/json", timeout=10)
        data = r.json() if r.status_code == 200 else {"error": "no response"}
    except Exception as e:
        data = {"error": str(e)}

    data["reverse_dns"] = reverse_dns(ip)

    try:
        whois_url = f"https://api.hackertarget.com/whois/?q={ip}"
        r = requests.get(whois_url, timeout=10)
        if r.status_code == 200 and "error" not in r.text.lower():
            data["whois"] = r.text.splitlines()[:30]
    except Exception:
        pass

    return data