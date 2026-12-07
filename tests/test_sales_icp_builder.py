import json

from conftest import FIXTURES, load_script, run_script

SKILL, SCRIPT = "sales-icp-builder", "icp_from_deals.py"
icp = load_script(SKILL, SCRIPT)


def rows():
    import csv

    with open(FIXTURES / "deals.csv", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def test_parse_number_bd_formats():
    assert icp.parse_number("4,50,000") == 450000
    assert icp.parse_number("4 lakh") == 400000
    assert icp.parse_number("BDT 1.2 crore") == 12_000_000
    assert icp.parse_number("$15k") == 15000
    assert icp.parse_number("৳ ৫০,০০০") == 50000
    assert icp.parse_number("") is None and icp.parse_number("n/a") is None


def test_size_bands_and_outcome():
    assert icp.size_band("8") == "1-10"
    assert icp.size_band("120") == "51-200"
    assert icp.size_band("51-200") == "51-200"
    assert icp.size_band("5000") == "1000+"
    assert icp.outcome("Closed Won") == "won"
    assert icp.outcome("Closed Lost") == "lost"
    assert icp.outcome("Negotiation") is None


def test_columns_mapped():
    cols = icp.map_columns(list(rows()[0].keys()))
    assert cols["value"] == "Amount" and cols["size"] == "Employees" and cols["source"] == "Lead Source"
    assert cols["created"] == "Create Date" and cols["closed"] == "Close Date"


def test_analysis_overall_and_segments():
    r = icp.analyse(rows(), min_deals=5)
    o = r["overall"]
    assert o["closed"] == 14 and o["won"] == 7  # open deal D15 ignored
    assert o["win_rate"] == 0.5
    garments = next(s for s in r["segments"]["industry"] if s["segment"] == "Garments")
    assert garments["closed"] == 6 and garments["won"] == 4
    assert garments["avg_won_value"] == 487500.0
    assert garments["avg_cycle_days"] == 31.8
    retail = next(s for s in r["segments"]["industry"] if s["segment"] == "Retail")
    assert retail["win_rate"] == 0.2


def test_recommendation_respects_min_deals():
    r = icp.analyse(rows(), min_deals=5)
    rec = {(s["dimension"], s["segment"]) for s in r["recommended"]}
    assert ("industry", "Garments") in rec
    assert ("industry", "Pharma") not in rec  # only 2 deals
    assert "industry=Pharma" in r["promising_but_small"]
    assert all(s["closed"] >= 5 for s in r["recommended"])
    low = icp.analyse(rows(), min_deals=2)
    assert ("industry", "Pharma") in {(s["dimension"], s["segment"]) for s in low["recommended"]}


def test_cli_text_and_json(tmp_path):
    r = run_script(SKILL, SCRIPT, str(FIXTURES / "deals.csv"))
    assert r.returncode == 0 and "Recommended ICP segments" in r.stdout and "| Garments |" in r.stdout
    j = run_script(SKILL, SCRIPT, str(FIXTURES / "deals.csv"), "--json")
    assert json.loads(j.stdout)["overall"]["won"] == 7


def test_cli_no_recommendation_and_errors(tmp_path):
    small = tmp_path / "small.csv"
    small.write_text("Industry,Amount,Status\nRetail,100,Won\nRetail,200,Lost\n")
    r = run_script(SKILL, SCRIPT, str(small))
    assert r.returncode == 1 and "No segment" in r.stdout
    nostage = tmp_path / "nostage.csv"
    nostage.write_text("Industry,Amount\nRetail,100\n")
    assert run_script(SKILL, SCRIPT, str(nostage)).returncode == 2
    assert run_script(SKILL, SCRIPT, str(tmp_path / "missing.csv")).returncode == 2


def test_stdin():
    r = run_script(SKILL, SCRIPT, "-", "--min-deals", "1", stdin="industry,deal_value,status\nIT,5000,won\n")
    assert r.returncode == 0
