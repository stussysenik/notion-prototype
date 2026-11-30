"""bench. notion-prototype — quick FastHTML mock of the Notion product.

One file. In-memory mock protocol. HTMX studio. Scandinavian tokens.
"""

from __future__ import annotations

from typing import Literal

from fasthtml.common import *
from pydantic import BaseModel

BlockType = Literal["heading", "text", "bulleted", "todo"]

_CSS = """
:root {
  --canvas: #ffffff;
  --surface: #ffffff;
  --ink: #000000;
  --ink-60: rgb(0 0 0 / 64%);
  --ink-44: rgb(0 0 0 / 44%);
  --border: rgb(0 0 0 / 10%);
  --border-strong: rgb(0 0 0 / 18%);
  --hover: rgb(0 0 0 / 5%);
  --pressed: rgb(0 0 0 / 9%);
  --scrim: rgb(0 0 0 / 44%);
  --radius: 6px;
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--canvas); color: var(--ink); font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; font-size: 16px; line-height: 1.55; -webkit-font-smoothing: antialiased; }
.shell { display: flex; min-height: 100vh; }
.sidebar { width: 264px; flex: 0 0 264px; border-right: 1px solid var(--border); padding: 20px 12px; display: flex; flex-direction: column; gap: 2px; }
.side__brand { font-size: 14px; font-weight: 600; padding: 6px 12px; }
.side__label { font-size: 11px; letter-spacing: 0.02em; color: var(--ink-60); padding: 10px 12px 4px; }
.side__item { display: block; padding: 6px 12px; border-radius: var(--radius); font-size: 14px; color: var(--ink-60); text-decoration: none; }
.side__item:hover { background: var(--hover); color: var(--ink); }
.side__item--active { background: var(--hover); color: var(--ink); font-weight: 500; }
.side__add { margin-top: auto; justify-self: start; }
.main { flex: 1; padding: 48px 64px 128px; max-width: 720px; }
.doc__title { font-size: 32px; font-weight: 600; line-height: 1.15; letter-spacing: -0.02em; border: none; background: transparent; color: var(--ink); padding: 0; margin: 0 0 8px; font-family: inherit; width: 100%; }
.blk { padding: 8px 0; }
.blk--heading { font-size: 24px; font-weight: 600; line-height: 1.2; letter-spacing: -0.01em; }
.blk--todo { display: flex; gap: 10px; align-items: flex-start; }
.blk__ctl { display: flex; align-items: center; gap: 8px; }
input.blk__input { flex: 1; border: none; background: transparent; font: inherit; color: inherit; padding: 4px 0; outline: none; width: 100%; }
input.blk__input--heading { font-size: 24px; font-weight: 600; line-height: 1.2; letter-spacing: -0.01em; }
input.blk__input--todo { font-size: 16px; }
.btn { background: var(--ink); color: var(--canvas); border: none; border-radius: var(--radius); padding: 6px 14px; font-size: 14px; font-weight: 500; font-family: inherit; cursor: pointer; }
.btn--ghost { background: transparent; color: var(--ink-60); border: 1px solid var(--border-strong); }
.composer { margin-top: 16px; display: flex; gap: 8px; align-items: center; }
.composer select { font: inherit; font-size: 14px; padding: 6px 8px; border: 1px solid var(--border-strong); border-radius: var(--radius); background: var(--canvas); color: var(--ink); }
.empty { padding: 64px 0; text-align: center; color: var(--ink-60); font-size: 14px; }
@media (max-width: 820px) {
  .sidebar { width: 200px; flex-basis: 200px; }
  .main { padding: 24px; }
}
@media (max-width: 820px) {
  .sidebar { width: 200px; flex-basis: 200px; }
  .main { padding: 24px; }
}
.blk__bullet-row { display: flex; gap: 8px; align-items: baseline; }
"""

app, rt = fast_app(
    pico=False,
    htmx=False,
    default_hdrs=False,
    hdrs=(
        Meta(name="charset", content="utf-8"),
        Meta(name="viewport", content="width=device-width, initial-scale=1"),
        Style(_CSS),
        Script(src="https://cdn.jsdelivr.net/npm/htmx.org@2.0.7/dist/htmx.js"),
    ),
    htmlkw={"lang": "en"},
    title="notion-prototype",
)


class BlockDTO(BaseModel):
    id: str
    type: str
    content: str = ""
    checked: bool = False


class PageDTO(BaseModel):
    id: str
    title: str
    blocks: list[BlockDTO] = []


def _bid() -> str:
    from uuid import uuid4
    return "b" + uuid4().hex[:8]


MOCK_DB: dict[str, PageDTO] = {
    "p1": PageDTO(
        id="p1",
        title="First principles",
        blocks=[
            BlockDTO(id="b1", type="heading", content="Keep it light"),
            BlockDTO(id="b2", type="bulleted", content="Make it dumb"),
            BlockDTO(id="b3", type="todo", content="Prototype the block editor", checked=True),
            BlockDTO(id="b4", type="todo", content="Ship the mock", checked=False),
        ],
    ),
}

_STATE: dict = {"page_id": "p1"}


def mock_pages() -> list[PageDTO]:
    return sorted(MOCK_DB.values(), key=lambda p: p.id)


def mock_page(pid: str) -> PageDTO:
    return MOCK_DB[pid]


def mock_create_page(title: str = "New page") -> PageDTO:
    page = PageDTO(id="p" + str(len(MOCK_DB)) + "-" + _bid()[1:], title=title or "New page")
    MOCK_DB[page.id] = page
    _STATE["page_id"] = page.id
    return page


def mock_rename_page(pid: str, title: str) -> PageDTO:
    page = MOCK_DB[pid]
    page.title = title or page.title
    return page


def mock_add_block(pid: str, btype: str, content: str = "") -> BlockDTO:
    block = BlockDTO(id=_bid(), type=btype, content=content)
    MOCK_DB[pid].blocks.append(block)
    return block


def mock_update_block(pid: str, bid: str, content: str, checked: bool) -> BlockDTO:
    blocks = MOCK_DB[pid].blocks
    block = blocks[[b.id for b in blocks].index(bid)]
    block.content = content
    block.checked = checked
    return block


def mock_delete_block(pid: str, bid: str) -> BlockDTO:
    blocks = MOCK_DB[pid].blocks
    block = blocks[[b.id for b in blocks].index(bid)]
    blocks.remove(block)
    return block


BLOCK_TYPES: list[tuple[str, str]] = [
    ("heading", "Heading"),
    ("text", "Text"),
    ("bulleted", "Bulleted list"),
    ("todo", "Todo"),
]


def _shell() -> tuple:
    page = mock_page(_STATE["page_id"])
    return (
        Title("notion-prototype"),
        Div(
            _sidebar(),
            Div(_editor(page), cls="main"),
            cls="shell",
            id="shell",
        ),
    )


def _sidebar() -> Div:
    pages = mock_pages()
    items = [
        A(
            p.title,
            href=f"/page/{p.id}",
            cls="side__item" + (" side__item--active" if p.id == _STATE["page_id"] else ""),
        )
        for p in pages
    ]
    return Div(
        Div("bench.", cls="side__brand"),
        Div("Pages", cls="side__label"),
        Div(*items, cls="side__list"),
        Button("New page", type="button", cls="btn btn--ghost side__add", hx_post="/page/new", hx_target="#shell", hx_swap="outerHTML"),
        cls="sidebar",
    )


def _editor(page: PageDTO) -> Div:
    rows = [_block_row(b, page.id) for b in page.blocks]
    blocks_div = Div(*rows, cls="blk-list") if rows else Div(P("No blocks yet", cls="empty__hint"), cls="empty")
    return Div(
        _title_field(page.id, page.title),
        blocks_div,
        _composer(page.id),
        cls="doc",
    )


def _title_field(pid: str, title: str) -> Form:
    return Form(
        Input(name="title", value=title, cls="doc__title"),
        hx_post=f"/page/{pid}/title",
        hx_trigger="submit",
        hx_target="#shell",
        hx_swap="outerHTML",
    )


def _block_row(b: BlockDTO, pid: str) -> Div:
    if b.type == "todo":
        return Div(
            Form(
                Input(name="checked", type="checkbox", value="true", cls="blk__check", checked=b.checked),
                Input(name="content", value=b.content, cls="blk__input blk__input--todo"),
                hx_post=f"/page/{pid}/block/{b.id}",
                hx_trigger="submit",
                hx_target="#shell",
                hx_swap="outerHTML",
            ),
            cls=f"blk blk--{b.type}",
        )
    field = Div(Input(name="content", value=b.content, cls=f"blk__input blk__input--{b.type}"), cls="blk__bullet-row") if b.type == "bulleted" else Input(name="content", value=b.content, cls=f"blk__input blk__input--{b.type}")
    return Div(
        Form(
            field,
            hx_post=f"/page/{pid}/block/{b.id}",
            hx_trigger="submit",
            hx_target="#shell",
            hx_swap="outerHTML",
        ),
        cls=f"blk blk--{b.type}",
    )


def _composer(pid: str) -> Div:
    return Div(
        Form(
            Select(
                name="btype",
                *[Option(label, value=value) for value, label in BLOCK_TYPES],
            ),
            Button("Add block", type="submit", cls="btn"),
            hx_post=f"/page/{pid}/add",
            hx_trigger="submit",
            hx_target="#shell",
            hx_swap="outerHTML",
        ),
        cls="composer",
    )


@rt("/")
def get():
    return _shell()


@rt("/page/{pid}")
def get(pid: str):
    _STATE["page_id"] = pid
    return _shell()


@rt("/page/new")
def post():
    mock_create_page("New page")
    return _shell()


@rt("/page/{pid}/title")
def post(pid: str, title: str = ""):
    mock_rename_page(pid, title)
    return _shell()


@rt("/page/{pid}/add")
def post(pid: str, btype: str = "text", content: str = ""):
    mock_add_block(pid, btype, content)
    return _shell()


@rt("/page/{pid}/block/{bid}")
def post(pid: str, bid: str, content: str = "", checked: bool = False):
    mock_update_block(pid, bid, content, checked)
    return _shell()


@rt("/page/{pid}/block/{bid}/delete")
def post(pid: str, bid: str):
    mock_delete_block(pid, bid)
    return _shell()


def serve(*, port: int = 8899) -> None:
    print(f"notion-prototype → http://localhost:{port}")
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")
