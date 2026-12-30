import re

RULES = [
    (r"^[a-f0-9]{32}$", "MD5"),
    (r"^[a-f0-9]{40}$", "SHA-1"),
    (r"^[a-f0-9]{56}$", "SHA-224"),
    (r"^[a-f0-9]{64}$", "SHA-256"),
    (r"^[a-f0-9]{96}$", "SHA-384"),
    (r"^[a-f0-9]{128}$", "SHA-512"),
    (r"^[a-fA-F0-9]{32}$", "MD5"),
    (r"^\$2[aby]\$.{56}$", "bcrypt"),
    (r"^\$argon2(id|i|d)\$.*", "Argon2"),
    (r"^\$1\$.*", "MD5-crypt"),
    (r"^\$5\$.*", "SHA-256-crypt"),
    (r"^\$6\$.*", "SHA-512-crypt"),
]


def identify_hash(value: str):
    value = value.strip()
    matches = []
    for pattern, name in RULES:
        if re.match(pattern, value):
            matches.append(name)
    return {"value": value, "length": len(value), "matches": matches or ["unknown"]}