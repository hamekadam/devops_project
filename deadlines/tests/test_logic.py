from datetime import date

from logic import dagen_over, status, tekst_dagen

VANDAAG = date(2026, 12, 11)


def test_dagen_over():
    assert dagen_over(date(2026, 12, 18), VANDAAG) == 7
    assert dagen_over(date(2026, 12, 10), VANDAAG) == -1


def test_status():
    assert status(date(2026, 12, 10), VANDAAG) == "te-laat"
    assert status(date(2026, 12, 11), VANDAAG) == "dringend"
    assert status(date(2026, 12, 14), VANDAAG) == "dringend"
    assert status(date(2026, 12, 18), VANDAAG) == "binnenkort"
    assert status(date(2026, 12, 25), VANDAAG) == "ok"
    assert status(date(2026, 12, 10), VANDAAG, klaar=True) == "klaar"


def test_tekst_dagen():
    assert tekst_dagen(date(2026, 12, 11), VANDAAG) == "vandaag"
    assert tekst_dagen(date(2026, 12, 12), VANDAAG) == "morgen"
    assert tekst_dagen(date(2026, 12, 16), VANDAAG) == "nog 5 dagen"
    assert tekst_dagen(date(2026, 12, 10), VANDAAG) == "1 dag te laat"
    assert tekst_dagen(date(2026, 12, 8), VANDAAG) == "3 dagen te laat"
