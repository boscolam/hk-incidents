# 香港主要資料外洩及相關事件一覽

Static page (GitHub Pages) showing Hong Kong data breach / hacking incidents.
Based on the HK Incidents page of [SecurityNewWeb](https://github.com/boscolam/SecurityNewWeb).

- `index.html` - the page (no server needed). Detects phones (screen size, touch, mobile browser)
  and shows each incident as a card instead of the wide table.
- `data/hk_incidents.json` - the incident list. Edit and push; the page picks it up
  (open pages re-check every 5 minutes; GitHub Pages may cache for up to ~10 minutes).

Fields per incident: `date` (YYYY-MM-DD), `precision` (day|month), `first_reported` (earliest news
time, HKT `YYYY-MM-DD HH:MM` or `YYYY-MM-DD`; shown as 首報), `organization`, `aliases`,
`affected_text`, `affected_count` (number or null), `count_type` (people|records|unknown),
`confirmed` (false = excluded from totals), `data_types`, `sources` [{url, name, title, first}]
(`first: true` on the outlet that reported first; the page lists it first with a 首報 badge).
