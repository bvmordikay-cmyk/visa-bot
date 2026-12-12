import os, re, json, hashlib, requests
TOPIC = os.environ["NTFY_TOPIC"]
URLS = ["https://alger.mae.ro/", "https://eviza.mae.ro/"]
H = {"User-Agent": "Mozilla/5.0"}
def notify(t, m, p="5", click=None):
    h = {"Title": t, "Priority": p, "Tags": "rotating_light"}
    if click: h["Click"] = click
    r = requests.post(f"https://ntfy.sh/{TOPIC}", data=m.encode("utf-8"), headers=h, timeout=20)
    print("ntfy:", r.status_code)
def call():
    s, k = os.environ.get("TW_SID"), os.environ.get("TW_TOKEN")
    if not (s and k and os.environ.get("TW_TO") and os.environ.get("TW_FROM")): return
    r = requests.post(f"https://api.twilio.com/2010-04-01/Accounts/{s}/Calls.json",
        auth=(s, k), timeout=20, data={"To": os.environ["TW_TO"], "From": os.environ["TW_FROM"],
        "Twiml": "<Response><Say language='ar-SA'>انتبه، تغيرت صفحة فيزا رومانيا</Say></Response>"})
    print("call:", r.status_code)
def clean(html):
    html = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    t = re.sub(r"(?s)<[^>]+>", " ", html)
    t = re.sub(r"\d+", "", t)
    return re.sub(r"\s+", " ", t).strip()
state = json.load(open("state.json")) if os.path.exists("state.json") else {}
first = False
for u in URLS:
    try:
        r = requests.get(u, headers=H, timeout=30)
        t = clean(r.text)
        h = hashlib.md5(t.encode("utf-8")).hexdigest()
        print(u, r.status_code, "len:", len(t))
        if u not in state:
            state[u] = h; first = True
        elif state[u] != h:
            state[u] = h
            notify("Romania visa page CHANGED", u, "5", u); call()
        else:
            print("no change")
    except Exception as e:
        print("FAIL", u, repr(e))
json.dump(state, open("state.json", "w"))
if first: notify("Romania bot ready", "Baseline saved. Alerts are working.", "3")
