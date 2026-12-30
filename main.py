#!/usr/bin/env python3
"""
osint-kit launcher — menu with config, platforms, variants, proxy, reports (md/json/csv).
"""

import os
import re
import sys

from osint_kit.config import load_config, update_config, reset_config
from osint_kit.username import (
    PLATFORMS,
    check_username,
    generate_variants,
)
from osint_kit.domain import whois_lookup, dns_lookup, subdomains, ip_info, robots_sitemap, wayback
from osint_kit.ip import ip_lookup
from osint_kit.exif import exif_data
from osint_kit.email import email_info
from osint_kit.hash import identify_hash
from osint_kit.headers import http_headers
from osint_kit.phone import phone_info

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"

BANNER = rf"""
{CYAN}{BOLD}
  ___  ___ ___ _  _ _____   _  __ __ _____ 
 / _ \/ __|_ _| \| |_   _| | |/ /_ _|_   _|
| (_) \__ \| || .` | | |   | ' / | |  | |  
 \___/|___/|_|_|\_|\_| |_  | |_| | |__| |_|  
{RESET}{DIM}        all-in-one OSINT cli · v0.2{RESET}
"""

MENU_EN = f"""
{BOLD}{CYAN}  osint-kit · menu{RESET}
{DIM}  ------------------------------------------{RESET}
  {GREEN}1{RESET}  Username lookup          {DIM}exact matches across platforms{RESET}
  {GREEN}2{RESET}  Username + variants     {DIM}possible matches (fuzzy){RESET}
  {GREEN}3{RESET}  Select platforms         {DIM}choose where to search{RESET}
  {GREEN}4{RESET}  Domain recon             {DIM}whois, dns, subdomains, robots{RESET}
  {GREEN}5{RESET}  IP geo lookup            {DIM}ipinfo, ptr, whois{RESET}
  {GREEN}6{RESET}  EXIF extract             {DIM}photo metadata{RESET}
  {GREEN}7{RESET}  Email / MX lookup        {DIM}dns, spf, dmarc{RESET}
  {GREEN}8{RESET}  Hash identifier          {DIM}md5, sha, bcrypt{RESET}
  {GREEN}9{RESET}  HTTP headers             {DIM}server fingerprint{RESET}
  {GREEN}n{RESET}  Phone lookup             {DIM}UZ, KZ, RU, UA{RESET}
  {GREEN}o{RESET}  Report (md/json/csv)     {DIM}save for Obsidian{RESET}
  {GREEN}p{RESET}  Proxy                    {DIM}socks5h://127.0.0.1:12334{RESET}
  {GREEN}l{RESET}  Language                 {DIM}en / ru{RESET}
  {GREEN}r{RESET}  Reset config             {DIM}back to defaults{RESET}
  {GREEN}0{RESET}  Exit
{DIM}  ------------------------------------------{RESET}
"""

MENU_RU = f"""
{BOLD}{CYAN}  osint-kit · меню{RESET}
{DIM}  ------------------------------------------{RESET}
  {GREEN}1{RESET}  Поиск по юзернейму       {DIM}точные совпадения{RESET}
  {GREEN}2{RESET}  Юзернейм + варианты      {DIM}возможные совпадения{RESET}
  {GREEN}3{RESET}  Выбрать платформы         {DIM}где искать{RESET}
  {GREEN}4{RESET}  Разведка домена           {DIM}whois, dns, поддомены, robots{RESET}
  {GREEN}5{RESET}  IP геолокация             {DIM}ipinfo, ptr, whois{RESET}
  {GREEN}6{RESET}  EXIF из фото              {DIM}метаданные снимка{RESET}
  {GREEN}7{RESET}  Email / MX                {DIM}dns, spf, dmarc{RESET}
  {GREEN}8{RESET}  Тип хеша                  {DIM}md5, sha, bcrypt{RESET}
  {GREEN}9{RESET}  HTTP-заголовки            {DIM}отпечаток сервера{RESET}
  {GREEN}n{RESET}  Проверка номера           {DIM}UZ, KZ, RU, UA{RESET}
  {GREEN}o{RESET}  Отчёт (md/json/csv)       {DIM}для Obsidian{RESET}
  {GREEN}p{RESET}  Прокси                    {DIM}socks5h://127.0.0.1:12334{RESET}
  {GREEN}l{RESET}  Язык                      {DIM}en / ru{RESET}
  {GREEN}r{RESET}  Сбросить настройки        {DIM}по умолчанию{RESET}
  {GREEN}0{RESET}  Выход
{DIM}  ------------------------------------------{RESET}
"""

DESC = {
    "en": {
        "user": "Checks where the username exists and prints links.",
        "variants": "Generates possible variants of the username and checks them too.",
        "platforms": "Choose which platforms to check.",
        "domain": "WHOIS, DNS, subdomains, robots/sitemap, wayback and IP/geo.",
        "ip": "IP geolocation, reverse DNS and whois.",
        "exif": "Extracts EXIF metadata from an image, including GPS.",
        "email": "Checks MX/A records, SPF and DMARC for the email domain.",
        "hash": "Identifies the hash type by its format and length.",
        "headers": "Fetches HTTP response headers.",
        "phone": "Parses phone number: country, carrier, type, search links, messengers.",
        "phone_enter": "Enter phone (+998..., +7..., +380...): ",
        "report": "Generate a report (md/json/csv) for user or phone.",
        "report_type": "Report for (u) user or (p) phone: ",
        "report_format": "Format (md/json/csv): ",
        "report_saved": "Report saved: {path}",
        "enter": "Enter value: ",
        "invalid": "Invalid choice.",
        "bye": "bye",
        "back": "Press Enter to return to menu.",
        "found": "[+] found on {n}/{t} platforms:",
        "unknown": "[?] could not determine ({n}):",
        "possible": "[~] possible matches (variants):",
        "none": "  (none)",
        "error": "error: {e}",
        "platforms_now": "Platforms: {p}",
        "reset_done": "Config reset to defaults.",
        "empty": "empty input",
    },
    "ru": {
        "user": "Проверяет, где существует ник, и выводит ссылки.",
        "variants": "Генерирует возможные варианты ника и проверяет их тоже.",
        "platforms": "Выбор платформ для проверки.",
        "domain": "WHOIS, DNS, поддомены, robots/sitemap, wayback и IP/гео.",
        "ip": "Геолокация IP, reverse DNS и whois.",
        "exif": "Извлекает EXIF из изображения, включая GPS.",
        "email": "Проверяет MX/A, SPF и DMARC для домена почты.",
        "hash": "Определяет тип хеша по формату и длине.",
        "headers": "Забирает HTTP-заголовки ответа.",
        "phone": "Разбирает номер: страна, оператор, тип, ссылки, мессенджеры.",
        "phone_enter": "Введи номер (+998..., +7..., +380...): ",
        "report": "Сгенерировать отчёт (md/json/csv) по юзеру или номеру.",
        "report_type": "Отчёт по (u) юзеру или (p) номеру: ",
        "report_format": "Формат (md/json/csv): ",
        "report_saved": "Отчёт сохранён: {path}",
        "enter": "Введи значение: ",
        "invalid": "Неверный выбор.",
        "bye": "пока",
        "back": "Нажми Enter, чтобы вернуться в меню.",
        "found": "[+] найдено на {n}/{t} платформах:",
        "unknown": "[?] не удалось определить ({n}):",
        "possible": "[~] возможные совпадения (варианты):",
        "none": "  (нет)",
        "error": "ошибка: {e}",
        "platforms_now": "Платформы: {p}",
        "reset_done": "Настройки сброшены.",
        "empty": "пустой ввод",
    },
}


def t(cfg, key, **kw):
    lang = cfg.get("language", "en")
    val = DESC.get(lang, DESC["en"]).get(key, key)
    return val.format(**kw) if kw else val


def _print_kv(title, data):
    print(f"\n{CYAN}=== {title} ==={RESET}")
    for k, v in data.items():
        print(f"  {DIM}{k}:{RESET} {v}")


def _ask(prompt):
    return input(f"{YELLOW}{prompt}{RESET}").strip().strip('"')


def _resolve_platforms(cfg):
    p = cfg.get("platforms", "all")
    if p == "all":
        return "all"
    if isinstance(p, list):
        return p
    return "all"


def do_user(cfg, with_variants=False):
    print(f"{DIM}{t(cfg, 'variants' if with_variants else 'user')}{RESET}")
    username = _ask(t(cfg, "enter"))
    if not username:
        print(t(cfg, "empty"))
        return

    platforms = _resolve_platforms(cfg)
    proxy = cfg.get("proxy") or None

    try:
        results = check_username(username, platforms=platforms, proxy=proxy)
    except Exception as e:
        print(f"{RED}{t(cfg, 'error', e=e)}{RESET}")
        return

    found = [r for r in results if r[2] == "found"]
    unknown = [r for r in results if r[2] == "unknown"]

    print(f"\n{GREEN}" + t(cfg, "found", n=len(found), t=len(results)) + f"{RESET}")
    for name, url, _ in found:
        print(f"  {GREEN}+{RESET} {name:<12} {url}")

    if unknown:
        print(f"\n{YELLOW}" + t(cfg, "unknown", n=len(unknown)) + f"{RESET}")
        for name, url, _ in unknown:
            print(f"  {YELLOW}?{RESET} {name:<12} {url}")

    if with_variants:
        variants = generate_variants(username)
        if variants:
            print(f"\n{CYAN}{t(cfg, 'possible')}{RESET}")

            base = re.sub(r"[_.-]?\d+$", "", username.lower())
            parts = re.split(r"[_.-]", base)
            priority = []
            if parts:
                last = parts[-1]
                for n in (11, 1, 2, 3, 4, 5):
                    priority.append(f"{last}_{n}")
                    priority.append(f"{last}{n}")

            seen = set()
            ordered = []
            for x in priority + variants:
                if x not in seen:
                    seen.add(x)
                    ordered.append(x)

            ordered = ordered[:60]

            print(f"{DIM}checking {len(ordered)} variants (tiktok only, parallel)...{RESET}")

            from concurrent.futures import ThreadPoolExecutor, as_completed

            def check_one_variant(v):
                try:
                    vres = check_username(v, platforms=["tiktok"], proxy=proxy, timeout=12)
                    return (v, vres)
                except Exception:
                    return (v, [])

            matches = []
            with ThreadPoolExecutor(max_workers=6) as pool:
                futures = [pool.submit(check_one_variant, v) for v in ordered]
                for fut in as_completed(futures):
                    v, vres = fut.result()
                    for name, url, status in vres:
                        if status == "found":
                            matches.append((name, url, v))

            if matches:
                for name, url, v in matches:
                    print(f"  {CYAN}~{RESET} {name:<12} {url}  {DIM}({v}){RESET}")
            else:
                print(f"{DIM}{t(cfg, 'none')}{RESET}")


def do_select_platforms(cfg):
    names = list(PLATFORMS.keys())
    print(f"\n{CYAN}=== {t(cfg, 'platforms')} ==={RESET}")
    for i, n in enumerate(names, 1):
        cat = PLATFORMS[n].get("cat", "")
        print(f"  {i:>2} {n:<12} {DIM}{cat}{RESET}")
    print(f"\n{DIM}0 = all, otherwise e.g. 1,3,5{RESET}")
    raw = _ask("> ").strip().lower()
    if raw == "0" or raw == "all":
        update_config(platforms="all")
        print(t(cfg, "platforms_now", p="all"))
        return
    selected = []
    for part in raw.split(","):
        part = part.strip()
        if part.isdigit():
            idx = int(part) - 1
            if 0 <= idx < len(names):
                selected.append(names[idx])
        elif part in PLATFORMS:
            selected.append(part)
    if not selected:
        print(t(cfg, "invalid"))
        return
    update_config(platforms=selected)
    print(t(cfg, "platforms_now", p=", ".join(selected)))


def do_domain(cfg):
    print(f"{DIM}{t(cfg, 'domain')}{RESET}")
    d = _ask(t(cfg, "enter"))
    if not d:
        return
    _print_kv("WHOIS", whois_lookup(d))
    _print_kv("DNS", dns_lookup(d))
    print(f"\n{CYAN}=== Subdomains (crt.sh) ==={RESET}")
    subs = subdomains(d)
    if subs:
        for s in subs:
            print(f"  {s}")
    else:
        print(t(cfg, "none"))
    _print_kv("IP / Geo", ip_info(d))
    _print_kv("Robots / Sitemap", robots_sitemap(d))
    _print_kv("Wayback", wayback(d))


def do_ip(cfg):
    print(f"{DIM}{t(cfg, 'ip')}{RESET}")
    ip = _ask(t(cfg, "enter"))
    if ip:
        _print_kv(f"IP {ip}", ip_lookup(ip))


def do_exif(cfg):
    print(f"{DIM}{t(cfg, 'exif')}{RESET}")
    path = _ask(t(cfg, "enter"))
    if not path:
        return
    try:
        data = exif_data(path)
    except Exception as e:
        print(f"{RED}{t(cfg, 'error', e=e)}{RESET}")
        return
    _print_kv(f"EXIF {path}", data)


def do_email(cfg):
    print(f"{DIM}{t(cfg, 'email')}{RESET}")
    email = _ask(t(cfg, "enter"))
    if email:
        _print_kv(f"Email {email}", email_info(email))


def do_hash(cfg):
    print(f"{DIM}{t(cfg, 'hash')}{RESET}")
    value = _ask(t(cfg, "enter"))
    if value:
        _print_kv("Hash", identify_hash(value))


def do_headers(cfg):
    print(f"{DIM}{t(cfg, 'headers')}{RESET}")
    url = _ask(t(cfg, "enter"))
    if url:
        _print_kv(f"Headers {url}", http_headers(url))


def do_phone(cfg):
    print(f"{DIM}{t(cfg, 'phone')}{RESET}")
    raw = _ask(t(cfg, "phone_enter"))
    if not raw:
        return
    data = phone_info(raw)
    if "error" in data:
        print(f"{RED}{t(cfg, 'error', e=data['error'])}{RESET}")
        return

    _print_kv("Phone", {
        "e164": data["e164"],
        "international": data["international"],
        "country": data["country"],
        "region": data["region"],
        "carrier": data["carrier"],
        "type": data["type"],
    })

    print(f"\n{CYAN}=== Search links ==={RESET}")
    for name, url in data["search"]["engines"].items():
        print(f"  {name:<12} {url}")

    print(f"\n{CYAN}=== Site dorks ==={RESET}")
    for name, url in data["search"]["site_dorks"].items():
        print(f"  {name:<20} {url}")

    print(f"\n{CYAN}=== Messengers ==={RESET}")
    for name, url in data["search"]["messengers"].items():
        print(f"  {name:<12} {url}")


def do_report(cfg):
    print(f"{DIM}{t(cfg, 'report')}{RESET}")
    kind = _ask(t(cfg, "report_type")).lower()
    if kind not in ("u", "p"):
        print(t(cfg, "invalid"))
        return

    fmt = _ask(t(cfg, "report_format")).lower() or "md"
    if fmt not in ("md", "json", "csv"):
        print(t(cfg, "invalid"))
        return

    if kind == "u":
        username = _ask(t(cfg, "enter"))
        if not username:
            return
        from osint_kit.report import build_user_report, user_report_markdown, write_json, write_csv, write_report
        data = build_user_report(
            username,
            platforms=_resolve_platforms(cfg),
            proxy=cfg.get("proxy") or None,
            with_variants=True,
        )
        fname = f"report_user_{username}.{fmt}"
        outdir = cfg.get("output_dir", "reports")
        os.makedirs(outdir, exist_ok=True)
        path = os.path.join(outdir, fname)
        if fmt == "md":
            write_report(path, user_report_markdown(data))
        elif fmt == "json":
            write_json(path, data)
        else:
            rows = []
            for item in data["found"]:
                rows.append({"type": "found", "platform": item["platform"], "url": item["url"], "variant": ""})
            for item in data["unknown"]:
                rows.append({"type": "unknown", "platform": item["platform"], "url": item["url"], "variant": ""})
            for item in data["variants"]:
                rows.append({"type": "variant", "platform": item["platform"], "url": item["url"], "variant": item["variant"]})
            write_csv(path, rows, ["type", "platform", "url", "variant"])
    else:
        raw = _ask(t(cfg, "phone_enter"))
        if not raw:
            return
        from osint_kit.report import build_phone_report, phone_report_markdown, write_json, write_report
        data = build_phone_report(raw)
        safe = re.sub(r"\W+", "_", raw)
        fname = f"report_phone_{safe}.{fmt}"
        outdir = cfg.get("output_dir", "reports")
        os.makedirs(outdir, exist_ok=True)
        path = os.path.join(outdir, fname)
        if fmt == "md":
            write_report(path, phone_report_markdown(data))
        else:
            write_json(path, data)

    print(t(cfg, "report_saved", path=path))


def choose_language(cfg):
    print(f"{DIM}en / ru{RESET}")
    v = _ask("> ").lower()
    if v in ("ru", "russian", "рус"):
        update_config(language="ru")
    elif v in ("en", "english", "eng"):
        update_config(language="en")
    else:
        print(t(cfg, "invalid"))


def do_proxy(cfg):
    cur = cfg.get("proxy") or "(не задан)"
    print(f"{DIM}{cur}{RESET}")
    v = _ask("Прокси (пусто — сбросить): ")
    update_config(proxy=v)
    print(f"Прокси: {v or '(не задан)'}")


def main():
    while True:
        cfg = load_config()
        lang = cfg.get("language", "en")
        os.system("cls" if os.name == "nt" else "clear")
        print(BANNER)
        print(MENU_RU if lang == "ru" else MENU_EN)
        choice = input(f"{BOLD}{CYAN}>{RESET} ").strip().lower()

        if choice == "1":
            do_user(cfg, with_variants=False)
        elif choice == "2":
            do_user(cfg, with_variants=True)
        elif choice == "3":
            do_select_platforms(cfg)
        elif choice == "4":
            do_domain(cfg)
        elif choice == "5":
            do_ip(cfg)
        elif choice == "6":
            do_exif(cfg)
        elif choice == "7":
            do_email(cfg)
        elif choice == "8":
            do_hash(cfg)
        elif choice == "9":
            do_headers(cfg)
        elif choice == "n":
            do_phone(cfg)
        elif choice == "o":
            do_report(cfg)
        elif choice == "p":
            do_proxy(cfg)
        elif choice == "l":
            choose_language(cfg)
        elif choice == "r":
            reset_config()
            print(t(cfg, "reset_done"))
        elif choice == "0":
            print(f"{DIM}{t(cfg, 'bye')}{RESET}")
            break
        else:
            print(f"{RED}{t(cfg, 'invalid')}{RESET}")
        input(f"\n{DIM}{t(cfg, 'back')}{RESET}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nbye")
        sys.exit(0)