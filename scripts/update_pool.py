import base64
import html
import json
import os
import re
import urllib.request
from urllib.parse import parse_qsl, quote, unquote, urlparse

RAW_LINKS = [
    "https://t.me/meliproxyy",
    "https://shadowmere.xyz/api/b64sub/",
    "https://cdn.jsdelivr.net/gh/proxyscrape/free-proxy-list@main/proxies/all/data.txt",
    "https://cdn.jsdelivr.net/gh/proxifly/free-proxy-list@main/proxies/protocols/socks5/data.txt",
    "https://cdn.jsdelivr.net/gh/proxifly/free-proxy-list@main/proxies/all/data.txt",
    "https://t.me/vpnbak",
    "https://t.me/v2ray_free_conf",
    "https://t.me/Gp_config",
    "https://t.me/V2rayuir",
    "https://t.me/fastkanfig",
    "https://t.me/oneclickvpnkeys",
    "https://t.me/FreakConfig",
    "https://t.me/+K4k8qWuVIxI1Y2I0",
    "https://t.me/Masir_Sefid",
    "https://t.me/configraygan",
    "https://t.me/ettehad_vpn",
    "https://t.me/flyv2ray",
    "https://t.me/v2rayNG_Matsuri",
    "https://t.me/ffreecoffee",
    "https://t.me/v2FreeHub",
    "https://v2freehub-sub.v2freehub.workers.dev/",
    "https://t.me/free1_vpn",
    "https://t.me/persianvpnhub",
    "https://t.me/DailyCfg",
]

PROTOCOLS = (
    "vmess://",
    "vless://",
    "trojan://",
    "ss://",
    "ssr://",
    "http://",
    "https://",
    "socks4://",
    "socks5://",
)

URI_REGEX = re.compile(
    r"(?:vmess|vless|trojan|ss|ssr|http|https|socks4|socks5)://[^\s<>\"\\]+",
    re.IGNORECASE,
)


def load_remote_sources_from_private_repo() -> list[str]:
    repo = os.getenv("PRIVATE_SOURCES_REPO", "freenetvt/channels.list").strip()
    file_path = os.getenv("PRIVATE_SOURCES_PATH", "channels/sources.txt").strip()
    token = os.getenv("PRIVATE_SOURCES_TOKEN", "").strip()

    if not repo or not token:
        return []

    api_url = f"https://api.github.com/repos/{repo}/contents/{file_path}"
    try:
        req = urllib.request.Request(
            api_url,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "Freenetvt-Pool-Updater",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="ignore"))

        if isinstance(data, dict) and data.get("encoding") == "base64" and data.get("content"):
            decoded = base64.b64decode(data["content"]).decode("utf-8", errors="ignore")
            urls: list[str] = []
            for line in decoded.splitlines():
                u = line.strip()
                if not u or u.startswith("#"):
                    continue
                urls.append(u)
            return urls
    except Exception as e:
        print(f"Warning: failed to load private sources ({repo}/{file_path}): {e}")

    return []


def normalize_source_url(url: str) -> tuple[str, str]:
    m = re.match(r"^https?://t\.me/([A-Za-z0-9_]+)/?$", url.strip())
    if m:
        return f"https://t.me/s/{m.group(1)}", "telegram"
    if "protocols/socks5" in url:
        return url, "socks5_list"
    if "proxyscrape" in url or "proxifly" in url:
        return url, "proxy_list"
    return url, "sub"


def detect_flag(label: str) -> str:
    m = re.search(r"[\U0001F1E6-\U0001F1FF]{2}", label or "")
    if m:
        return m.group(0)
    low = (label or "").lower()
    mapping = [
        ("🇩🇪", ["germany", "deutschland", "frankfurt", "de", "آلمان"]),
        ("🇺🇸", ["united states", "usa", "us", "dallas", "los angeles", "new york", "آمریکا", "ایالات متحده"]),
        ("🇳🇱", ["netherlands", "amsterdam", "nl", "هلند"]),
        ("🇬🇧", ["united kingdom", "uk", "gb", "london", "انگلیس", "بریتانیا"]),
        ("🇫🇷", ["france", "paris", "fr", "فرانسه"]),
        ("🇨🇦", ["canada", "toronto", "beauharnois", "ca", "کانادا"]),
        ("🇹🇷", ["turkey", "istanbul", "tr", "ترکیه"]),
        ("🇫🇮", ["finland", "helsinki", "fi", "فنلاند"]),
        ("🇸🇪", ["sweden", "stockholm", "se", "سوئد"]),
        ("🇨🇭", ["switzerland", "zurich", "ch", "سوئیس"]),
        ("🇦🇪", ["uae", "emirates", "dubai", "ae", "امارات"]),
        ("🇷🇺", ["russia", "moscow", "ru", "روسیه"]),
        ("🇯🇵", ["japan", "tokyo", "jp", "ژاپن"]),
        ("🇸🇬", ["singapore", "sg", "سنگاپور"]),
        ("🇭🇰", ["hong kong", "hk", "هنگ کنگ"]),
        ("🇹🇼", ["taiwan", "tw", "تایوان"]),
        ("🇮🇷", ["iran", "tehran", "ir", "ایران"]),
    ]
    for flag, keys in mapping:
        for k in keys:
            if re.search(r"(^|[^a-z0-9_])" + re.escape(k) + r"([^a-z0-9_]|$)", low):
                return flag
    return "🌐"


def tag_config(uri: str, fallback_label: str = "") -> str:
    proto = uri.split("://", 1)[0].lower()
    raw_label = fallback_label
    if "#" in uri:
        raw_label = unquote(uri.split("#", 1)[1]) or fallback_label
    if proto == "vmess":
        try:
            b64_part = uri.split("://", 1)[1].split("#", 1)[0]
            pad = "=" * ((4 - len(b64_part) % 4) % 4)
            data = json.loads(base64.b64decode(b64_part + pad).decode("utf-8", errors="ignore"))
            if isinstance(data, dict):
                if not raw_label:
                    raw_label = str(data.get("ps", ""))
                tag = f"{detect_flag(raw_label)} Freenetvt"
                data["ps"] = tag
                new_b64 = base64.b64encode(
                    json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
                ).decode("utf-8")
                return f"vmess://{new_b64}"
        except Exception:
            pass
    tag = f"{detect_flag(raw_label)} Freenetvt"
    base_uri = uri.split("#", 1)[0]
    return f"{base_uri}#{quote(tag)}"


def canonical_key(uri: str) -> str:
    """کلید یکتا برای جلوگیری از تکراری شدن کانفیگ در کل محتوای ساب بدون وابستگی به تگ/اسم."""
    u = uri.strip()
    scheme = u.split("://", 1)[0].lower() if "://" in u else ""

    if scheme == "vmess":
        try:
            b64_part = u[8:].split("#", 1)[0].split("?", 1)[0].strip()
            b64_part += "=" * ((-len(b64_part)) % 4)
            data = json.loads(base64.b64decode(b64_part).decode("utf-8", errors="ignore"))
            if isinstance(data, dict):
                core = {
                    "scheme": "vmess",
                    "add": str(data.get("add", "")).strip().strip("[]").lower(),
                    "port": str(data.get("port", "")).strip(),
                    "id": str(data.get("id", "")).strip(),
                    "net": str(data.get("net", "")).strip().lower(),
                    "type": str(data.get("type", "")).strip().lower(),
                    "host": str(data.get("host", "")).strip().lower(),
                    "path": str(data.get("path", "")).strip(),
                    "tls": str(data.get("tls", "")).strip().lower(),
                    "sni": str(data.get("sni", "")).strip().lower(),
                }
                return json.dumps(core, sort_keys=True, ensure_ascii=False)
        except Exception:
            pass

    no_frag = u.split("#", 1)[0]
    parsed = urlparse(no_frag)
    host = (parsed.hostname or "").strip().strip("[]").lower()
    port = parsed.port or 0
    userinfo = (parsed.username or "").strip()
    if parsed.password:
        userinfo = f"{userinfo}:{parsed.password.strip()}"
    sorted_query = sorted(parse_qsl(parsed.query, keep_blank_values=True))
    core_url = {
        "scheme": scheme,
        "userinfo": userinfo,
        "host": host,
        "port": port,
        "path": parsed.path.rstrip("/"),
        "query": sorted_query,
    }
    return json.dumps(core_url, sort_keys=True, ensure_ascii=False)


def load_existing_sub(path: str = "sub.txt") -> list[str]:
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return [line.strip() for line in f.read().splitlines() if line.strip().startswith(PROTOCOLS)]
    except Exception:
        return []


def main() -> None:
    remote_sources = load_remote_sources_from_private_repo()
    if remote_sources:
        print(f"Loaded {len(remote_sources)} sources from private repo")
        sources = list(dict.fromkeys(remote_sources))
    else:
        print("Using fallback RAW_LINKS")
        sources = list(dict.fromkeys(RAW_LINKS))

    # کلید یکتا -> لینک تگ‌خورده نهایی (اولویت با کانفیگ‌های تازه‌دریافت‌شده است تا تکراری ایجاد نشود)
    by_key: dict[str, str] = {}

    for raw_url in sources:
        target_url, src_type = normalize_source_url(raw_url)
        try:
            req = urllib.request.Request(target_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                content = resp.read().decode("utf-8", errors="ignore").strip()

                if src_type == "telegram":
                    content = html.unescape(re.sub(r"<[^>]+>", "\n", content))
                elif "://" not in content and "." not in content[:40]:
                    try:
                        pad = "=" * ((4 - len(content) % 4) % 4)
                        content = base64.b64decode(content + pad).decode("utf-8", errors="ignore")
                    except Exception:
                        pass

                matches = URI_REGEX.findall(content)
                for line in matches:
                    line = line.strip()
                    if line.startswith(PROTOCOLS):
                        tagged = tag_config(line)
                        by_key[canonical_key(tagged)] = tagged

                if src_type in ("socks5_list", "proxy_list"):
                    default_proto = "socks5" if src_type == "socks5_list" else "http"
                    for line in content.splitlines():
                        line = line.strip()
                        if re.match(r"^\d{1,3}(?:\.\d{1,3}){3}:\d{2,5}$", line):
                            uri = f"{default_proto}://{line}"
                            tagged = tag_config(uri, line)
                            by_key[canonical_key(tagged)] = tagged

        except Exception as e:
            print(f"Skip {raw_url}: {e}")

    # ادغام کانفیگ‌های قبلیِ sub.txt طوری که در کل محتوای ساب هیچ کلید تکراری‌ای باقی نماند
    for old_uri in load_existing_sub("sub.txt"):
        k = canonical_key(old_uri)
        if k not in by_key:
            by_key[k] = tag_config(old_uri)

    final_list = sorted(by_key.values())

    with open("sub.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(final_list))

    b64_data = base64.b64encode("\n".join(final_list).encode("utf-8")).decode("utf-8")
    with open("sub_b64.txt", "w", encoding="utf-8") as f:
        f.write(b64_data)

    print(f"Total unique configs in sub.txt: {len(final_list)}")


if __name__ == "__main__":
    main()
