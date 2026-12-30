import argparse
import json
import sys

from . import __version__
from .username import check_username
from .domain import whois_lookup, dns_lookup, subdomains, ip_info
from .ip import ip_lookup
from .exif import exif_data
from .email import email_info
from .hash import identify_hash
from .headers import http_headers


def _print_kv(title, data):
    print(f"\n=== {title} ===")
    for k, v in data.items():
        print(f"  {k}: {v}")


def _dump_json(data, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"[*] saved to {path}")


def cmd_user(args):
    print(f"[*] checking username: {args.username}")
    results = check_username(args.username)
    found = [r for r in results if r[2] == "found"]
    unknown = [r for r in results if r[2] == "unknown"]
    print(f"\n[+] found on {len(found)}/{len(results)} platforms:\n")
    for name, url, status in found:
        print(f"  + {name:<12} {url}")
    if unknown:
        print(f"\n[?] could not determine ({len(unknown)}):")
        for name, url, status in unknown:
            print(f"  ? {name:<12} {url}")
    if args.json:
        _dump_json([{"platform": n, "url": u, "status": s} for n, u, s in results], args.json)


def cmd_domain(args):
    d = args.domain
    print(f"[*] domain: {d}")
    data = {"whois": whois_lookup(d), "dns": dns_lookup(d), "subdomains": subdomains(d), "ip": ip_info(d)}
    _print_kv("WHOIS", data["whois"])
    _print_kv("DNS", data["dns"])
    print("\n=== Subdomains (crt.sh) ===")
    if data["subdomains"]:
        for s in data["subdomains"]:
            print(f"  {s}")
    else:
        print("  (none)")
    _print_kv("IP / Geo", data["ip"])
    if args.json:
        _dump_json(data, args.json)


def cmd_ip(args):
    data = ip_lookup(args.ip)
    _print_kv(f"IP {args.ip}", data)
    if args.json:
        _dump_json(data, args.json)


def cmd_exif(args):
    data = exif_data(args.path)
    _print_kv(f"EXIF {args.path}", data)
    if args.json:
        _dump_json(data, args.json)


def cmd_email(args):
    data = email_info(args.email)
    _print_kv(f"Email {args.email}", data)
    if args.json:
        _dump_json(data, args.json)


def cmd_hash(args):
    data = identify_hash(args.value)
    _print_kv("Hash", data)
    if args.json:
        _dump_json(data, args.json)


def cmd_headers(args):
    data = http_headers(args.url)
    _print_kv(f"Headers {args.url}", data)
    if args.json:
        _dump_json(data, args.json)


def build_parser():
    p = argparse.ArgumentParser(prog="osint-kit", description="All-in-one OSINT CLI.")
    p.add_argument("--version", action="version", version=f"osint-kit {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    def add_json(sp):
        sp.add_argument("--json", metavar="FILE", help="save result to JSON file")

    pu = sub.add_parser("user", help="check username across platforms")
    pu.add_argument("username")
    add_json(pu)
    pu.set_defaults(func=cmd_user)

    pd = sub.add_parser("domain", help="whois + dns + subdomains + ip")
    pd.add_argument("domain")
    add_json(pd)
    pd.set_defaults(func=cmd_domain)

    pi = sub.add_parser("ip", help="ip geo lookup")
    pi.add_argument("ip")
    add_json(pi)
    pi.set_defaults(func=cmd_ip)

    pe = sub.add_parser("exif", help="extract EXIF from image")
    pe.add_argument("path")
    add_json(pe)
    pe.set_defaults(func=cmd_exif)

    pm = sub.add_parser("email", help="email MX / DNS lookup")
    pm.add_argument("email")
    add_json(pm)
    pm.set_defaults(func=cmd_email)

    ph = sub.add_parser("hash", help="identify hash type")
    ph.add_argument("value")
    add_json(ph)
    ph.set_defaults(func=cmd_hash)

    phead = sub.add_parser("headers", help="fetch HTTP response headers")
    phead.add_argument("url")
    add_json(phead)
    phead.set_defaults(func=cmd_headers)

    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    args.func(args)
    return 0