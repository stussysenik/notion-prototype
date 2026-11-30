# Journal

## 2026-11-30 — notion-prototype

- Created quick FastHTML mock of the Notion product at `/data/notion-prototype/app.py`: one file, in-memory mock protocol, HTMX studio, Scandinavian tokens.
- Block editor mock ships four block types (heading, text, bulleted list, todo) plus title rename, add block, block content, todo toggle, block delete over the in-memory mock.
- Verified `GET /` 200, title/add/block/toggle/delete/new-page POSTs all 200 on the running uvicorn, Chrome headless loaded htmx and the shell, no desktop overflow, mobile overflow found at 390px and fixed with a 820px media query.
