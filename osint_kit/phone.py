import re
from urllib.parse import quote_plus

import phonenumbers
from phonenumbers import carrier, geocoder, number_type, PhoneNumberType

SUPPORTED = {"998", "7", "380"}

SEARCH_ENGINES = {
    "google": "https://www.google.com/search?q={q}",
    "bing": "https://www.bing.com/search?q={q}",
    "duckduckgo": "https://duckduckgo.com/?q={q}",
    "yandex": "https://yandex.ru/search/?text={q}",
}

SITE_DORKS = [
    "site:t.me",
    "site:telegram.me",
    "site:vk.com",
    "site:ok.ru",
    "site:facebook.com",
    "site:instagram.com",
    "site:tiktok.com",
    "site:twitter.com",
    "site:linkedin.com",
    "site:avito.ru",
    "site:olx.uz",
]


def _type_name(t):
    names = {
        PhoneNumberType.MOBILE: "mobile",
        PhoneNumberType.FIXED_LINE: "fixed_line",
        PhoneNumberType.FIXED_LINE_OR_MOBILE: "fixed_or_mobile",
        PhoneNumberType.TOLL_FREE: "toll_free",
        PhoneNumberType.PREMIUM_RATE: "premium_rate",
        PhoneNumberType.SHARED_COST: "shared_cost",
        PhoneNumberType.VOIP: "voip",
        PhoneNumberType.PERSONAL_NUMBER: "personal",
        PhoneNumberType.PAGER: "pager",
        PhoneNumberType.UAN: "uan",
        PhoneNumberType.VOICEMAIL: "voicemail",
    }
    return names.get(t, "unknown")


def parse_phone(raw: str, default_region: str = "UZ"):
    raw = raw.strip().replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
    if raw.startswith("8") and len(raw) == 11:
        raw = "+7" + raw[1:]

    try:
        num = phonenumbers.parse(raw, default_region)
    except phonenumbers.NumberParseException as e:
        return {"error": f"parse error: {e}"}

    if not phonenumbers.is_valid_number(num):
        return {"error": "invalid number"}

    cc = str(num.country_code)
    if cc not in SUPPORTED:
        return {"error": f"unsupported country code +{cc}"}

    return {
        "input": raw,
        "e164": phonenumbers.format_number(num, phonenumbers.PhoneNumberFormat.E164),
        "international": phonenumbers.format_number(num, phonenumbers.PhoneNumberFormat.INTERNATIONAL),
        "national": phonenumbers.format_number(num, phonenumbers.PhoneNumberFormat.NATIONAL),
        "country_code": cc,
        "region": phonenumbers.region_code_for_number(num),
        "country": geocoder.country_name_for_number(num, "en"),
        "carrier": carrier.name_for_number(num, "en") or "unknown",
        "type": _type_name(number_type(num)),
        "valid": True,
    }


def search_links(e164: str) -> dict:
    digits = re.sub(r"\D", "", e164)
    query = quote_plus(f'"{digits}"')

    links = {name: tmpl.format(q=query) for name, tmpl in SEARCH_ENGINES.items()}
    dorks = {d: SEARCH_ENGINES["google"].format(q=quote_plus(f'"{digits}" {d}')) for d in SITE_DORKS}

    messengers = {
        "whatsapp": f"https://wa.me/{digits}",
        "telegram": f"https://t.me/+{digits}",
        "viber": f"viber://chat?number=%2B{digits}",
        "signal": f"https://signal.me/#p/+{digits}",
    }

    return {
        "engines": links,
        "site_dorks": dorks,
        "messengers": messengers,
        "raw": f'"{digits}"',
    }


def phone_info(raw: str, default_region: str = "UZ"):
    parsed = parse_phone(raw, default_region=default_region)
    if "error" in parsed:
        return parsed
    parsed["search"] = search_links(parsed["e164"])
    return parsed