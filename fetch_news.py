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
import urllib.parse
import urllib.request
from datetime import timedelta, timezone
from email.utils import parsedate_to_datetime

DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 3
QUERIES = [
    ('香港 (黑客 OR 資料外洩 OR 資料外泄 OR 勒索軟件 OR 網絡攻擊 OR 未經授權查閱 OR 入侵)', 'hl=zh-HK&gl=HK&ceid=HK:zh-Hant'),
    ('私隱專員公署 (外洩 OR 外泄 OR 通報)', 'hl=zh-HK&gl=HK&ceid=HK:zh-Hant'),
    ('"Hong Kong" (hacked OR "data breach" OR ransomware OR cyberattack OR "data leak")', 'hl=en-HK&gl=HK&ceid=HK:en'),
]

seen, rows = set(), []
for q, lang in QUERIES:
    url = f"https://news.google.com/rss/search?q={urllib.parse.quote_plus(q + f' when:{DAYS}d')}&{lang}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (news reader)"})
        xml = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
    except Exception as e:  # keep going with the other feeds
        print(f"# feed failed: {e}", file=sys.stderr)
        continue
    for item in re.findall(r"<item>(.*?)</item>", xml, re.S):
        title = html.unescape(re.search(r"<title>(.*?)</title>", item, re.S).group(1)).strip()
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
