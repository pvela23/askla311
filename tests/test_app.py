"""Step 1 app: the six saved cards, their numbers, and an app that makes no model call. No model calls here."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from citylens.executor import DEFAULT_DB, Executor

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import export_cards  # noqa: E402

needs_db = pytest.mark.skipif(not DEFAULT_DB.exists() or not export_cards.REPORT.exists(),
                              reason="needs data/citylens.duckdb and the v3 run report")


@pytest.fixture(scope="module")
def built():
    with Executor() as ex:
        return export_cards.build(ex)


@needs_db
def test_six_cards_with_the_right_badges(built):
    cards, _ = built
    assert [c["benchmark_q"] for c in cards] == [1, 7, 8, 9, 12, 15]
    assert [c["badge"] for c in cards] == ["ok", "ok", "ok", "warn", "ask", "no"]
    assert [len(c["chart"]["groups"]) if c.get("chart") else 0 for c in cards] == [10, 5, 2, 3, 5, 0]
    assert cards[4]["follow"]["badge"] == "ok" and cards[4]["reply"] == "Dumped trash, in Van Nuys"
    assert [len(c["sql"]) for c in cards] == [1, 1, 1, 1, 2, 0]                    # the trash card shows both Q10 queries
    assert all(len(g["bars"]) == 2 for g in cards[3]["chart"]["groups"])          # graffiti: 2025 and 2026 bars


@needs_db
def test_every_number_matches_the_query_results(built):
    _, problems = built
    assert problems == [], "\n".join(problems)


@needs_db
def test_cards_hold_nothing_private(built):
    assert export_cards.privacy_problems(built[0]) == []


@needs_db
def test_saved_cards_json_matches_a_fresh_build(built):
    if not export_cards.OUT.exists():
        pytest.skip("app/cached/cards.json isn't built (the export stops when a number doesn't match)")
    saved = json.loads(export_cards.OUT.read_text(encoding="utf-8"))["cards"]
    fresh = json.loads(json.dumps(built[0]))
    # rows tied on the sort key (Q7's equal waits) can come back in any order: compare rows as a set
    rows = lambda cards: [{k: sorted(map(json.dumps, q["rows"])) for k, q in c["queries"].items()} for c in cards]  # noqa: E731
    assert rows(saved) == rows(fresh)
    assert [c.get("chart") for c in saved] == [c.get("chart") for c in fresh]
    assert [(c["answer"], c["notes"], c.get("rows")) for c in saved] == [(c["answer"], c["notes"], c.get("rows")) for c in fresh]


APP_RUN = r"""
import socket, sys
def no_network(*a, **k): raise RuntimeError("network call")
socket.socket.connect = no_network
socket.create_connection = no_network
from streamlit.testing.v1 import AppTest
at = AppTest.from_file(sys.argv[1], default_timeout=30).run()
assert not at.exception, at.exception
assert any("What would you like to know about LA?" in m.value for m in at.markdown)   # the opening screen
assert at.sidebar.button[0].label == "New question"
assert at.sidebar.button[1].label == "What do people in LA complain about most this year?"
at.sidebar.button[5].click().run()                      # the clarifying-question card
assert not at.exception, at.exception
assert len(at.text_input) == 1                          # only the Ask box: no choice buttons or area box
assert any("Example reply" in m.value for m in at.markdown)
shown = " ".join(m.value for m in at.markdown) + " ".join(b.label for b in at.sidebar.button)
assert "AskLA311" in shown and "CityLens" not in shown      # the app's name on screen
assert 'href="https://lacity.gov/MyLA311"' in shown
assert "include names or street addresses. Live answers are written by AI" in shown
at.text_input[0].input("how many potholes were reported in 2026")   # no .env here: live questions are off
at.button(key="FormSubmitter:ask-Ask").click().run()
assert not at.exception, at.exception
assert any("Live questions are turned off here." in m.value for m in at.markdown)
assert at.text_input[0].max_chars == 300
blocked = sorted(m for m in sys.modules if m.split(".")[0] in
                 {"citylens", "duckdb", "dotenv", "anthropic", "openrouter", "langchain_openrouter", "langgraph",
                  "langchain_nvidia_ai_endpoints", "langchain_google_genai"})
print("BLOCKED_MODULES", blocked)
"""


@needs_db
def test_app_opens_with_no_env_key_or_database_and_makes_no_model_call(built, tmp_path):
    cards_file = tmp_path / "cards.json"
    cards_file.write_text(json.dumps({"run_day": export_cards.RUN_DAY, "data_through": "December 21, 2026",
                                      "cards": built[0]}), encoding="utf-8")
    script = tmp_path / "run_app.py"
    script.write_text(APP_RUN, encoding="utf-8")
    app_copy = tmp_path / "app.py"               # a folder with no .env, key or database next to the app
    app_copy.write_text((ROOT / "app.py").read_text(encoding="utf-8"), encoding="utf-8")
    env = {"PATH": os.environ.get("PATH", ""), "HOME": str(tmp_path), "CITYLENS_CARDS_FILE": str(cards_file)}
    r = subprocess.run([sys.executable, str(script), str(app_copy)], cwd=tmp_path, env=env,
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr[-3000:]
    assert "BLOCKED_MODULES []" in r.stdout


def test_app_source_imports_model_code_only_when_asked():
    src = (ROOT / "app.py").read_text(encoding="utf-8")
    for word in ("import citylens", "import duckdb", "dotenv", "OPENROUTER", "API_KEY", "make_llm"):
        assert word not in src, word
    imports = [ln for ln in src.splitlines() if "from citylens" in ln]
    assert len(imports) == 1 and imports[0].startswith("            from citylens import live")   # inside run_live()


# --- the chat, with a fake model (no model calls, no database) ----------------------------------------------

import types  # noqa: E402

from streamlit.testing.v1 import AppTest  # noqa: E402

from citylens import live as real_live  # noqa: E402


def _result(q, badge, answer, sql=()):
    return {"kind": "answer", "question": q, "badge": badge, "answer": answer, "caveats": ["A note."], "dates": "d",
            "review": "ok", "open_issue": None, "sql": list(sql), "outcome": "approved_first", "shown": {},
            "cost": 0.01, "seconds": 3}


@pytest.fixture
def chat_app(tmp_path, monkeypatch):
    """The real app.py in a folder that has .env and database placeholders (never read), with citylens.live
    replaced by a fake that records what would be sent to the Analyst."""
    (tmp_path / "app.py").write_text((ROOT / "app.py").read_text(encoding="utf-8"), encoding="utf-8")
    (tmp_path / ".env").write_text("", encoding="utf-8")
    (tmp_path / "data").mkdir()
    (tmp_path / "data/citylens.duckdb").write_text("", encoding="utf-8")
    sent, replies = [], []
    fake = types.ModuleType("citylens.live")
    fake.follow_up_message = real_live.follow_up_message

    def ask(q, progress=None, **kw):
        sent.append(q)
        progress and progress("Writing the query…")
        return replies.pop(0)(q)
    fake.ask = ask
    pkg = types.ModuleType("citylens")
    pkg.live, pkg.__path__ = fake, []
    monkeypatch.setitem(sys.modules, "citylens", pkg)
    monkeypatch.setitem(sys.modules, "citylens.live", fake)
    monkeypatch.setenv("CITYLENS_CARDS_FILE", str(ROOT / "app/cached/cards.json"))
    at = AppTest.from_file(str(tmp_path / "app.py"), default_timeout=30).run()
    return at, sent, replies


def _ask(at, text):
    at.text_input(key="ask_text").input(text)
    at.button(key="FormSubmitter:ask-Ask").click().run()
    assert not at.exception, at.exception


def _shown(at):
    return " ".join(m.value for m in at.markdown)


def test_opening_screen(chat_app):
    at, sent, _ = chat_app
    shown = _shown(at)
    assert "What would you like to know about LA?" in shown and "Or pick an example question on the left." in shown
    assert len(at.text_input) == 1 and at.button(key="FormSubmitter:ask-Ask")
    assert not any(b.type == "primary" for b in at.sidebar.button)              # no saved answer selected
    assert "Verified" not in shown and sent == []


def _cards():
    return json.loads((ROOT / "app/cached/cards.json").read_text(encoding="utf-8"))["cards"]


def test_first_message_is_sent_exactly_as_today(chat_app):
    at, sent, replies = chat_app
    replies.append(lambda q: _result(q, "ok", "Potholes: 42.", ["SELECT 42"]))
    _ask(at, "  how many potholes in 2026  ")
    assert sent == ["how many potholes in 2026"]                                # stripped, nothing added
    assert "Earlier conversation" not in sent[0]


def test_follow_up_after_a_decline(chat_app):
    at, sent, replies = chat_app
    replies += [lambda q: _result(q, "no", "I can't look up addresses. I can count requests by ZIP code instead."),
                lambda q: _result(q, "ask", "Which ZIP code should I use?")]
    _ask(at, "what is my address")
    _ask(at, "Yes please")
    assert sent[1] == real_live.follow_up_message(
        [("what is my address", "I can't look up addresses. I can count requests by ZIP code instead.")], "Yes please")
    assert sent[1].endswith("My new message: Yes please")
    assert at.text_input(key="ask_text").placeholder == "Type your reply"
    shown = _shown(at)
    assert "Need one detail" in shown and "Earlier conversation (context only):" in shown   # what was sent, shown


def test_follow_up_after_a_normal_answer_and_after_need_one_detail(chat_app):
    at, sent, replies = chat_app
    replies += [lambda q: _result(q, "ok", "Dead animals in 2026: 33,583.", ["SELECT 1"]),
                lambda q: _result(q, "ask", "Van Nuys by neighborhood council, or by ZIP code?"),
                lambda q: _result(q, "ok", "Van Nuys NC: 1,186.", ["SELECT 2"]),
                lambda q: _result(q, "ok", "Potholes: 42.", ["SELECT 3"])]
    _ask(at, "how many dead animals were reported this year")
    _ask(at, "what about in van nuys")                                          # after a normal answer
    assert sent[1] == real_live.follow_up_message(
        [("how many dead animals were reported this year", "Dead animals in 2026: 33,583.")], "what about in van nuys")
    _ask(at, "neighborhood council")                                            # after "Need one detail"
    assert sent[2] == real_live.follow_up_message(
        [("how many dead animals were reported this year", "Dead animals in 2026: 33,583."),
         ("what about in van nuys", "Van Nuys by neighborhood council, or by ZIP code?")], "neighborhood council")
    _ask(at, "how many potholes were reported this year")                       # three earlier exchanges, at most
    assert sent[3].count("Me: ") == 3 and sent[3].endswith("My new message: how many potholes were reported this year")
    shown = _shown(at)
    for text in ("how many dead animals were reported this year", "Van Nuys NC: 1,186.", "Potholes: 42."):
        assert text in shown, text                                              # the whole conversation stays


def test_follow_up_after_a_saved_example(chat_app):
    at, sent, replies = chat_app
    cards = _cards()
    at.sidebar.button[1].click().run()                                          # complaints card
    replies.append(lambda q: _result(q, "ok", "In Van Nuys: 28,967.", ["SELECT 4"]))
    _ask(at, "what about in van nuys")
    assert sent == [real_live.follow_up_message([(cards[0]["question"], cards[0]["answer"])], "what about in van nuys")]
    shown = _shown(at)
    assert "465,779" in shown and "In Van Nuys: 28,967." in shown               # the card stays, as context
    at.sidebar.button[5].click().run()                                          # trash card, with its example reply
    replies.append(lambda q: _result(q, "ok", "Dumping in Van Nuys: 9.", ["SELECT 5"]))
    _ask(at, "and in 2025?")
    c = cards[4]
    assert sent[1] == real_live.follow_up_message([(c["question"], c["answer"]), (c["reply"], c["follow"]["answer"])],
                                                  "and in 2025?")


def test_new_question_starts_a_fresh_conversation(chat_app):
    at, sent, replies = chat_app
    replies += [lambda q: _result(q, "ok", "Graffiti: 7.", ["SELECT 7"]),
                lambda q: _result(q, "ok", "Potholes: 42.", ["SELECT 42"])]
    _ask(at, "graffiti in 2026")
    at.sidebar.button[0].click().run()                                          # New question
    assert "What would you like to know about LA?" in _shown(at) and "Graffiti: 7." not in _shown(at)
    _ask(at, "potholes in 2026")
    assert sent[1] == "potholes in 2026"                                        # sent exactly as typed
    assert "Graffiti: 7." not in _shown(at)


def test_conversation_layout(chat_app):
    at, sent, replies = chat_app
    replies += [lambda q: _result(q, "ask", "Which area, and which kind of noise?"),
                lambda q: _result(q, "ok", "Leaf blowers in Woodland Hills: 42.", ["SELECT 42"])]
    _ask(at, "how bad is the noise near me")
    assert at.text_input(key="ask_text").placeholder == "Type your reply"
    _ask(at, "leaf blower in Woodland Hills")
    assert at.text_input(key="ask_text").placeholder == "Ask another question"
    shown = _shown(at)
    assert "More notes" not in shown or "<summary" in shown                    # folded, never open by default
    assert "<summary class=\"cl-small\">Show your work</summary>" in shown
    assert "What was sent to the AI" in shown and "Database queries" in shown


def test_answer_with_no_details_or_notes_shows_no_empty_list(chat_app):
    at, sent, replies = chat_app
    replies.append(lambda q: dict(_result(q, "ok", "Potholes: 42.", ["SELECT 42"]), caveats=[], shown={}))
    _ask(at, "potholes in 2026")
    shown = _shown(at)
    assert "Potholes: 42." in shown and '<ul class="cl-notes' not in shown and ">More notes<" not in shown
    assert ">None<" not in shown


def test_compact_card_shows_first_note_and_folds_the_rest(chat_app):
    at, _, _ = chat_app
    at.sidebar.button[4].click().run()                                          # the graffiti card
    shown = _shown(at)
    assert "Fewer reports does not prove there is less graffiti." in shown     # the first note, visible
    more = shown.index("<summary class=\"cl-small\">More notes</summary>")
    assert shown.index("City crews began logging") > more                     # the others are folded
    assert "<summary class=\"cl-small\">Show your work</summary>" in shown and "Database queries" in shown
    assert "143,411" in shown and "128,199" in shown                           # numbers unchanged
