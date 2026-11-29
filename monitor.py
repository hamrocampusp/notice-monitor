import os, re, json, requests
from bs4 import BeautifulSoup

SITES = {
    "IOST": "https://iost.tu.edu.np/notices",
    "FOHSS": "https://fohss.tu.edu.np/notices",
}
# Yo keyword haru title ma bhaye matra notification aauxa (khali [] rakhe sabai aauxa)
KEYWORDS = ["csit", "bit", "bca", "bachelor in information technology"]

TG_TOKEN = os.environ["TG_TOKEN"]
TG_CHAT = os.environ["TG_CHAT"]
STATE = "seen.json"

first_run = not os.path.exists(STATE)
seen = set(json.load(open(STATE))) if not first_run else set()

def matches(title):
    t = title.lower()
    return not KEYWORDS or any(re.search(r"\b" + re.escape(k) + r"\b", t) for k in KEYWORDS)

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
