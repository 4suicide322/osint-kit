import re
import json
import base64
import hashlib
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

PLATFORMS = {
    "github": {"url": "https://github.com/{u}", "cat": "dev"},
    "gitlab": {"url": "https://gitlab.com/{u}", "cat": "dev"},
    "bitbucket": {"url": "https://bitbucket.org/{u}", "cat": "dev"},
    "reddit": {"url": "https://www.reddit.com/user/{u}", "cat": "social"},
    "telegram": {"url": "https://t.me/{u}", "cat": "messenger"},
    "steam": {"url": "https://steamcommunity.com/id/{u}", "cat": "gaming"},
    "twitch": {"url": "https://www.twitch.tv/{u}", "cat": "video"},
    "youtube": {"url": "https://www.youtube.com/@{u}", "cat": "video"},
    "tiktok": {"url": "https://www.tiktok.com/@{u}", "cat": "video"},
    "instagram": {"url": "https://www.instagram.com/{u}/", "cat": "social"},
    "twitter": {"url": "https://twitter.com/{u}", "cat": "social"},
    "pinterest": {"url": "https://www.pinterest.com/{u}/", "cat": "social"},
    "soundcloud": {"url": "https://soundcloud.com/{u}", "cat": "audio"},
    "medium": {"url": "https://medium.com/@{u}", "cat": "blog"},
    "devto": {"url": "https://dev.to/{u}", "cat": "blog"},
    "habr": {"url": "https://habr.com/ru/users/{u}/", "cat": "blog"},
    "vk": {"url": "https://vk.com/{u}", "cat": "social"},
    "ok": {"url": "https://ok.ru/{u}", "cat": "social"},
    "lastfm": {"url": "https://www.last.fm/user/{u}", "cat": "audio"},
    "spotify": {"url": "https://open.spotify.com/user/{u}", "cat": "audio"},
    "producthunt": {"url": "https://www.producthunt.com/@{u}", "cat": "dev"},
    "keybase": {"url": "https://keybase.io/{u}", "cat": "dev"},
    "pastebin": {"url": "https://pastebin.com/u/{u}", "cat": "dev"},
    "replit": {"url": "https://replit.com/@{u}", "cat": "dev"},
    "codepen": {"url": "https://codepen.io/{u}", "cat": "dev"},
    "dribbble": {"url": "https://dribbble.com/{u}", "cat": "design"},
    "behance": {"url": "https://www.behance.net/{u}", "cat": "design"},
    "flickr": {"url": "https://www.flickr.com/people/{u}", "cat": "photo"},
    "deviantart": {"url": "https://www.deviantart.com/{u}", "cat": "art"},
    "patreon": {"url": "https://www.patreon.com/{u}", "cat": "other"},
}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

SPECIAL_CHECKS = {
    "telegram": lambda r: "tgme_page_extra" in r.text or "tgme_page_title" in r.text,
    "instagram": lambda r: "login" not in r.url.lower(),
    "twitter": lambda r: "login" not in r.url.lower() and "i/flow" not in r.url.lower(),
    "reddit": lambda r: "page not found" not in r.text.lower(),
}

USERNAME_RE = re.compile(r"[A-Za-z0-9_.-]{2,32}")
CACHE_PATH = Path(__file__).resolve().parent.parent / ".cache.json"
CACHE_TTL = 24 * 3600


def _load_cache():
    if not CACHE_PATH.exists():
        return {}
    try:
        return json.loads(CACHE_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save_cache(cache):
    try:
        CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass


def _validate(username: str) -> None:
    if not USERNAME_RE.fullmatch(username):
        raise ValueError("username must be 2-32 chars: letters, digits, _ . -")


def _resolve_platforms(selected):
    if selected is None or selected == "all":
        return list(PLATFORMS.keys())
    if isinstance(selected, (list, tuple, set)):
        names = [str(x).strip().lower() for x in selected]
        return [n for n in names if n in PLATFORMS]
    return list(PLATFORMS.keys())


def generate_variants(username: str, max_total: int = 260) -> list[str]:
    u = username.lower()
    out = set()

    base = re.sub(r"[_.-]?\d+$", "", u)
    parts = re.split(r"[_.-]", base) if base else []
    first = parts[0] if parts else u
    last = parts[-1] if parts else u

    bases = {base, first, last}
    for b in bases:
        if not b:
            continue
        if "_" in b:
            out.add(b.replace("_", ""))
            out.add(b.replace("_", "."))
            out.add(b.replace("_", "-"))
        out.add(b.replace("_", "").replace(".", "").replace("-", ""))
        for n in range(1, 21):
            out.add(f"{b}_{n}")
            out.add(f"{b}{n}")
            out.add(f"{b}.{n}")
            out.add(f"{b}-{n}")
        for suf in ("01", "007", "11", "111", "123", "228", "666"):
            out.add(f"{b}_{suf}")
            out.add(f"{b}{suf}")

    if "_" in u:
        out.add(u.replace("_", ""))
        out.add(u.replace("_", "."))
        out.add(u.replace("_", "-"))

    out.discard(u)

    def score(x):
        return (x.count("_") + x.count(".") + x.count("-"), len(x))

    return sorted(out, key=score)[:max_total]


_TT_CS_RE = re.compile(r'cs\s*[:=]\s*["\']([A-Za-z0-9+/=]+)["\']')
_TT_WCI_RE = re.compile(r'wci\s*[:=]\s*["\']([^"\']+)["\']')


def _solve_pow(prefix: bytes, expected: bytes, max_iter: int = 2_000_000):
    target = expected.decode("utf-8", errors="ignore").strip().lower()
    for i in range(max_iter):
        h = hashlib.sha256(prefix + str(i).encode()).hexdigest()
        if h == target:
            return i
    return None


def _solve_tiktok_challenge(html: str):
    m_cs = _TT_CS_RE.search(html)
    if not m_cs:
        return None
    try:
        raw = base64.b64decode(m_cs.group(1))
        obj = json.loads(raw)
    except Exception:
        return None

    prefix_b64 = obj.get("prefix")
    expected_b64 = obj.get("expected")
    if not prefix_b64 or not expected_b64:
        return None

    try:
        prefix = base64.b64decode(prefix_b64)
        expected = base64.b64decode(expected_b64)
    except Exception:
        return None

    i = _solve_pow(prefix, expected)
    if i is None:
        return None

    obj["d"] = i
    cookie_value = base64.b64encode(json.dumps(obj, separators=(",", ":")).encode()).decode()
    cookie_name = "wci"
    m_wci = _TT_WCI_RE.search(html)
    if m_wci:
        cookie_name = m_wci.group(1)
    return (cookie_name, cookie_value)


def _check_tiktok(session: requests.Session, username: str, timeout: int = 10):
    url = f"https://www.tiktok.com/@{username}"
    for attempt in range(2):
        try:
            r = session.get(url, timeout=timeout, allow_redirects=True)

            if r.status_code == 403:
                return ("tiktok", url, "blocked")

            body = r.text

            if "statusCode" not in body and ("slardar" in body.lower() or 'id="cs"' in body):
                solved = _solve_tiktok_challenge(body)
                if solved:
                    cname, cval = solved
                    session.cookies.set(cname, cval, domain=".tiktok.com")
                    continue
                return ("tiktok", url, "unknown")

            m = re.search(r'"statusCode"\s*:\s*(\d+)', body)
            if m:
                code = m.group(1)
                if code == "0":
                    if '"userInfo"' in body or '"uniqueId"' in body:
                        return ("tiktok", url, "found")
                    if attempt == 0:
                        continue
                    return ("tiktok", url, "unknown")
                if code in ("10202", "10221"):
                    return ("tiktok", url, "notfound")
                return ("tiktok", url, "unknown")

            if attempt == 0:
                continue
            return ("tiktok", url, "unknown")
        except requests.exceptions.Timeout:
            return ("tiktok", url, "blocked")
        except requests.RequestException:
            return ("tiktok", url, "unknown")
    return ("tiktok", url, "unknown")


def _make_session(proxy=None):
    session = requests.Session()
    session.headers.update(HEADERS)
    if proxy:
        session.proxies = {"http": proxy, "https": proxy}
    return session


def _check_one(session, name, username, timeout=8):
    if name == "tiktok":
        return _check_tiktok(session, username, timeout=timeout)

    url = PLATFORMS[name]["url"].format(u=username)
    try:
        r = session.get(url, timeout=timeout, allow_redirects=True)
        if r.status_code == 404:
            status = "notfound"
        elif r.status_code == 200:
            checker = SPECIAL_CHECKS.get(name)
            if checker:
                status = "found" if checker(r) else "notfound"
            else:
                status = "found"
        elif r.status_code in (301, 302, 303, 307, 308):
            low = r.url.lower()
            if any(k in low for k in ("login", "signin", "notfound", "404")):
                status = "notfound"
            else:
                status = "unknown"
        else:
            status = "unknown"
    except requests.RequestException:
        status = "unknown"
    return (name, url, status)


def check_username(username: str, platforms=None, timeout: int = 8, max_workers: int = 12, proxy=None, use_cache: bool = True):
    _validate(username)
    names = _resolve_platforms(platforms)

    cache = _load_cache() if use_cache else {}
    key = f"{username}|{','.join(names)}"
    now = time.time()

    if use_cache and key in cache:
        entry = cache[key]
        if now - entry.get("ts", 0) < CACHE_TTL:
            return [tuple(x) for x in entry.get("results", [])]

    session = _make_session(proxy)

    results = []
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = [pool.submit(_check_one, session, name, username, timeout) for name in names]
        for fut in as_completed(futures):
            results.append(fut.result())

    order = {n: i for i, n in enumerate(names)}
    results.sort(key=lambda x: order.get(x[0], 999))

    if use_cache:
        cache[key] = {"ts": now, "results": results}
        _save_cache(cache)

    return results