import re
from urllib.parse import urlparse

SHORTENERS = (
    "bit.ly", "tinyurl.com", "goo.gl", "t.co", "is.gd", "cutt.ly",
    "rb.gy", "shorturl.at", "v.gd", "ow.ly", "s.id", "ad.fly",
)

URL_KEYWORDS = (
    "urgent", "segera", "verifikasi", "claim", "refund", "aktifkan",
    "suspended", "banned", "unlock", "harus cepat", "jangan tunda",
    "buktikan identitas",
)

TEXT_KEYWORDS = (
    "segera", "urgent", "verifikasi", "claim", "refund", "tanpa syarat",
    "akun anda", "update password", "password", "kredensial", "harus cepat",
    "jangan tunda", "buktikan identitas", "aktivasi akun", "taip kode",
    "apk",
)

POPULAR_DOMAIN_LABELS = (
    "bca", "bni", "mandiri", "dana", "bbri", "bsm", "kcb", "bsn", "uob", "cnb",
    "gojek", "grab", "shopee", "tokopedia", "lazada", "sber", "jd",
    "pos", "jne", "cso", "dpan", "tigo",
)

COMMON_MISSPELLINGS = (
    "banc", "bnn", "bkin", "bco", "mandir", "shope", "tokopedi",
    "jeok", "posco", "cso2",
)

IPV4_RE = re.compile(
    r"(?<![\d.])((25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9]?[0-9])\.){3}"
    r"(25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9]?[0-9])(?![\d.])"
)

URL_IN_TEXT_RE = re.compile(r"https?://[^\s]+")


def levenshtein(a, b):
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        cur = [i] + [0] * len(b)
        for j in range(1, len(b) + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)
        prev = cur
    return prev[-1]


def get_host(url):
    candidate = url if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url) else "http://" + url
    try:
        host = urlparse(candidate).hostname or ""
    except ValueError:
        host = ""
    return host.lower()


def is_typosquat(url):
    host = get_host(url)
    if not host:
        return False
    for label in host.split("."):
        cleaned = label.strip("-")
        if cleaned in COMMON_MISSPELLINGS:
            return True
        for pop in POPULAR_DOMAIN_LABELS:
            if len(cleaned) < 3 or len(pop) < 3:
                continue
            if cleaned != pop and levenshtein(cleaned, pop) <= 1:
                return True
    return False


def check_url(url):
    score = 0
    findings = []
    lowered = url.lower()
    for s in SHORTENERS:
        if s in lowered:
            findings.append("URL menggunakan shortener: " + s)
            score += 30
            break
    if re.search(r"\.apk(?![\w.-])", lowered) or lowered.rstrip("/").endswith(".apk"):
        findings.append("URL mengandung ekstensi .apk")
        score += 25
    ip_match = IPV4_RE.search(url)
    if ip_match:
        findings.append("URL mengandung alamat IP langsung: " + ip_match.group(0))
        score += 30
    if is_typosquat(url):
        findings.append(
            "Domain mirip dengan domain populer (potensi typosquatting): " + get_host(url)
        )
        score += 40
    for kw in URL_KEYWORDS:
        if kw in lowered:
            findings.append("URL mengandung kata kunci indikasi: " + kw)
            score += 15
    return score, findings


def check_text(text):
    score = 0
    findings = []
    lowered = text.lower()
    matched = set()
    for kw in TEXT_KEYWORDS:
        if kw in lowered:
            matched.add(kw)
    for kw in sorted(matched):
        findings.append("Teks mengandung kata kunci indikasi: " + kw)
        score += 15
    for m in URL_IN_TEXT_RE.finditer(text):
        sub_score, sub_findings = check_url(m.group(0))
        score += sub_score
        findings.extend(sub_findings)
    return min(100, score), findings


def analyze(url=None, text=None):
    score = 0
    findings = []
    if url:
        sub_score, sub_findings = check_url(url)
        score += sub_score
        findings.extend(sub_findings)
    if text:
        sub_score, sub_findings = check_text(text)
        score += sub_score
        findings.extend(sub_findings)
    score = min(100, score)
    if score >= 70:
        level = "BAHAYA"
    elif score >= 25:
        level = "WASPADA"
    else:
        level = "AMAN"
    return {"score": score, "level": level, "findings": findings, "url": url, "text": text}


def looks_like_url(s):
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", s):
        return True
    if s.startswith("www."):
        return True
    return False


def analyze_input(s):
    if looks_like_url(s):
        return analyze(url=s)
    return analyze(text=s)
