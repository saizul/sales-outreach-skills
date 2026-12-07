import csv
import datetime as dt
import json

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "sales-discovery-call", "call_notes_to_crm.py"
cn = load_script(SKILL, SCRIPT)
TODAY = dt.date(2026, 12, 7)


def notes():
    return (FIXTURES / "call-notes.md").read_text()


def test_amounts():
    got = [(a["amount"], a["currency"]) for a in cn.parse_amounts("Tk 5 lakh, ৳ ৫০,০০০, $1,200, 2 crore taka, BDT 15k")]
    assert got == [(500000.0, "BDT"), (50000.0, "BDT"), (1200.0, "USD"), (20000000.0, "BDT"), (15000.0, "BDT")]
    assert cn.parse_amounts("we have 30 staff and 2 branches") == []
    assert cn.parse_amounts("USD 3,000") == [{"amount": 3000.0, "currency": "USD", "text": "USD 3,000"}]


def test_dates():
    assert cn.parse_dates("go live 15 March 2027", TODAY) == ["2027-03-15"]
    assert cn.parse_dates("demo on 12 Jan", TODAY) == ["2027-01-12"]
    assert cn.parse_dates("call on 20 Dec", TODAY) == ["2026-12-20"]
    assert cn.parse_dates("deadline 2027-02-01 or 05/02/2027", TODAY) == ["2027-02-01", "2027-02-05"]
    assert cn.parse_dates("within 2 weeks", TODAY) == ["2026-12-21"]
    assert cn.parse_dates("next week", TODAY) == ["2026-12-14"]
    assert cn.parse_dates("next month", TODAY) == ["2027-01-01"]
    assert cn.parse_dates("by end of quarter", TODAY) == ["2026-12-31"]
    assert cn.parse_dates("31 Feb 2027", TODAY) == []


def test_extract_full_notes():
    r = cn.extract(notes(), TODAY)
    assert r["company"] == "Example Traders Ltd"
    assert r["contact"].startswith("Rahim")
    assert r["budget"]["amount"] == 500000.0 and r["budget"]["currency"] == "BDT"
    assert len(r["budget_mentions"]) == 2
    assert any("CFO" in d for d in r["decision_makers"])
    assert any("Excel" in p for p in r["pains"])
    assert r["competitors"] == ["Zoho Inventory", "Odoo"]
    assert r["target_date"] == "2027-03-15"
    assert r["next_step"] == "demo with CFO on 12 Jan" and r["next_step_date"] == "2027-01-12"
    assert r["suggested_stage"] == "qualified - ready for proposal"
    assert r["missing"] == []
    assert r["evidence"]["budget"][0]["line"] == 5


def test_missing_fields_and_stage():
    r = cn.extract("Spoke briefly. They struggle with slow manual invoicing.", TODAY)
    assert r["suggested_stage"] == "discovery - need identified"
    assert set(r["missing"]) == {"budget", "authority", "timeline", "next_step"}
    r = cn.extract("Nice chat about the weather.", TODAY)
    assert r["suggested_stage"].startswith("unqualified")


def test_labelled_lines():
    text = "Budget: USD 4,000\nDM: Ms Rina (MD)\nPain: losing leads\nTimeline: launch 1 Feb 2027\nNext steps: send proposal by 10 Dec"
    r = cn.extract(text, TODAY)
    assert r["budget"]["currency"] == "USD" and r["decision_makers"] == ["Ms Rina (MD)"]
    assert r["target_date"] == "2027-02-01" and r["next_step_date"] == "2026-12-10"
    assert r["missing"] == []


def test_csv_flavours():
    r = cn.extract(notes(), TODAY)
    hub = list(csv.reader(cn.to_csv(r, "hubspot").splitlines()))
    assert hub[0][0] == "Company name" and hub[1][0] == "Example Traders Ltd" and hub[1][2] == "500000.00"
    pd = list(csv.reader(cn.to_csv(r, "pipedrive").splitlines()))
    assert pd[0][0] == "Organization" and len(pd[0]) == len(pd[1])


def test_cli(tmp_path):
    out = tmp_path / "deal.csv"
    r = run_script(
        SKILL, SCRIPT, str(FIXTURES / "call-notes.md"), "--today", "2026-12-07", "--csv", str(out), "--crm", "hubspot"
    )
    assert r.returncode == 0 and "qualified" in r.stdout
    assert out.read_text().startswith("Company name,")
    j = run_script(SKILL, SCRIPT, "-", "--json", "--today", "2026-12-07", stdin="They have a slow manual process.")
    assert j.returncode == 1 and json.loads(j.stdout)["missing"]
    assert run_script(SKILL, SCRIPT, str(tmp_path / "nope.md")).returncode == 2
    assert run_script(SKILL, SCRIPT, "-", "--today", "bad-date", stdin="x").returncode == 2
