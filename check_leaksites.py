#!/usr/bin/env python3
"""List Hong Kong victims recently claimed on ransomware leak sites, via public clear-web trackers.

Usage: python3 -I check_leaksites.py [days]   (default 7)

Sources (clear web only - this script never contacts .onion sites and never downloads leaked data):
  - ransomware.live  /v2/countryvictims/HK  and  /v2/recentvictims
  - ransomlook.io    /api/recent
A listing is only a CLAIM by a criminal group. Before adding anything to data/hk_incidents.json,
confirm it with a news article or an official statement (see UPDATE.md).
"""
import json
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 7
SINCE = datetime.now(timezone.utc) - timedelta(days=DAYS)
HKT = timezone(timedelta(hours=8))
UA = {'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json'}
HK_WORDS = ('hong kong', 'hongkong', '香港', '.hk/', '.hk ', '.com.hk', '.org.hk', '.edu.hk', '.gov.hk')


def get(url):
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=40) as r:
            return json.loads(r.read().decode('utf-8', 'ignore'))
    except Exception as e:  # noqa: BLE001
        print(f'# source failed: {url} ({e})')
        return []


def when(s):
    if not s:
        return None
    s = str(s).replace('Z', '+00:00').replace(' ', 'T', 1)
    try:
        d = datetime.fromisoformat(s)
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def looks_hk(*fields):
    text = ' '.join(str(f or '') for f in fields).lower() + ' '
    return any(w in text for w in HK_WORDS)


rows = {}


def add(src, name, group, date, domain='', note=''):
    d = when(date)
    if not d or d < SINCE or not name:
        return
    key = (str(name).strip().lower(), str(group).lower())
    if key not in rows:
        rows[key] = (d, src, str(name).strip(), group, domain or '', note)


for v in get('https://api.ransomware.live/v2/countryvictims/HK'):
    add('ransomware.live', v.get('post_title') or v.get('victim'), v.get('group_name') or v.get('group'),
        v.get('discovered') or v.get('attackdate'), v.get('website') or v.get('domain'), 'country=HK')

for v in get('https://api.ransomware.live/v2/recentvictims'):
    if v.get('country') == 'HK' or looks_hk(v.get('victim'), v.get('domain'), v.get('description')):
        add('ransomware.live', v.get('victim') or v.get('post_title'), v.get('group'),
            v.get('discovered') or v.get('attackdate'), v.get('domain'), 'recent')

for v in get('https://www.ransomlook.io/api/recent'):
    if looks_hk(v.get('post_title'), v.get('description'), v.get('link')):
        add('ransomlook.io', v.get('post_title'), v.get('group_name'), v.get('discovered'), '', 'keyword')

print(f'# HK leak-site claims in the last {DAYS} days (claims only - verify before listing)')
for d, src, name, group, domain, note in sorted(rows.values(), reverse=True):
    print(f'{d.astimezone(HKT):%Y-%m-%d %H:%M} | {name} | group={group} | {domain} | {src} ({note})')
print(f'# total {len(rows)}')
