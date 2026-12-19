#!/usr/bin/env python3
"""
تست اتصال به تلگرام
"""
import os
import requests

# ← مقادیر را از متغیر محیطی بخوانید
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID   = os.getenv("TELEGRAM_CHAT_ID", "")

def test():
    print("=" * 50)
    print("🔧 تست اتصال به تلگرام")
    print("=" * 50)

    # تست ۱: آیا توکن معتبره؟
    print("\n[1] چک کردن توکن ربات...")
    r = requests.get(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getMe", timeout=10)
    data = r.json()
    if data.get("ok"):
        bot = data["result"]
        print(f"    ✅ ربات پیدا شد: @{bot.get('username')} — {bot.get('first_name')}")
    else:
        print(f"    ❌ توکن اشتباهه! خطا: {data}")
        return

    # تست ۲: ارسال پیام
    print(f"\n[2] ارسال پیام به Chat ID: {TELEGRAM_CHAT_ID} ...")
    r2 = requests.post(
        f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
        json={
            "chat_id": TELEGRAM_CHAT_ID,
            "text": "✅ تست موفق! ربات به گروه وصله.",
            "parse_mode": "HTML"
        },
        timeout=10
    )
    data2 = r2.json()
    if data2.get("ok"):
        print("    ✅ پیام با موفقیت فرستاده شد! گروه رو چک کن.")
    else:
        print(f"    ❌ خطا در ارسال: {data2}")
        err = data2.get("description", "")
        if "not enough rights" in err or "kicked" in err:
            print("    ← ربات Admin گروه نیست یا کیک شده!")
        elif "chat not found" in err:
            print("    ← Chat ID اشتباهه یا ربات عضو گروه نیست!")
        elif "Forbidden" in err:
            print("    ← ربات از گروه حذف شده یا Admin نیست!")

if __name__ == "__main__":
    test()
    input("\nEnter بزن تا بسته بشه...")
