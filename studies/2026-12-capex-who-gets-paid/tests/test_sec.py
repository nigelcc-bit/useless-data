"""Offline tests: hand-written pages in EDGAR's layout, no network and no contact address."""
import pandas as pd

from src import gates, sec, timing

ATOM = """<feed><company-info><cik>0001652044</cik><conformed-name>Alphabet Inc.</conformed-name></company-info>
<entry><content type="text/xml"><accession-number>0001-24-1</accession-number><filing-date>2024-04-25</filing-date>
<filing-href>https://www.sec.gov/a-index.htm</filing-href><filing-type>8-K</filing-type><items-desc>items 2.02 and 9.01</items-desc></content></entry>
<entry><content type="text/xml"><accession-number>0001-24-2</accession-number><filing-date>2024-03-01</filing-date>
<filing-href>https://www.sec.gov/b-index.htm</filing-href><filing-type>8-K</filing-type><items-desc>item 5.02</items-desc></content></entry></feed>"""
INDEX = '<div class="infoHead">Accepted</div>\n   <div class="info">2024-04-25 16:01:07</div>'


def test_parsers():
    name, f = sec.parse_list(ATOM)
    assert name == "Alphabet Inc." and [x["items"] for x in f] == ["items 2.02 and 9.01", "item 5.02"]
    assert sec.parse_accepted(INDEX) == "2024-04-25 16:01:07" and sec.parse_accepted("<html></html>") == ""


def test_refuses_without_a_contact(monkeypatch):
    monkeypatch.delenv("SEC_USER_AGENT", raising=False)
    monkeypatch.setattr(sec, "get", lambda u: (_ for _ in ()).throw(AssertionError("no request may be sent")))
    assert timing.main() == 2


def test_run_writes_only_202_filings_that_gates_can_read(monkeypatch, tmp_path):
    monkeypatch.setenv("SEC_USER_AGENT", "test")
    monkeypatch.setattr(sec, "get", lambda u: INDEX if u.endswith("index.htm") else ATOM)
    monkeypatch.setattr(timing, "COMPANIES", {"GOOGL": ("1652044", "ALPHABET")})
    monkeypatch.setattr(timing, "DATA", tmp_path)
    monkeypatch.setattr(gates, "DATA", tmp_path)
    assert timing.main() == 0
    d = gates.sec_times()
    assert len(d) == 1 and d["accepted"].iloc[0] == pd.Timestamp("2024-04-25 16:01:07")


def test_wrong_company_stops_without_writing(monkeypatch, tmp_path):
    monkeypatch.setenv("SEC_USER_AGENT", "test")
    monkeypatch.setattr(sec, "get", lambda u: ATOM)
    monkeypatch.setattr(timing, "COMPANIES", {"WDC": ("106040", "WESTERN DIGITAL")})
    monkeypatch.setattr(timing, "DATA", tmp_path)
    assert timing.main() == 1 and not (tmp_path / "sec_8k_202.csv").exists()
