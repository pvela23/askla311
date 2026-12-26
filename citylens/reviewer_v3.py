"""Reviewer v3: Reviewer v2 plus four checks before it approves (checks 8-11).

v2 (citylens/reviewer_v2.py) is unchanged and still selectable, so the two can be compared. v3 uses the
same code checks, spot-check limit, revision limit, severity handling and caveat override as v2. It adds:
- Check 8, Fit: the Reviewer writes one sentence on what the question asks; the answer's opening must
  answer that, not a nearby question.
- Check 9, Fair comparison: every comparison is like with like and follows the comparison rules in the
  notes, or the answer says it can't.
- Check 10, Backed claims: every claim in words (trends, ranges, "all", "most", "across LA") is shown by
  the query results or stated in the notes; a cause only if the notes state it; a top-N list says nothing
  about what is outside it.
- Check 11, Required caveats: every caveat the notes say an answer must, should or always include (or
  "say that") for this kind of request is there.
- Check 8 passes a decline or a clarifying question when that is the right response.
An issue under checks 8-11 is always blocking, whatever severity the Reviewer gave it, and its fix names
the exact sentence to change. A required caveat the Reviewer itself marks as missing turns APPROVED into
REVISE. Style, layout and nice-to-have details go under check 12 (presentation), which is always minor.
"""
from __future__ import annotations

import copy
import datetime as dt
import re
from pathlib import Path
from typing import Any

from . import review_checks as rc
from . import reviewer_v2 as v2
from .executor import Executor
from .reviewer import review_once
from .schema import build_schema_text

ROOT = Path(__file__).resolve().parent.parent

NEW_CHECKS = {8: "Fit", 9: "Fair comparison", 10: "Backed claims", 11: "Required caveats"}
PRESENTATION_CHECK = 12      # style, layout, nice-to-have details: always minor

# --- the verdict tool: v2's, plus question_asks and required_caveats, checks numbered 1-11 ---------------
SUBMIT_REVIEW_V3_TOOL = copy.deepcopy(v2.SUBMIT_REVIEW_V2_TOOL)
_props = SUBMIT_REVIEW_V3_TOOL["input_schema"]["properties"]
_props["question_asks"] = {
    "type": "string",
    "description": "Check 8: one sentence saying what the question asks (what is measured, for which place and "
                   "period, and in what form).",
}
_props["required_caveats"] = {
    "type": "array",
    "description": "Check 11: one entry per rule in the notes about what an answer tells the reader that uses "
                   "'must', 'should', 'say that' or 'always' and applies to this question. Empty if none applies.",
    "items": {"type": "object", "properties": {
        "rule": {"type": "string", "description": "The rule, shortened, with its section or row in the notes."},
        "present": {"type": "boolean", "description": "True only if the answer says it."},
        "sentence_to_add": {"type": "string", "description": "The exact sentence to add when present is false; "
                                                             "empty when present is true."}},
        "required": ["rule", "present", "sentence_to_add"], "additionalProperties": False},
}
_issue = _props["issues"]["items"]["properties"]
_issue["check"] = {"type": "integer", "description": "Which check failed (1-11), or 12 for presentation: style, "
                                                  "layout and nice-to-have details."}
_issue["severity"] = {"type": "string", "enum": ["blocking", "minor"],
                      "description": "blocking: changes what the answer tells the resident; always blocking "
                                     "for checks 8-11 and always minor for check 12."}
_issue["fix"] = {"type": "string", "description": "What the Analyst should do to fix it. For checks 8-11: quote "
                                                  "the exact sentence to change and give the sentence to put in "
                                                  "its place, or the exact sentence to add."}
SUBMIT_REVIEW_V3_TOOL["input_schema"]["required"] = (
    ["verdict", "question_asks"] + SUBMIT_REVIEW_V3_TOOL["input_schema"]["required"][1:] + ["required_caveats"])
del _props, _issue

# --- the instructions: v2's, with checks 8-11 added after check 7 ---------------------------------------
NEW_CHECKS_TEXT = """Then run these four checks before you approve. Failing any of them is blocking.
8. Fit. In question_asks, write one sentence saying what the question asks: what is measured, for which place and which period, and in what form (a count, a ranking, a trend, a comparison). Then read the answer's opening, its first sentence or headline. It must answer that question directly, not a nearby one: not a different measure (for example how many requests instead of how long they waited), a different place or period, one part of what was asked presented as the whole, or a related fact instead of the one asked for. If the right response is to decline the question or to ask one short clarifying question (see "Declines and clarifying questions" below), an opening that declines or asks it passes this check. If the data can't measure exactly what was asked, an opening that gives the closest available count passes, as long as the answer says plainly what can't be separated. Otherwise, if the opening answers something else, or the reader has to look further down to find the answer, that is a blocking issue: quote the opening and give the opening sentence that answers the question.
9. Fair comparison. Any comparison in the answer, between years, months, periods, areas, groups or request types, must compare like with like: periods of the same length and the same months, the same request types, sources and filters on each side, and the same kind of measure. It must also follow every comparison rule in data/quirks.md (for example, comparing the same months in each year, and how partial months and small groups are handled). If the data can't give a fair comparison, the answer must say so plainly and say what it compared instead. A comparison that isn't like with like and doesn't say so is blocking: quote the sentence and say what to compare instead, or give the sentence that states the limit.
10. Backed claims. Every claim in words, not only every number, must be backed: either the query results show it, or data/quirks.md or data/plain_words.md states it. This includes trends ("declining since…", "rising", "steady"), which need a result for each period the trend covers; ranges ("between … and …", "from … to …"), which need both ends; and words of extent such as "all", "every", "most", "none", "only", "across LA" or "citywide", which need a result that covers the whole group they describe. A cause or explanation is allowed only if data/quirks.md or data/plain_words.md states it (such a cause is not a claimed cause under check 5); query results alone never back one. Results for a top 10 or top 20 list say nothing about the areas or types outside it, so they can't back a claim about "all areas", "the rest" or "across LA". A claim that neither the results nor the notes back is blocking: quote the sentence and give a sentence that is backed, or say it must be removed, or name the query that would show it. A statement that is wider than the results is blocking even if a careful reader could work out what it means. Never log it as minor.
11. Required caveats. Find every rule in data/quirks.md and data/plain_words.md about what an answer tells the reader for this kind of request that uses "must", "should", "say that" or "always" (for example: an answer must mention something, should explain something, says that something is included or not, or always shows something), and list each one that applies to this question in required_caveats, saying whether the answer has it. A missing required caveat is blocking: give the exact sentence to add. Don't list rules that don't apply to this question.

Issues under checks 8-11 are always blocking. Use them only when the opening doesn't answer the question, a comparison isn't fair and doesn't say so, a claim is backed by neither the results nor the notes, or a required caveat is missing. Style, layout and nice-to-have details are never a failure of checks 8-11: put them under check 12 (Presentation), which is always minor and never blocks.

"""

_V2_HOW_TO_WORK = "\nDeclines and clarifying questions:"
assert v2.REVIEWER_V2_INSTRUCTIONS.count(_V2_HOW_TO_WORK) == 1
REVIEWER_V3_INSTRUCTIONS = (
    v2.REVIEWER_V2_INSTRUCTIONS
    .replace("Run these checks:\n", "Run these checks (1-7, then 8-11):\n", 1)
    .replace(_V2_HOW_TO_WORK, "\n" + NEW_CHECKS_TEXT.rstrip("\n") + "\n" + _V2_HOW_TO_WORK, 1)
    .replace("Fill in number_sources, caveat_checks (one per caveat) and flagged_numbers (one per number the code flagged).",
             "Fill in question_asks, number_sources, caveat_checks (one per caveat), flagged_numbers (one per number "
             "the code flagged) and required_caveats (one per required caveat that applies).", 1)
    .replace("a broken quirks rule, or anything else",
             "a broken quirks rule, any failure of checks 8-11, or anything else", 1)
    .replace("For each issue give the check number, the exact numbers or text involved, and a concrete fix.",
             "For each issue give the check number, the exact numbers or text involved, and a concrete fix; for "
             "checks 8-11 the fix quotes the exact sentence to change and gives the sentence to put in its place. "
             "Style, layout and nice-to-have points go under check 12 and are minor.", 1)
)


def build_reviewer_system(ex: Executor) -> str:
    read = lambda p: (ROOT / p).read_text(encoding="utf-8")          # noqa: E731
    return "\n\n".join([
        REVIEWER_V3_INSTRUCTIONS,
        "# Schema\n\n" + build_schema_text(ex),
        "# data/quirks.md\n\n" + read("data/quirks.md"),
        "# data/plain_words.md\n\n" + read("data/plain_words.md"),
    ])


data_coverage = v2.data_coverage


def _check_no(issue: dict) -> int | None:
    """The issue's check number; the model sometimes sends it as text ("8")."""
    try:
        return int(str(issue.get("check")).strip())
    except ValueError:
        return None


def _force_blocking(rv: dict) -> list[str]:
    """Checks 8-11 always block and check 12 (presentation) never does: severities are set to match, and an
    APPROVED with any issue under checks 8-11 becomes REVISE. Runs before v2's severity step."""
    if rv.get("source") != "reviewer":
        return []
    out = []
    issues = rv.get("issues") or []
    made = [i for i in issues if _check_no(i) in NEW_CHECKS and i.get("severity") != "blocking"]
    for i in made:
        i["severity"] = "blocking"
    if made:
        out.append(f"{len(made)} issue(s) under checks 8-11 not marked blocking were made blocking")
    eased = [i for i in issues if _check_no(i) == PRESENTATION_CHECK and i.get("severity") != "minor"]
    for i in eased:
        i["severity"] = "minor"
    if eased:
        out.append(f"{len(eased)} presentation issue(s) (check 12) were made minor")
    if rv.get("verdict") == "APPROVED" and any(_check_no(i) in NEW_CHECKS for i in issues):
        rv["verdict"] = "REVISE"
        rv["feedback"] = (rv.get("feedback") or "").strip() or "The review found problems under checks 8-11."
        out.append("APPROVED changed to REVISE: the review listed issues under checks 8-11")
    return out


_WORD = re.compile(r"[a-z0-9]+")
_NOT_CONTENT = {"quirks", "plain", "words", "notes", "that", "this", "with", "when", "from", "they", "their",
                "them", "than", "then", "also", "must", "should", "always", "answer", "says", "said", "caveat",
                "required", "missing", "sentence", "add", "include", "includes", "mention", "state"}
COVERED_SHARE = 0.6          # a check 11 issue that uses this share of a rule's words already covers that rule


def _content_words(text: str) -> set[str]:
    return {w for w in _WORD.findall((text or "").lower()) if len(w) >= 4 and w not in _NOT_CONTENT}


def _covered(text_words: set[str], phrase: str) -> bool:
    words = _content_words(phrase)
    return bool(words) and len(words & text_words) / len(words) >= COVERED_SHARE


def _required_caveat_override(rv: dict) -> list[str]:
    """A required caveat the review marks as missing is a blocking check 11 issue; it turns APPROVED into REVISE.

    The Analyst gets each fix once: a missing caveat is added as an issue only if no check 11 issue (the
    Reviewer's own, or one added here) already covers it, that is, uses most of the rule's words or most
    of the sentence to add. The Reviewer rewords rules, so an exact match isn't enough."""
    if rv.get("source") != "reviewer":
        return []
    missing = [c for c in (rv.get("submitted") or {}).get("required_caveats") or [] if c.get("present") is False]
    if not missing:
        return []
    issues = list(rv.get("issues") or [])
    for c in missing:
        rule, add = (c.get("rule") or "").strip(), (c.get("sentence_to_add") or "").strip()
        listed = _content_words(" ".join(f"{i.get('problem', '')} {i.get('fix', '')}"
                                         for i in issues if _check_no(i) == 11))
        if _covered(listed, rule) or _covered(listed, add):
            continue
        issues.append({"check": 11, "severity": "blocking", "problem": f"Required caveat missing: {rule}",
                       "fix": f"Add this sentence: {add}" if add else "Add the caveat this rule requires."})
    rv["issues"] = issues
    if rv.get("verdict") != "APPROVED":
        return []
    rv["verdict"] = "REVISE"
    rv["feedback"] = (rv.get("feedback") or "").strip() or "The review marked required caveats as missing."
    return [f"APPROVED changed to REVISE: the review itself marked {len(missing)} required caveat(s) as missing"]


def review_once_v3(reviewer: Any, system: str, ex: Executor, question: str, sql_runs: list[dict], draft: str,
                   coverage: tuple[dt.date, dt.date]) -> dict:
    """One v3 review: v2's code checks and model review with the v3 tool, then the v2 and v3 overrides."""
    findings = rc.run_all(question, draft or "", sql_runs, coverage)
    rv = review_once(reviewer, system, ex, question, sql_runs, draft,
                     input_text=v2.build_review_input_v2(question, sql_runs, draft or "", findings),
                     submit_tool=SUBMIT_REVIEW_V3_TOOL)
    rv["code_findings"] = findings
    sub = rv.get("submitted") or {}
    rv["question_asks"] = sub.get("question_asks") or ""
    rv["number_sources"] = sub.get("number_sources") or []
    rv["caveat_checks"] = sub.get("caveat_checks") or []
    rv["flagged_numbers"] = sub.get("flagged_numbers") or []
    rv["required_caveats"] = sub.get("required_caveats") or []
    forced = _force_blocking(rv)                    # first, so v2's severity step can't approve a check 8-11 issue
    rv["overrides"] = forced + v2._apply_severity(rv) + v2._override(rv) + _required_caveat_override(rv)
    return rv
