import requests

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0 Safari/537.36"
    )
}


def http_headers(url: str):
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    try:
        r = requests.get(url, timeout=12, allow_redirects=True, headers=HEADERS)
        return {
            "url": r.url,
            "status": r.status_code,
            "server": r.headers.get("Server"),
            "powered_by": r.headers.get("X-Powered-By"),
            "content_type": r.headers.get("Content-Type"),
            "headers": dict(r.headers),
        }
    except Exception as e:
        return {"error": str(e)}