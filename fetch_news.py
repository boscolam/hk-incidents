#!/usr/bin/env python3
"""Print recent Hong Kong breach / hacking headlines from Google News RSS.

Usage: python3 -I fetch_news.py [days]   (default 3)
Output: one line per article, newest first: date | title | link
(date = Hong Kong time 'YYYY-MM-DD HH:MM', or 'YYYY-MM-DD' when Google only gives the date)
(Used instead of WebSearch, which is blocked by the Vertex AI org policy.)
"""
import html
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import timedelta, timezone
from email.utils import parsedate_to_datetime

DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 3
ZH = 'hl=zh-HK&gl=HK&ceid=HK:zh-Hant'
EN = 'hl=en-HK&gl=HK&ceid=HK:en'
QUERIES = [
    ('香港 (黑客 OR 資料外洩 OR 資料外泄 OR 勒索軟件 OR 網絡攻擊 OR 未經授權查閱 OR 入侵)', ZH),
    ('私隱專員公署 (外洩 OR 外泄 OR 通報)', ZH),
    ('"Hong Kong" (hacked OR "data breach" OR ransomware OR cyberattack OR "data leak")', EN),
    # Headlines that avoid 外洩 / 香港, e.g. 「中大圖書館網頁伺服器遭攻擊 稱暫未泄資料」 (HK edition keeps it local)
    ('(遭攻擊 OR 受攻擊 OR 遭入侵 OR 被入侵 OR 遭駭 OR 被駭 OR 網絡安全事故 OR 資訊保安事故 OR 保安事故 '
     'OR 未經授權存取 OR 異常存取 OR 洩露 OR 泄露 OR 洩漏 OR 泄漏 OR 未泄 OR 未洩)', ZH),
    ('(私隱公署 OR 私隱署) (循規審查 OR 接獲通報 OR 資料外洩事故 OR 回覆)', ZH),
    # English headlines without the exact phrase "data breach", e.g. "Turnitin breach across 4 Hong Kong schools"
    ('"Hong Kong" (breach OR compromised OR "privacy watchdog" OR "unauthorised access" OR "unauthorized access" '
     'OR "security incident" OR "cyber incident")', EN),
]

seen, rows = set(), []
for n, (q, lang) in enumerate(QUERIES):
    if n:
        time.sleep(2)  # space the requests out; Google News answers bursts with HTTP 429
    url = f"https://news.google.com/rss/search?q={urllib.parse.quote_plus(q + f' when:{DAYS}d')}&{lang}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (news reader)"})
        xml = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
    except Exception as e:  # keep going with the other feeds
        print(f"# feed failed: {e}", file=sys.stderr)
        continue
    for item in re.findall(r"<item>(.*?)</item>", xml, re.S):
        title = html.unescape(re.search(r"<title>(.*?)</title>", item, re.S).group(1)).strip()
        # keep the output at 3 '|'-separated fields: SCMP titles look like "Exclusive | 16,000 affected ..."
        title = title.replace('|', '｜')
        link = re.search(r"<link>(.*?)</link>", item, re.S).group(1).strip()
        try:
            when = parsedate_to_datetime(re.search(r"<pubDate>(.*?)</pubDate>", item).group(1))
        except Exception:
            continue
        if title in seen:
            continue
        seen.add(title)
        rows.append((when, title, link))

HKT = timezone(timedelta(hours=8))
for when, title, link in sorted(rows, reverse=True):
    # Google News reports older stories at exactly HH:00:00 GMT when only the date is known
    stamp = f"{when:%Y-%m-%d}" if (when.minute == 0 and when.second == 0) else f"{when.astimezone(HKT):%Y-%m-%d %H:%M}"
    print(f"{stamp} | {title} | {link}")
