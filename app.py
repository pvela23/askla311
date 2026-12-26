"""AskLA311 (the CityLens LA project): six saved answer cards plus live questions, as a compact chat.

    .venv/bin/streamlit run app.py

The saved cards need no model calls, database, .env or API key: they and their query results were saved
by scripts/export_cards.py into app/cached/cards.json. Live questions go through citylens/live.py (the
Analyst, Reviewer v3, the privacy guard and the AND/OR check). That module is imported only when someone
presses Ask and both .env and the database exist; otherwise Ask says live questions are turned off.
Typed questions are not saved to disk.

Each answer box is one HTML block with its own sizes, so Streamlit's default text sizes can't change it.
"""
from __future__ import annotations

import html
import json
import os
import re
import threading
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
CARDS_FILE = Path(os.environ.get("CITYLENS_CARDS_FILE") or ROOT / "app/cached/cards.json")

INK, LINE = "#1a1a19", "#cfd3d6"
MUTED = INK                # one text colour on both sides
SIDE, PICK, PICK_HOVER, RULE = "#f1f3f4", "#d5e8f3", "#e6f1f8", "#cfd3d6"
BAR, BAR_OLD, ASK = "#4a9ccc", "#bdd9e8", "#1a73a8"
APP_BOX, USER_BOX, SQL_BOX = "#eff6fa", "#eceff1", "#f1f3f4"
NORMAL, SMALL, NAME, LH = "15px", "13px", "26px", "1.45"
BADGES = {   # label, background, text colour, icon (an 18 x 18 stroke path)
    "ok": ("Verified", "#d9f0e2", "#0b5c32", "M3.5 9.5 7.5 13.5 14.5 5"),
    "warn": ("Answered with caveats", "#ffefad", INK, "M9 2.5 16 15H2L9 2.5M9 7.5V10.5M9 12.8V12.9"),
    "ask": ("Need one detail", "#ffffff", "#1a5fa0", "M6 6.5A3 3 0 1 1 9 9.8V11M9 14.4V14.5"),
    "no": ("Can't answer this one", "#dfe3e6", INK, "M9 2A7 7 0 1 1 9 16 7 7 0 1 1 9 2M4.2 4.2 13.8 13.8"),
}
APP_NAME = "AskLA311"
MYLA311_URL = "https://lacity.gov/MyLA311"
ASK_PLACEHOLDER = "How long do streetlight repairs take?"
TURNED_OFF = "Live questions are turned off here. Pick an example question to see a full answer."
ASK_NOTE = "Please don't include names or street addresses. Live answers are written by AI and can contain mistakes."
MAX_CHARS = 300
VISIBLE_ROWS = 5           # a longer table goes under "More notes"
ONE_AT_A_TIME = "Another question is being answered right now. Try again in a minute."
WAIT_NOTE = "This usually takes 15 to 75 seconds."
HOME_HEADING = "What would you like to know about LA?"
HOME_OR = "Or pick an example question on the left."
REPLY_PLACEHOLDER = "Type your reply"
ANOTHER_PLACEHOLDER = "Ask another question"
UNOFFICIAL = ("Unofficial project built on public City of Los Angeles open data. Not affiliated with the City of LA "
              "or MyLA311.")

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;600&family=IBM+Plex+Mono&display=swap');
/* One font, one text colour, one line height, two sizes (15px normal, 13px small) on both sides. */
.stApp, .stApp * {{ font-family: 'Hanken Grotesk', system-ui, sans-serif; }}
.stApp [data-testid="stIconMaterial"], .stApp span[class*="material"] {{ font-family: 'Material Symbols Rounded' !important; }}
.stApp pre, .stApp code, .stApp pre * {{ font-family: 'IBM Plex Mono', ui-monospace, monospace !important; }}
.stApp {{ background: #ffffff; color: {INK}; }}
.stApp p, .stApp li, .stApp label, .stApp input, .stApp button, .stApp button p, .stApp summary,
.stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stMarkdownContainer"] p,
.stApp [data-testid="stMarkdownContainer"] div, .stApp [data-testid="stMarkdownContainer"] td,
.stApp [data-testid="stMarkdownContainer"] th, .stApp [data-testid="stMarkdownContainer"] span {{
  font-size: {NORMAL}; line-height: {LH}; color: {INK}; }}
.stApp [data-testid="stMarkdownContainer"] p {{ margin: 0; }}
header[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ max-width: 768px; padding: 28px 24px 40px; }}
.stMainBlockContainer [data-testid="stVerticalBlock"] {{ gap: 10px; }}

section[data-testid="stSidebar"] {{ background: {SIDE}; }}
section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] * {{ color: {INK}; }}
/* Streamlit keeps a 60px header (logo spacer + collapse button) above the panel content: fold it away. */
section[data-testid="stSidebar"] > div {{ padding: 0 8px; }}
section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] {{ height: 0; min-height: 0; padding: 0; margin: 0; }}
section[data-testid="stSidebar"] [data-testid="stLogoSpacer"] {{ display: none; }}
section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] {{ position: absolute; top: 10px; right: 10px; z-index: 2; }}
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{ padding-top: 20px; }}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{ gap: 2px; }}
.stApp [data-testid="stMarkdownContainer"] .cl-title {{ font-size: {NAME}; font-weight: 600; line-height: 1.15; }}
.cl-tag {{ margin: 6px 0 2px; }}
.stApp [data-testid="stMarkdownContainer"] .cl-small, .stApp [data-testid="stMarkdownContainer"] .cl-small *,
.stApp .cl-small {{ font-size: {SMALL}; line-height: {LH}; }}
.cl-rule {{ height: 1px; background: {RULE}; margin: 14px -8px 14px; }}
section[data-testid="stSidebar"] a {{ color: {INK}; text-decoration: underline; }}
section[data-testid="stSidebar"] a:focus-visible {{ outline: 3px solid {ASK}; outline-offset: 2px; }}
.stApp [data-testid="stMarkdownContainer"] .cl-side-head {{ font-weight: 600; padding: 12px 0 4px; }}
.cl-side-foot {{ margin-top: 18px; }}
.cl-unofficial {{ margin-top: 10px; }}
section[data-testid="stSidebar"] .stButton button {{
  width: 100%; justify-content: flex-start; text-align: left; border: 0; border-radius: 6px;
  padding: 6px 12px; min-height: 0; box-shadow: none; }}
section[data-testid="stSidebar"] .stButton button > div {{ width: 100%; justify-content: flex-start; }}
section[data-testid="stSidebar"] .stButton button p {{ text-align: left; width: 100%; color: {INK}; }}
section[data-testid="stSidebar"] .stButton button[kind="secondary"] {{ background: transparent; }}
section[data-testid="stSidebar"] .stButton button[kind="secondary"]:hover {{ background: {PICK_HOVER}; }}
section[data-testid="stSidebar"] .stButton button[kind="primary"] {{ background: {PICK}; }}
section[data-testid="stSidebar"] .stButton button:focus-visible {{ outline: 3px solid {ASK}; outline-offset: 2px; }}
section[data-testid="stSidebar"] .st-key-new_question button {{ width: auto; background: #ffffff; border: 1px solid {RULE};
  justify-content: center; padding: 6px 14px; }}
section[data-testid="stSidebar"] .st-key-new_question button:hover {{ background: {PICK_HOVER}; }}
section[data-testid="stSidebar"] .st-key-new_question button p {{ font-weight: 600; }}

div[data-testid="stForm"] {{ border: 0; padding: 0; }}
.stTextInput input {{ min-height: 40px; border-radius: 6px; }}
div[data-testid="stTextInputRootElement"] {{ border: 1px solid #77776f; border-radius: 6px; background: #ffffff; }}
div[data-testid="stFormSubmitButton"] button {{ min-height: 42px; padding: 0 18px; border: 0; border-radius: 6px;
  background: {ASK}; }}
.stApp div[data-testid="stFormSubmitButton"] button p {{ color: #ffffff; font-weight: 600; }}
div[data-testid="stFormSubmitButton"] button:disabled {{ background: {ASK}; opacity: .45; cursor: not-allowed; }}
.stApp [data-testid="stMarkdownContainer"] .cl-fine {{ margin-top: -4px; color: {MUTED}; }}
.stApp [data-testid="stMarkdownContainer"] .cl-home {{ font-weight: 600; }}

/* The conversation: the resident on the right in grey, the app on the left in light blue. */
.cl-u {{ display: flex; justify-content: flex-end; }}
.cl-u > div {{ max-width: 80%; background: {USER_BOX}; border-radius: 12px; padding: 8px 14px; }}
.stApp [data-testid="stMarkdownContainer"] .cl-u .cl-lab {{ color: {MUTED}; }}
.cl-a {{ max-width: 620px; background: {APP_BOX}; border-radius: 12px; padding: 12px 16px; }}
.cl-a > * + *, .cl-a > .cl-fig {{ margin-top: 8px; }}
.cl-a, .cl-u {{ margin-bottom: 6px; }}
.cl-badge {{ display: inline-flex; align-items: center; gap: 6px; padding: 2px 9px 2px 7px; border-radius: 6px;
  font-weight: 600; }}
.stApp [data-testid="stMarkdownContainer"] .cl-ans {{ font-weight: 500; }}
.stApp [data-testid="stMarkdownContainer"] .cl-progress div {{ color: {MUTED}; }}

.cl-fig {{ display: flex; flex-direction: column; gap: 5px; margin: 0; }}
.cl-cap {{ font-weight: 600; margin-bottom: 1px; }}
.cl-row {{ display: flex; align-items: center; gap: 2px 12px; }}
.stApp [data-testid="stMarkdownContainer"] .cl-name {{ flex: 0 0 168px; }}
.stApp [data-testid="stMarkdownContainer"] .cl-gnote {{ color: {MUTED}; }}
.cl-bars {{ flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; gap: 3px; }}
.cl-bar-line {{ display: flex; align-items: center; gap: 8px; }}
.stApp [data-testid="stMarkdownContainer"] .cl-key {{ flex: 0 0 36px; color: {MUTED}; }}
.cl-track {{ flex: 1 1 0; min-width: 0; padding-right: 76px; }}
.cl-bar {{ position: relative; height: 11px; min-width: 2px; border-radius: 0 3px 3px 0; }}
.cl-val {{ position: absolute; left: 100%; top: 50%; transform: translateY(-50%); padding-left: 6px; white-space: nowrap;
  font-variant-numeric: tabular-nums; }}
.cl-table {{ border-collapse: collapse; }}
.stApp [data-testid="stMarkdownContainer"] .cl-table th, .stApp [data-testid="stMarkdownContainer"] .cl-table td {{
  text-align: left; padding: 6px; border: 0; border-bottom: 1px solid {LINE}; }}
.cl-table th {{ font-weight: 600; }}
.stApp [data-testid="stMarkdownContainer"] .cl-table td.cl-num {{ text-align: right; font-variant-numeric: tabular-nums; }}
.cl-notes {{ margin: 0; padding-left: 18px; }}
.stApp [data-testid="stMarkdownContainer"] .cl-notes li {{ margin: 0 0 4px; padding: 0; }}

.cl-folds {{ display: flex; flex-wrap: wrap; gap: 4px 18px; }}
.cl-folds > details {{ flex: 0 0 auto; }}
.cl-folds > details[open] {{ flex-basis: 100%; }}
.cl-a summary {{ cursor: pointer; font-weight: 600; list-style: none; }}
.cl-a summary::-webkit-details-marker {{ display: none; }}
.cl-a summary::before {{ content: "▸"; display: inline-block; width: 12px; color: {MUTED}; }}
.cl-a details[open] > summary::before {{ content: "▾"; }}
.cl-fold {{ margin: 6px 0 2px 12px; }}
.cl-fold > * + * {{ margin-top: 6px; }}
.stApp .cl-a pre.cl-sql {{ margin: 4px 0 0; background: {SQL_BOX}; border-radius: 6px; padding: 8px 10px;
  white-space: pre-wrap; word-break: break-word; }}
.stApp .cl-a pre.cl-sql code {{ background: transparent; color: {INK}; white-space: pre-wrap; padding: 0; }}
/* Streamlit turns each <pre> into its own code block: style that one too */
.stApp .cl-a [data-testid="stCode"] pre {{ margin: 4px 0 0; background: {SQL_BOX}; border-radius: 6px; padding: 8px 10px;
  white-space: pre-wrap !important; word-break: break-word; overflow-x: hidden; }}
.stApp .cl-a [data-testid="stCode"] pre, .stApp .cl-a [data-testid="stCode"] pre * {{ font-size: {SMALL} !important;
  line-height: {LH} !important; color: {INK}; background: transparent; white-space: pre-wrap !important; }}
.stApp .cl-a [data-testid="stCode"] pre {{ background: {SQL_BOX} !important; }}
.stApp .cl-a [data-testid="stCode"] button {{ display: none; }}
</style>
"""


def esc(s) -> str:
    return html.escape(str(s))


@st.cache_data
def load_cards(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def value_text(v: float, unit: str) -> str:
    return f"{v:.1f} days" if unit == "days" else f"{v:,.0f}"


def md_inline(text: str) -> str:
    """Model text, escaped, with **bold** and *italics* kept and line breaks shown."""
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc((text or "").replace("`", "")))
    out = re.sub(r"(?<![*\w])\*(?=\S)(.+?)(?<=\S)\*(?![*\w])", r"<em>\1</em>", out)
    return out.replace("\n", "<br>")


def small(inner: str) -> str:
    return f'<div class="cl-small">{inner}</div>'


def chart_html(chart: dict) -> str:
    unit = chart.get("unit", "count")
    top = max(b["value"] for g in chart["groups"] for b in g["bars"])
    rows = []
    for g in chart["groups"]:
        lines = []
        for b in g["bars"]:
            older = b.get("key") == "2025" or b.get("year") == 2025 or b.get("older")   # 2025: the lighter blue
            key = f'<span class="cl-key">{esc(b["key"])}</span>' if b.get("key") else ""
            lines.append(f'<div class="cl-bar-line">{key}<div class="cl-track"><div class="cl-bar" style="width:'
                         f'{100 * b["value"] / top:.2f}%;background:{BAR_OLD if older else BAR}"><span class="cl-val">'
                         f'{esc(b.get("text") or value_text(b["value"], unit))}</span></div></div></div>')
        note = f'<div class="cl-gnote cl-small">{esc(g["note"])}</div>' if g.get("note") else ""
        rows.append(f'<div class="cl-row"><div class="cl-name">{esc(g["name"])}{note}</div>'
                    f'<div class="cl-bars">{"".join(lines)}</div></div>')
    return (f'<figure class="cl-fig"><figcaption class="cl-cap">{md_inline(chart["title"])}</figcaption>'
            f'{"".join(rows)}</figure>')


def badge_html(kind: str) -> str:
    label, bg, fg, icon = BADGES[kind]
    return (f'<div><span class="cl-badge cl-small" style="background:{bg}"><svg width="14" height="14" '
            f'viewBox="0 0 18 18" fill="none" stroke="{fg}" stroke-width="2.2" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true"><path d="{icon}"></path></svg>'
            f'<span class="cl-small" style="color:{fg};font-weight:600">{esc(label)}</span></span></div>')


def table_html(rows: list[list[str]], caption: str = "") -> str:
    def cls(cell):
        return ' class="cl-num"' if re.fullmatch(r"[\s*]*[-\d,.]+\s*(%|days?)?[\s*]*", cell or "") else ""
    head = "".join(f"<th>{md_inline(c)}</th>" for c in rows[0])
    body = "".join("<tr>" + "".join(f"<td{cls(c)}>{md_inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
    cap = f'<div class="cl-cap">{md_inline(caption)}</div>' if caption else ""
    return f'<div>{cap}<table class="cl-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def sql_html(text: str) -> str:
    # &#10; keeps each line break without a raw newline, which would end Streamlit's HTML block
    return f'<pre class="cl-sql cl-small"><code class="cl-small">{esc(text.strip()).replace(chr(10), "&#10;")}</code></pre>'


def fold(title: str, inner: str) -> str:
    return f'<details><summary class="cl-small">{esc(title)}</summary><div class="cl-fold">{inner}</div></details>'


def notes_list(items: list[str]) -> str:
    return '<ul class="cl-notes cl-small">' + "".join(f"<li>{md_inline(x)}</li>" for x in items) + "</ul>"


def answer_box(badge: str, answer_html: str, visible: str = "", first_note: str = "", more: list[str] = (),
               work: str | None = None) -> str:
    """One app message: badge and answer, the chart or a short table, the first note, then "More notes" and
    "Show your work" folded on one line."""
    parts = [badge_html(badge), f'<div class="cl-ans">{answer_html}</div>', visible, first_note]
    folds = ([fold("More notes", "".join(more))] if more else []) + ([fold("Show your work", work)] if work else [])
    if folds:
        parts.append(f'<div class="cl-folds">{"".join(folds)}</div>')
    return f'<div class="cl-a">{"".join(p for p in parts if p)}</div>'


def work_html(lines: list[str], sent: str | None, sqls: list[str]) -> str:
    out = "".join(small(x) for x in lines)
    if sent:
        out += fold("What was sent to the AI", sql_html(sent))
    out += fold("Database queries", "".join(sql_html(q) for q in sqls) if sqls else small("No database query was run."))
    return out


def html_block(s: str) -> None:
    st.markdown(s.replace("\n", " "), unsafe_allow_html=True)


def user_msg(text: str, label: str | None = None) -> None:
    lab = f'<div class="cl-lab cl-small">{esc(label)}</div>' if label else ""
    html_block(f'<div class="cl-u"><div>{lab}<div>{esc(text)}</div></div></div>')


def live_ready() -> bool:
    """Live questions need .env and the database. Checked without reading either."""
    return (ROOT / ".env").is_file() and (ROOT / "data/citylens.duckdb").is_file()


@st.cache_resource
def live_lock() -> threading.Lock:
    """One live question at a time, across every open copy of the page."""
    return threading.Lock()


def money(cost) -> str:
    if cost is None:
        return "not reported"
    return f"${cost:.4f}" if cost < 0.01 else f"${cost:.3f}"


def seconds_text(s) -> str:
    s = round(s or 0)
    return f"{s} seconds" if s < 60 else f"{s // 60} min {s % 60} s"


def run_live(pending: dict, progress) -> dict:
    """Answer one question. Imports the model code only here."""
    lock = live_lock()
    if not lock.acquire(blocking=False):
        return {"kind": "busy", "message": ONE_AT_A_TIME}
    try:
        try:
            from citylens import live          # model and database code: only when someone presses Ask
        except Exception:                      # noqa: BLE001 — e.g. no LLM_PROVIDER in .env
            return {"kind": "off", "message": TURNED_OFF}
        question = pending["question"]         # the first message of a conversation: sent exactly as typed
        if pending.get("exchanges"):           # any later message: the earlier conversation goes with it
            question = live.follow_up_message(pending["exchanges"], question)
        return live.ask(question, progress)
    finally:
        lock.release()


def live_box(r: dict) -> str:
    """A live answer as one compact app message."""
    if r["kind"] != "answer":
        extra = ""
        if r["kind"] in ("too_long", "error", "busy") and "cost" in r:
            extra = small(f'Time: {esc(seconds_text(r.get("seconds")))}. Cost so far: {esc(money(r["cost"]))}.')
        return f'<div class="cl-a"><div>{esc(r["message"])}</div>{extra}</div>'
    shown = r.get("shown") or {}
    visible, more = "", []
    if shown.get("chart"):
        c = shown["chart"]
        visible = chart_html({"title": c["title"], "groups": [{"name": b["name"], "bars": [b]} for b in c["bars"]]})
        more += [small(md_inline(x)) for x in c.get("notes", [])]
    if shown.get("table"):
        t = table_html(shown["table"], shown.get("caption", ""))
        if shown.get("chart") or len(shown["table"]) - 1 > VISIBLE_ROWS:
            more.append(t)                      # the chart's full table, or a long table
        else:
            visible = t
    elif shown.get("lines"):
        lst = '<ul class="cl-notes">' + "".join(f"<li>{md_inline(x)}</li>" for x in shown["lines"]) + "</ul>"
        if len(shown["lines"]) > VISIBLE_ROWS:
            more.append(lst)
        else:
            visible = lst
    caveats = r.get("caveats") or []
    if caveats[1:]:
        more.insert(0, notes_list(caveats[1:]))
    if r.get("open_issue"):
        visible += small(f'<strong>Still open:</strong> {md_inline(r["open_issue"])}')
    lines = []
    if r.get("dates"):
        lines.append(f"<strong>Dates used:</strong> {md_inline(r['dates'])}")
    if r.get("review"):
        lines.append(md_inline(r["review"]))
    lines.append(f"<strong>Time:</strong> {esc(seconds_text(r.get('seconds')))} · <strong>Cost:</strong> "
                 f"{esc(money(r.get('cost')))}")
    work = work_html(lines, r.get("question"), r.get("sql") or [])
    return answer_box(r["badge"], md_inline(r["answer"]), visible, small(md_inline(caveats[0])) if caveats else "",
                      more, work)


def card_boxes(c: dict) -> None:
    """A saved card in the same compact chat look. Its text and numbers are unchanged."""
    user_msg(c["question"])
    notes = c.get("notes") or []
    first = ""
    if notes:
        title = f'<strong>{esc(c["notes_title"])}:</strong> ' if c.get("notes_title") else ""
        first = small(title + esc(notes[0]))
    more = [notes_list(notes[1:])] if notes[1:] else []
    work = None
    if c.get("sql"):
        work = work_html([f"<strong>Dates used:</strong> {esc(c['dates'])}",
                          f"<strong>Requests used:</strong> {esc(c['rows'])}", esc(c["review"])], None, c["sql"])
    visible = chart_html(c["chart"]) if c.get("chart") else ""
    if c.get("follow"):
        html_block(answer_box(c["badge"], esc(c["answer"])))
        user_msg(c["reply"], "Example reply")
        f = c["follow"]
        html_block(answer_box(f["badge"], esc(f["answer"]), visible, first, more, work))
    else:
        html_block(answer_box(c["badge"], esc(c["answer"]), visible, first, more, work))


def exchanges(chat: list[dict], cards: list[dict]) -> list[tuple[str, str]]:
    """The conversation so far as (the resident's message, the answer sentence) pairs, oldest first: a saved
    card's question and answer (and its example reply), then each typed message that got an answer. Notes,
    tables and queries are left out."""
    out, mine = [], None
    for m in chat:
        if m["role"] == "card":
            c = cards[m["card"]]
            out.append((c["question"], c["answer"]))
            if c.get("follow"):
                out.append((c["reply"], c["follow"]["answer"]))
        elif m["role"] == "user":
            mine = m["text"]
        elif mine is not None and m["result"].get("kind") == "answer":
            out.append((mine, m["result"].get("answer") or ""))
            mine = None
    return out


def waiting_for_reply(ss) -> dict | None:
    """The app's last message, when it asked for one detail (the box then says "Type your reply")."""
    if ss.view == "chat" and ss.chat and ss.chat[-1]["role"] == "app":
        r = ss.chat[-1]["result"]
        if r.get("kind") == "answer" and r.get("badge") == "ask":
            return r
    return None


def ask_box(ss, placeholder: str, cards: list[dict]) -> None:
    """The one question box. Typing changes nothing on screen; pressing Ask starts the answer."""
    with st.form("ask", clear_on_submit=True, border=False):
        left, right = st.columns([6, 1], vertical_alignment="bottom")
        left.text_input("Your question", placeholder=placeholder, key="ask_text", max_chars=MAX_CHARS,
                        disabled=ss.running, label_visibility="collapsed")
        pressed = right.form_submit_button("Ask", use_container_width=True, disabled=ss.running)
    html_block(f'<div class="cl-fine cl-small">{esc(WAIT_NOTE if ss.running else ASK_NOTE)}</div>')
    if ss.notice:
        html_block(f'<div class="cl-status" role="status">{esc(ss.notice)}</div>')
    if not pressed:
        return
    q = (ss.get("ask_text") or "").strip()[:MAX_CHARS]
    if not q:
        ss.notice = "Type a question first."
    elif not live_ready():
        ss.notice = TURNED_OFF
    else:
        ss.notice = None
        if ss.view == "card":                   # a follow-up to a saved example: the card stays, as context
            ss.chat = [{"role": "card", "card": ss.card}]
        elif ss.view != "chat":
            ss.chat = []
        ss.pending = {"question": q, "exchanges": exchanges(ss.chat, cards)}
        ss.view = "chat"
        ss.chat.append({"role": "user", "text": q})
        ss.running = True
    st.rerun()


def main() -> None:
    st.set_page_config(page_title="AskLA311", layout="wide", initial_sidebar_state="expanded")
    st.markdown(CSS, unsafe_allow_html=True)
    if not CARDS_FILE.exists():
        st.error("The saved answers haven't been built yet. Run `.venv/bin/python scripts/export_cards.py`.")
        st.stop()
    data = load_cards(str(CARDS_FILE))
    cards = data["cards"]
    ss = st.session_state
    for k, v in (("view", "home"), ("card", None), ("chat", []), ("notice", None), ("pending", None),
                 ("running", False)):
        ss.setdefault(k, v)

    with st.sidebar:
        html_block(f'<div class="cl-title">{APP_NAME}</div>'
                   '<div class="cl-tag">Ask about Los Angeles 311 requests in plain English.</div>'
                   f'<div class="cl-small">Unofficial. To report a problem, use <a href="{MYLA311_URL}" '
                   'target="_blank" rel="noopener">MyLA311</a>.</div>'
                   '<div class="cl-rule" role="separator"></div>')
        if st.button("New question", key="new_question", disabled=ss.running):
            ss.view, ss.card, ss.chat, ss.notice = "home", None, [], None
            st.rerun()
        html_block('<div class="cl-side-head">Example questions</div>')
        for i, c in enumerate(cards):
            selected = ss.view == "card" and i == ss.card
            if st.button(c["question"], key=f"q_{c['id']}", type="primary" if selected else "secondary",
                         use_container_width=True, disabled=ss.running):
                ss.view, ss.card, ss.chat, ss.notice = "card", i, [], None
                st.rerun()
        html_block(f'<div class="cl-side-foot cl-small">Six saved answers from the {esc(data["run_day"])} test run. '
                   f'Answers shortened by hand; numbers unchanged. Data runs through {esc(data["data_through"])}.</div>'
                   f'<div class="cl-unofficial cl-small">{esc(UNOFFICIAL)}</div>')

    # One slot for the whole main area: each run replaces it at once, so nothing old is left greyed out.
    with st.empty().container():
        if ss.view == "home":
            html_block(f'<div class="cl-home" role="heading" aria-level="1">{esc(HOME_HEADING)}</div>')
            ask_box(ss, ASK_PLACEHOLDER, cards)
            html_block(f'<div class="cl-or">{esc(HOME_OR)}</div>')
            return
        if ss.view == "card":
            card_boxes(cards[ss.card])
        else:
            for m in ss.chat:
                if m["role"] == "card":
                    card_boxes(cards[m["card"]])
                elif m["role"] == "user":
                    user_msg(m["text"])
                else:
                    html_block(live_box(m["result"]))
        progress_box = None
        if ss.running and ss.pending:
            progress_box = st.empty()
            progress_box.markdown('<div class="cl-a cl-progress" role="status"><div>Starting…</div></div>',
                                  unsafe_allow_html=True)
        ask_box(ss, REPLY_PLACEHOLDER if waiting_for_reply(ss) and not ss.running else ANOTHER_PLACEHOLDER, cards)
        if progress_box is not None:
            lines: list[str] = []

            def progress(line: str) -> None:
                lines.append(line)
                progress_box.markdown('<div class="cl-a cl-progress" role="status">'
                                      + "".join(f"<div>{esc(x)}</div>" for x in lines) + "</div>",
                                      unsafe_allow_html=True)

            try:
                result = run_live(ss.pending, progress)
            finally:
                ss.running, ss.pending = False, None
            ss.chat.append({"role": "app", "result": result})
            st.rerun()


main()
