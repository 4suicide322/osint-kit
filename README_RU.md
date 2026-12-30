# osint-kit

Все-в-одном OSINT CLI: юзернеймы, телефоны, домены, IP, EXIF, email, хеши и HTTP-заголовки.

[English version](README.md)

## Возможности

- **Поиск по юзернейму** — проверка ника по 30 платформам.
- **Варианты (fuzzy)** — генерация возможных вариантов (`example_user_1` → `example_user`, `user_11`, ...) и их проверка.
- **TikTok** — решение challenge (SHA-256 POW), поддержка локального SOCKS5-прокси для заблокированных регионов.
- **Проверка телефона** — UZ (+998), KZ (+7), RU (+7), UA (+380): страна, оператор, тип, поисковые ссылки, `site:`-дорки и ссылки на мессенджеры (`wa.me`, `t.me`, `viber`, `signal`).
- **Разведка домена** — WHOIS, DNS (A, AAAA, MX, NS, TXT), поддомены через crt.sh, robots.txt/sitemap.xml, Wayback Machine, IP/гео.
- **IP-геолокация** — город, регион, страна, провайдер, часовой пояс, reverse DNS, whois.
- **EXIF** — метаданные фото, GPS-координаты и ссылка на Google Maps.
- **Email / MX** — MX, A, AAAA, TXT, SPF, DMARC и поиск хостов.
- **Определение хеша** — MD5, SHA-1/224/256/384/512, bcrypt, Argon2, crypt-варианты.
- **HTTP-заголовки** — server, powered-by, content-type и полный дамп заголовков.
- **Отчёты** — сохранение отчётов по юзеру/номеру в Markdown, JSON или CSV (для Obsidian).
- **Кэш** — результаты поиска по юзернейму кэшируются на 24 часа (`.cache.json`).

## Установка

    pip install .
    pip install "requests[socks]"

## Запуск

    python main.py

Или через установленный CLI:

    osint-kit user example_user
    osint-kit domain example.com
    osint-kit ip 8.8.8.8
    osint-kit exif photo.jpg

## Меню

    python main.py

    1  Поиск по юзернейму
    2  Юзернейм + варианты (TikTok fuzzy)
    3  Выбрать платформы
    4  Разведка домена
    5  IP-геолокация
    6  EXIF
    7  Email / MX
    8  Тип хеша
    9  HTTP-заголовки
    n  Проверка номера
    o  Отчёт (md/json/csv)
    p  Прокси
    l  Язык (en/ru)
    r  Сброс настроек
    0  Выход

## TikTok и прокси

TikTok заблокирован в некоторых регионах (например, в Узбекистане). `osint-kit` поддерживает локальный SOCKS5-прокси:

1. Установи Hiddify (или любой VPN-клиент с локальным SOCKS5).
2. Включи режим **«Только прокси»** — Hiddify слушает `127.0.0.1:12334`.
3. В `osint-kit`: `p` → `socks5h://127.0.0.1:12334`.

TikTok может отвечать `403` для выходов Cloudflare WARP — `osint-kit` помечает это как `blocked`. Если так — переподключи VPN или используй другой конфиг.

## Отчёты

Отчёт по юзеру:

    o → u → example_user → md

Сохраняет `reports/report_user_example_user.md` с точными совпадениями и вариантами (для Obsidian).

Отчёт по номеру:

    o → p → +998901234567 → md

Сохраняет `reports/report_phone_+998901234567.md` с оператором, типом, поисковыми ссылками и мессенджерами.

Форматы: `md`, `json`, `csv`.

## Конфиг

`config.json` создаётся при первом запуске:

    {
      "language": "ru",
      "platforms": "all",
      "output_dir": "reports",
      "variants": false,
      "proxy": ""
    }
	
	
	![demo](docs/demo.png)
	
	

## Лицензия

MIT