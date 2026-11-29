import os, re, json, requests
from bs4 import BeautifulSoup

SITES = {
    "IOST": "https://iost.tu.edu.np/notices",
    "FOHSS": "https://fohss.tu.edu.np/notices",
}

# Filter band garna chahe FILTER = False garnu (sabai notice aauxa)
FILTER = False
KEYWORDS = [
    "csit", "bca",
    "bachelor in information technology",
    "bachelor of information technology",
    "bachelor of computer application",
    "bachelor of computer applications",
    "सीएसआईटी", "बीसीए", "बीआईटी", "बि.सि.ए", "सि.एस.आई.टी",
]

TG_TOKEN = os.environ["TG_TOKEN"]
TG_CHAT = os.environ["TG_CHAT"]
STATE = "seen.json"

first_run = not os.path.exists(STATE)
seen = set(json.load(open(STATE))) if not first_run else set()

def clean(s):
    s = s.lower().replace(".", "").replace("-", "")
    for a, b in [("ी", "ि"), ("ू", "ु"), ("ई", "इ"), ("ऊ", "उ")]:
        s = s.replace(a, b)
    return s

def matches(title):
    if not FILTER:
        return True
    t = clean(title)
    if re.search(r"(?<![a-z])bit(?![a-z])", t):
        return True
    t_nospace = re.sub(r"\s+", "", t)
    return any(re.sub(r"\s+", "", clean(k)) in t_nospace for k in KEYWORDS)

for name, url in SITES.items():
    r = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
    soup = BeautifulSoup(r.text, "html.parser")
    for a in soup.find_all("a", href=re.compile(r"/notices/\d+$")):
        link = a["href"]
        title = a.get_text(strip=True)
        key = f"{name}:{link}"
        if not title or key in seen:
            continue
        seen.add(key)
        if not first_run and matches(title):
            requests.post(
                f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage",
                data={"chat_id": TG_CHAT, "text": f"🔔 [{name}] {title}\n{link}"},
            )

json.dump(sorted(seen), open(STATE, "w"), ensure_ascii=False)
