# Update procedure (run by Claude Code every hour)

Goal: keep `data/hk_incidents.json` up to date with Hong Kong data breach / hacking
incidents, then push to GitHub so https://boscolam.github.io/hk-incidents/ updates.

1. Read `data/hk_incidents.json`; note every `organization` and `aliases`.
2. Get recent headlines: `python3 -I fetch_news.py 3` (Google News RSS, last 3 days).
   The WebSearch tool is blocked by the Vertex AI org policy - don't use it.
   For a promising headline, open the link with WebFetch (or curl) to read the details.
   Prefer PCPD (pcpd.org.hk) and established outlets (RTHK, HK01, 明報, am730,
   文匯報, SCMP, The Standard, i-Cable, TVB, 星島, 東網). Ignore non-HK incidents
   (e.g. FIFA, overseas exchanges) and general policy / commentary articles.
   For `sources`, use the outlet's own article URL, not the news.google.com link.
   Read the whole headline: some are soft-worded (「遭攻擊 稱暫未泄資料」, 「保安事故」, 「循規審查」,
   "compromised") or start with a tag ("Exclusive ｜ ..."). Titles can contain '|', so to compare runs
   strip only the trailing link (`sed -E 's/ \| https?:[^ ]*$//'`); don't use `cut -d'|'`.
   Extra Bing News RSS sweeps for soft wording: 遭攻擊, 網頁伺服器, 保安事故, 私隱公署 循規審查,
   私隱公署 回覆, "Hong Kong" compromised.
2b. Dark-web claims (clear-web trackers only): `python3 -I check_leaksites.py 7` lists Hong Kong victims
   recently claimed on ransomware leak sites (ransomware.live, ransomlook.io). Never open .onion sites and never
   download or store leaked data. A listing is only a criminal group's claim: search news (Bing News RSS) for the
   organisation; add or update an entry only when a news article or the organisation / PCPD confirms it, and say
   「暗網聲稱，未經證實」 in `affected_text` / `data_types` if the organisation has not confirmed it. If the API
   returns HTTP 429, skip it this run.
3. Add an incident only if it is a Hong Kong organisation (or affects Hong Kong people)
   and at least one credible news article or official statement supports it.
   - Skip duplicates: same organisation or alias already listed -> update that entry
     instead (new figures, extra source, confirmed status), don't add a second row.
   - Never invent figures. Unknown count -> `affected_count: null`, `count_type: "unknown"`,
     `affected_text: "待公布"` or what the source says. `confirmed: true` only when the
     organisation or PCPD has announced the figure.
   - `first_reported`: the EARLIEST publication time of a news article about the incident,
     Hong Kong time `YYYY-MM-DD HH:MM` (as printed by fetch_news.py), or `YYYY-MM-DD` when only
     the date is known. Only count headlines that name the organisation, from the day before
     `date` onwards. If a later run finds an earlier article, replace it with the earlier time.
     The page shows it under the date as 「首報」.
   - First outlet: add the article that gives `first_reported` to `sources` and set `"first": true`
     on it (only one source per incident). Check the article's own publish time
     (`article:published_time` meta / JSON-LD `datePublished`); Bing RSS times are unreliable.
     If a later run finds an earlier article, move the flag to that source. The page lists the
     flagged source first with a 「首報」 badge.
   - Fields: `date` (announcement date, YYYY-MM-DD), `precision` (day|month), `first_reported`,
     `organization`, `aliases`, `affected_text`, `affected_count`, `count_type`
     (people|records|unknown), `confirmed`, `data_types`, `sources` [{url, name, title, first?}].
   - Write text in Traditional Chinese, matching the existing entries. Keep newest first.
4. If anything changed:
   - set `updated_at` to the current Hong Kong time (`TZ=Asia/Hong_Kong date '+%Y-%m-%d %H:%M'`)
   - validate: `python3 -m json.tool data/hk_incidents.json > /dev/null`
   - check `git diff` for secrets (see CLAUDE.md) - stop and ask if anything looks like one
   - `git add data/hk_incidents.json && git commit -m "Update incidents <time>: <orgs>"`
   - `git push`
5. If nothing changed: don't commit. Report one line: "No new incidents (<time>)".
