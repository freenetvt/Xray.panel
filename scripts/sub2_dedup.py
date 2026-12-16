from pathlib import Path
import base64
import json

INPUT_FILE = Path("sub.txt")
OUTPUT_FILE = Path("sub2.txt")

SCHEMES = (
    "vmess://", "vless://", "trojan://", "ss://", "ssr://",
    "hysteria2://", "hy2://", "tuic://", "wg://", "wireguard://",
    "socks4://", "socks5://", "http://", "https://"
)

def decode_if_base64(text: str) -> str:
    raw = text.strip()
    if "://" in raw:
        return raw
    try:
        padded = raw + "=" * ((4 - len(raw) % 4) % 4)
        decoded = base64.b64decode(padded).decode("utf-8", errors="ignore")
        if "://" in decoded:
            return decoded
    except Exception:
        pass
    return raw

def dedup_key(uri: str) -> str:
    s = uri.strip()
    low = s.lower()
    if low.startswith("vmess://"):
        try:
            b64 = s[8:].split("#", 1)[0]
            padded = b64 + "=" * ((4 - len(b64) % 4) % 4)
            data = json.loads(base64.b64decode(padded).decode("utf-8", errors="ignore"))
            return f"vmess|{data.get('add','')}|{data.get('port','')}|{data.get('id','')}|{data.get('net','')}|{data.get('path','')}|{data.get('sni','')}"
        except Exception:
            pass
    return s.split("#", 1)[0].strip()

def main():
    if not INPUT_FILE.exists():
        print("sub.txt not found")
        return

    content = decode_if_base64(INPUT_FILE.read_text(encoding="utf-8", errors="ignore"))
    seen = set()
    unique_configs = []

    for line in content.splitlines():
        item = line.strip()
        if not item.lower().startswith(SCHEMES):
            continue
        key = dedup_key(item)
        if key in seen:
            continue
        seen.add(key)
        unique_configs.append(item)

    OUTPUT_FILE.write_text(
        "\n".join(unique_configs) + ("\n" if unique_configs else ""),
        encoding="utf-8"
    )
    print(f"Saved {len(unique_configs)} unique configs to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
