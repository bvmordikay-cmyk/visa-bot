import os, sys, requests
from playwright.sync_api import sync_playwright
URL = os.environ["VISA_URL"]
NO = os.environ["NO_SLOT_TEXT"]
TOPIC = os.environ["NTFY_TOPIC"]
def notify(t, m, p="5"):
    r = requests.post(f"https://ntfy.sh/{TOPIC}", data=m.encode("utf-8"),
        headers={"Title": t, "Priority": p, "Tags": "rotating_light"}, timeout=20)
    print("ntfy:", r.status_code)
def call():
    s, k = os.environ.get("TW_SID"), os.environ.get("TW_TOKEN")
    if not (s and k): return
    r = requests.post(f"https://api.twilio.com/2010-04-01/Accounts/{s}/Calls.json",
        auth=(s, k), timeout=20, data={"To": os.environ["TW_TO"], "From": os.environ["TW_FROM"],
        "Twiml": "<Response><Say language='ar-SA'>انتبه، موعد الفيزا فُتح الآن</Say></Response>"})
    print("call:", r.status_code)
def check():
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page()
        pg.goto(URL, timeout=60000, wait_until="networkidle")
        t = pg.inner_text("body"); b.close()
    print("len:", len(t), "| head:", t[:200].replace("\n", " "))
    return NO not in t
try:
    if check():
        notify("VISA SLOT OPEN", "Visa appointments may be open now"); call()
    else:
        print("no slots")
except Exception as e:
    print("ERROR:", repr(e))
    try: notify("Visa bot error", str(e)[:200], "3")
    except Exception as e2: print("ntfy fail:", repr(e2))
    sys.exit(1)
