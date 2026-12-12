import os, sys, requests
from playwright.sync_api import sync_playwright

URL = os.environ["VISA_URL"]
NO_SLOT_TEXT = os.environ["NO_SLOT_TEXT"]
TG_TOKEN = os.environ["TG_TOKEN"]
TG_CHAT = os.environ["TG_CHAT"]
TW_SID = os.environ["TWILIO_SID"]
TW_TOKEN = os.environ["TWILIO_TOKEN"]
TW_FROM = os.environ["TWILIO_FROM"]
TW_TO = os.environ["MY_PHONE"]

def telegram(msg):
    requests.post(f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage",
                  data={"chat_id": TG_CHAT, "text": msg}, timeout=20)

def call_me():
    twiml = ("<Response><Pause length='1'/>"
             "<Say language='ar-SA' loop='3'>تنبيه. مواعيد الفيزا مفتوحة الآن. استيقظ.</Say>"
             "</Response>")
    requests.post(f"https://api.twilio.com/2010-04-01/Accounts/{TW_SID}/Calls.json",
                  auth=(TW_SID, TW_TOKEN),
                  data={"To": TW_TO, "From": TW_FROM, "Twiml": twiml}, timeout=20)

def check():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(URL, timeout=60000, wait_until="networkidle")
        text = page.inner_text("body")
        browser.close()
    return NO_SLOT_TEXT not in text

if __name__ == "__main__":
    try:
        if check():
            telegram(f"🚨 مواعيد الفيزا مفتوحة! ادخل الآن:\n{URL}")
            call_me()
        else:
            print("لا توجد مواعيد")
    except Exception as e:
        telegram(f"⚠️ البوت لم يستطع فحص الصفحة: {e}")
        sys.exit(1)
