import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import time
import signal
import sys
import json
from datetime import datetime, UTC, timedelta
import sqlite3
import csv
import os
import random


class SafeChrome(uc.Chrome):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def quit(self):
        try:
            super().quit()
        except:
            pass


driver = None
all_reviews_global = []


def signal_handler(sig, frame):
    print("\nCtrl+C detected! Saving collected reviews...")
    global driver, all_reviews_global
    if all_reviews_global:
        csv_filename = "two_restaurant_reviews_interrupt.csv"
        with open(csv_filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["restaurant_name", "reviewer_name", "review_date", "text"])
            writer.writeheader()
            csv_reviews = [
                {
                    "restaurant_name": r["restaurant_name"],
                    "reviewer_name": r["reviewer_name"],
                    "review_date": r["date"],
                    "text": r["text"]
                } for r in all_reviews_global
            ]
            writer.writerows(csv_reviews)
        print(f"Saved {len(all_reviews_global)} reviews to {csv_filename}")

        json_filename = "two_restaurant_reviews_interrupt.json"
        with open(json_filename, "w", encoding="utf-8") as f:
            json.dump(all_reviews_global, f, indent=4, ensure_ascii=False)
        print(f"Saved {len(all_reviews_global)} reviews to {json_filename}")

    if driver is not None:
        driver.quit()
        print("Driver closed due to interrupt.")
    sys.exit(0)


signal.signal(signal.SIGINT, signal_handler)


def init_driver(proxy=None):
    options = uc.ChromeOptions()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--start-maximized")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--no-sandbox")
    options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36")
    options.add_argument("--disable-extensions")
    if proxy:
        options.add_argument(f"--proxy-server={proxy}")
    try:
        driver = SafeChrome(options=options, headless=False)
        driver.maximize_window()
        driver.delete_all_cookies()
        return driver
    except Exception as e:
        print(f"Driver init failed: {str(e)}")
        return None


def parse_relative_date(date_str):
    now = datetime.now(UTC)
    date_str = date_str.lower().strip()
    if 'ago' in date_str:
        parts = date_str.split()
        if len(parts) < 2:
            return now
        num, unit = parts[0], parts[1]
        try:
            num = int(num)
        except ValueError:
            return now
        if 'minute' in unit:
            return now - timedelta(minutes=num)
        elif 'hour' in unit:
            return now - timedelta(hours=num)
        elif 'day' in unit:
            return now - timedelta(days=num)
        elif 'week' in unit:
            return now - timedelta(weeks=num)
        elif 'month' in unit:
            return now - timedelta(days=num * 30)
        elif 'year' in unit:
            return now - timedelta(days=num * 365)
    else:
        try:
            # Handle "Mar 2025" format
            if '•' in date_str:
                date_part = date_str.split('•')[0].strip()
                return datetime.strptime(date_part, "%b %Y").replace(tzinfo=UTC)
            return datetime.strptime(date_str, "%B %d, %Y").replace(tzinfo=UTC)
        except ValueError:
            return now
    return now
