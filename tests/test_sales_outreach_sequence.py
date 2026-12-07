import json

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "sales-outreach-sequence", "outreach_lint.py"
ol = load_script(SKILL, SCRIPT)


def codes(msg):
    return {f["code"] for f in msg["findings"]}


def test_good_sequence_is_clean():
    res = ol.lint((FIXTURES / "sequence-good.md").read_text())
    assert [m["title"] for m in res] == ["Email 1", "Follow-up 2"]
    assert res[0]["subject"] == "audit prep at Example Knit"
    assert res[1]["kind"] == "follow-up"
    for m in res:
        assert not [f for f in m["findings"] if f["severity"] != "info"], m


def test_bad_email_flags_everything():
    m = ol.lint((FIXTURES / "sequence-bad.md").read_text())[0]
    c = codes(m)
    for expected in [
        "spammy-claim",
        "filler",
        "placeholder",
        "links",
        "exclamation",
        "all-caps",
        "fake-reply",
        "no-opt-out",
    ]:
        assert expected in c, (expected, c)
    claims = " ".join(f["detail"] for f in m["findings"] if f["code"] == "spammy-claim")
    assert "100%" in claims and "risk-free" in claims and "best in the market" in claims
    placeholders = [f["detail"] for f in m["findings"] if f["code"] == "placeholder"]
    assert any("{company}" in p for p in placeholders) and any("{first_name}" in p for p in placeholders)


def test_word_boundaries_avoid_false_claims():
    text = (
        "Subject: contact now\n\nPlease contact Nowshin at our Dhaka office. Can we talk next week? Reply no to stop.\n"
    )
    m = ol.lint(text)[0]
    assert "spammy-claim" not in codes(m)


def test_markdown_link_not_placeholder():
    text = "Subject: hi\n\nSee [Case study](https://example.com/case). Worth a chat? Reply no to stop."
    assert "placeholder" not in codes(ol.lint(text)[0])
    assert "placeholder" in codes(ol.lint("Subject: hi\n\nHi [First Name], worth a chat?")[0])


def test_missing_subject_and_cta_and_length():
    long_body = "We help teams. " * 60
    m = ol.lint(long_body)[0]
    c = codes(m)
    assert {"no-subject", "no-cta", "too-long", "no-opt-out"} <= c


def test_many_questions():
    m = ol.lint("Subject: x\n\nA? B? C? Reply no to stop.")[0]
    assert "many-asks" in codes(m)


def test_split_by_rule_lines():
    msgs = ol.split_messages("Subject: a\n\nfirst?\n---\nsecond?\n")
    assert len(msgs) == 2 and msgs[0]["subject"] == "a" and msgs[1]["body"] == "second?"


def test_linkedin_limits():
    res = ol.lint((FIXTURES / "linkedin.md").read_text(), channel="linkedin")
    assert res[0]["kind"] == "connection" and res[1]["kind"] == "message"
    assert all(not [f for f in m["findings"] if f["severity"] != "info"] for m in res), res
    long_note = "## Connect\n" + "Hi Nadia, " + "great work on logistics. " * 14 + "Would be glad to connect?"
    r = ol.lint(long_note, channel="linkedin")[0]
    assert r["chars"] > 300 and "too-long" in codes(r)
    mid = "## Invite\nHi Nadia, " + "x" * 220 + " glad to connect?"
    assert "free-limit" in codes(ol.lint(mid, channel="linkedin")[0])
    assert "too-long" in codes(ol.lint(mid, channel="linkedin", free_account=True)[0])
    pitch = "## Connect\nHi Nadia, can we book a demo of our pricing? Happy to connect?"
    assert "pitch-in-invite" in codes(ol.lint(pitch, channel="linkedin")[0])
    link = "## Connect\nHi Nadia, see https://example.com glad to connect?"
    assert "links" in codes(ol.lint(link, channel="linkedin")[0])


def test_cli(tmp_path):
    ok = run_script(SKILL, SCRIPT, str(FIXTURES / "sequence-good.md"))
    assert ok.returncode == 0 and "ok" in ok.stdout
    bad = run_script(SKILL, SCRIPT, str(FIXTURES / "sequence-bad.md"), "--json")
    assert bad.returncode == 1 and json.loads(bad.stdout)["messages"][0]["findings"]
    li = run_script(SKILL, SCRIPT, str(FIXTURES / "linkedin.md"), "--channel", "linkedin")
    assert li.returncode == 0
    assert run_script(SKILL, SCRIPT, str(tmp_path / "missing.md")).returncode == 2
    assert run_script(SKILL, SCRIPT, "-", stdin="   ").returncode == 2
    assert run_script(SKILL, SCRIPT, "-", stdin="Subject: hi\n\nWorth a chat? Reply no to stop.").returncode == 0


def test_bangla_opt_out():
    text = "Subject: অর্ডার\n\nআগামী সপ্তাহে ১৫ মিনিট কথা বলা যাবে?\nপ্রাসঙ্গিক না হলে জানালে আর মেইল করব না।"
    assert "no-opt-out" not in codes(ol.lint(text)[0])
