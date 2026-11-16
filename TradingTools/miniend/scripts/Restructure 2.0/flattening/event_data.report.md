# shape report — `event_data`

- shape id: `1-230pm_open/event_data/manifest.json`
- files: **1**
- distinct structural signatures: **1**

Verdict rule: 1 distinct value across every file = **envelope**, else **column**.
A key whose *shape* varies per date cannot be a column and must become a child table.

| key | present in N | distinct values | verdict |
|---|---|---|---|
| `modules.0` | 1 | 1 | envelope |
| `modules.1` | 1 | 1 | envelope |
| `modules.2` | 1 | 1 | envelope |
| `modules.3` | 1 | 1 | envelope |
| `schema` | 1 | 1 | envelope |
| `sessions.0` | 1 | 1 | envelope |
| `sessions.1` | 1 | 1 | envelope |
| `sessions.10` | 1 | 1 | envelope |
| `sessions.11` | 1 | 1 | envelope |
| `sessions.12` | 1 | 1 | envelope |
| `sessions.13` | 1 | 1 | envelope |
| `sessions.14` | 1 | 1 | envelope |
| `sessions.15` | 1 | 1 | envelope |
| `sessions.16` | 1 | 1 | envelope |
| `sessions.2` | 1 | 1 | envelope |
| `sessions.3` | 1 | 1 | envelope |
| `sessions.4` | 1 | 1 | envelope |
| `sessions.5` | 1 | 1 | envelope |
| `sessions.6` | 1 | 1 | envelope |
| `sessions.7` | 1 | 1 | envelope |
| `sessions.8` | 1 | 1 | envelope |
| `sessions.9` | 1 | 1 | envelope |
