#!/usr/bin/env python3
"""
ابزار پیدا کردن Chat ID گروه پرایوت
─────────────────────────────────────
مراحل:
  1. توکن ربات رو اینجا بذار
  2. این فایل رو اجرا کن: python get_chat_id.py
  3. یه پیام در گروهت بفرست
  4. Chat ID رو در کنسول ببین و کپی کن
"""

import os
import requests
import time

# ← توکن ربات خودت رو در متغیر محیطی TELEGRAM_BOT_TOKEN قرار بده
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")

def get_updates():
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates"
    try:
        resp = requests.get(url, timeout=10)
        return resp.json()
    except Exception as e:
        print(f"خطا: {e}")
        return None

def main():
    print("=" * 50)
    print("🔍 ابزار پیدا کردن Chat ID")
    print("=" * 50)
    print()
    print("مرحله ۱: ربات رو به گروهت اضافه کن و Admin کن")
    print("مرحله ۲: یه پیام در گروه بفرست (مثلاً: سلام)")
    print("مرحله ۳: Enter بزن تا Chat ID نشون داده بشه")
    print()
    input("بعد از فرستادن پیام در گروه، Enter بزن...")
    print()

    data = get_updates()

    if not data or not data.get("ok"):
        print("❌ خطا در اتصال به تلگرام. توکن رو چک کن.")
        return

    results = data.get("result", [])
    if not results:
        print("❌ هیچ پیامی پیدا نشد.")
        print("   ← مطمئن شو ربات در گروهه و یه پیام فرستادی.")
        return

    found = {}
    for update in results:
        msg = update.get("message") or update.get("my_chat_member") or {}
        chat = msg.get("chat", {})
        if chat:
            chat_id   = chat.get("id")
            chat_type = chat.get("type", "")
            chat_title = chat.get("title") or chat.get("username") or chat.get("first_name") or "بدون نام"
            if chat_id and chat_id not in found:
                found[chat_id] = {"title": chat_title, "type": chat_type}

    if not found:
        print("❌ چتی پیدا نشد. دوباره در گروه پیام بفرست و Enter بزن.")
        return

    print("✅ چت‌های پیدا شده:")
    print()
    for chat_id, info in found.items():
        emoji = "👥" if "group" in info["type"] else "👤" if info["type"] == "private" else "📢"
        print(f"  {emoji}  {info['title']}")
        print(f"      نوع: {info['type']}")
        print(f"      Chat ID: {chat_id}   ← این رو کپی کن!")
        print()

    print("─" * 50)
    print("حالا فایل monitor.py رو باز کن و این خط رو پیدا کن:")
    print()
    print('  TELEGRAM_CHAT_ID = "YOUR_CHAT_ID_HERE"')
    print()
    print("و Chat ID بالا رو جاش بذار، مثلاً:")
    print()
    first_id = list(found.keys())[0]
    print(f'  TELEGRAM_CHAT_ID = "{first_id}"')
    print()

if __name__ == "__main__":
    main()
    input("Enter بزن تا بسته بشه...")
