# osint-kit

All-in-one OSINT CLI for username, phone, domain, IP, EXIF, email, hash and HTTP headers.

[Русская версия](README_RU.md)

## Features

- **Username lookup** — checks a nickname across 30 platforms.
- **Variants (fuzzy)** — generates possible variants (`example_user_1` → `example_user`, `user_11`, ...) and checks them.
- **TikTok** — solves the TikTok challenge (SHA-256 POW), supports a local SOCKS5 proxy for blocked regions.
- **Phone lookup** — UZ (+998), KZ (+7), RU (+7), UA (+380): country, carrier, type, search links, site dorks and messenger links (`wa.me`, `t.me`, `viber`, `signal`).
- **Domain recon** — WHOIS, DNS (A, AAAA, MX, NS, TXT), subdomains via crt.sh, robots.txt/sitemap.xml, Wayback Machine, IP/geo.
- **IP geo** — city, region, country, org, timezone, reverse DNS, whois.
- **EXIF** — photo metadata, GPS coordinates and a Google Maps link.
- **Email / MX** — MX, A, AAAA, TXT, SPF, DMARC and host search.
- **Hash identifier** — MD5, SHA-1/224/256/384/512, bcrypt, Argon2, crypt variants.
- **HTTP headers** — server, powered-by, content-type and full header dump.
- **Reports** — save user/phone reports as Markdown, JSON or CSV (Obsidian-friendly).
- **Cache** — username lookups are cached for 24 hours (`.cache.json`).

## Install

    pip install .
    pip install "requests[socks]"

## Run

    python main.py

Or use the installed CLI:

    osint-kit user example_user
    osint-kit domain example.com
    osint-kit ip 8.8.8.8
    osint-kit exif photo.jpg

## Menu

    python main.py

    1  Username lookup
    2  Username + variants (TikTok fuzzy)
    3  Select platforms
    4  Domain recon
    5  IP geo
    6  EXIF
    7  Email / MX
    8  Hash
    9  HTTP headers
    n  Phone lookup
    o  Report (md/json/csv)
    p  Proxy
    l  Language (en/ru)
    r  Reset config
    0  Exit

## TikTok and proxy

TikTok is blocked in some regions (e.g. Uzbekistan). `osint-kit` supports a local SOCKS5 proxy:

1. Install Hiddify (or any VPN client with local SOCKS5).
2. Enable **"Proxy only"** mode — Hiddify listens on `127.0.0.1:12334`.
3. In `osint-kit`: `p` → `socks5h://127.0.0.1:12334`.

TikTok may answer `403` for Cloudflare WARP exits — `osint-kit` reports that as `blocked`. If that happens, reconnect the VPN or use another config.

## Reports

User report:

    o → u → example_user → md

Saves `reports/report_user_example_user.md` with exact matches and possible variants (for Obsidian).

Phone report:

    o → p → +998901234567 → md

Saves `reports/report_phone_+998901234567.md` with carrier, type, search links and messengers.

Formats: `md`, `json`, `csv`.

## Config

`config.json` is created on first run:

    {
      "language": "ru",
      "platforms": "all",
      "output_dir": "reports",
      "variants": false,
      "proxy": ""
    }
	
	
	![demo](docs/demo.png)
	

## License

MIT