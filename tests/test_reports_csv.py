"""4-topshiriq: CSV (formula) in'eksiyasidan himoya (TC-15, Issue #1)."""
import csv
import io

from hotel.reports import get_creator, safe_cell


def test_tc15_csv_formula_injection():
    """TC-15: hisobotdagi qiymat formula bilan boshlansa, Excel uni bajarmasligi kerak."""
    rows = [{"bron": 1, "mehmon": '=HYPERLINK("http://evil.example","bosing")', "xona": 101},
            {"bron": 2, "mehmon": "@SUM(1+1)", "xona": 102},
            {"bron": 3, "mehmon": "+998901234567", "xona": 103},
            {"bron": 4, "mehmon": "-2+3", "xona": 104}]
    text = get_creator("csv").generate(rows)
    cells = [c for line in csv.reader(io.StringIO(text)) for c in line]
    assert not [c for c in cells if c and c[0] in "=+-@"]
    assert "'=HYPERLINK" in text


def test_tc15b_normal_values_unchanged():
    """TC-15b: oddiy matn va manfiy sonlar o'zgarmaydi."""
    assert safe_cell("Ali Valiyev") == "Ali Valiyev"
    assert safe_cell(-5) == -5 and safe_cell("") == ""
    assert get_creator("csv").generate([{"a": "x", "b": -5}]) == "a,b\nx,-5\n"
