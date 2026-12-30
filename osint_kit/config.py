import json
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.json"

DEFAULTS = {
    "language": "ru",
    "platforms": "all",
    "output_dir": "reports",
    "variants": False,
    "proxy": "",
}


def load_config() -> dict:
    if not CONFIG_PATH.exists():
        save_config(DEFAULTS)
        return dict(DEFAULTS)
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        return dict(DEFAULTS)
    out = dict(DEFAULTS)
    out.update({k: v for k, v in data.items() if k in DEFAULTS})
    return out


def save_config(cfg: dict) -> None:
    CONFIG_PATH.write_text(
        json.dumps(cfg, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def reset_config() -> dict:
    save_config(DEFAULTS)
    return dict(DEFAULTS)


def update_config(**kw) -> dict:
    cfg = load_config()
    cfg.update({k: v for k, v in kw.items() if k in DEFAULTS})
    save_config(cfg)
    return cfg