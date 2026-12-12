import os, sys, requests
from playwright.sync_api import sync_playwright

URL = os.environ["VISA_URL"]
NO_SLOT_TEXT = os.environ["NO_SLOT_TEXT"]
TOPIC = os.environ["NTFY_TOPIC"]

def notify(title, msg, prio="5"):
    requests.post(f"https://ntfy.sh/{TOPIC}", data=msg.encode("utf-8"),
                  headers={"Title": title, "Priority": prio,
                           "Tags": "rotating_light", "Click": URL}, timeout=20)

def check():
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page()
        page.goto(URL, timeout=60000, wait_until="networkidle")
        text = page.inner_text("body")
        b.close()
    return NO_SLOT_TEXT not in text

if __name__ == "__main__":
    try:
        if check():
            notify("VISA SLOT OPEN", "Visa appointments may be open now. Tap to open.")
        else:
            print("no slots")
    except Exception as e:
        notify("Visa bot error", str(e), "3")
        sys.exit(1)
