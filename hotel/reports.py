"""Factory Method patterni: hisobot turi sozlamaga qarab tanlanadi."""
import csv
import html
import io
from abc import ABC, abstractmethod
from typing import Dict, List

Rows = List[Dict[str, object]]


_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def safe_cell(value):
    """CSV in'eksiyasidan himoya: Excel formula deb qabul qiladigan matnning oldiga ' qo'yiladi."""
    if isinstance(value, str) and value.startswith(_FORMULA_PREFIXES):
        return "'" + value
    return value


class Report(ABC):  # Product
    @abstractmethod
    def render(self, rows: Rows) -> str:
        ...


class HtmlReport(Report):
    def render(self, rows):
        if not rows:
            return "<table></table>"
        head = "".join(f"<th>{html.escape(str(k))}</th>" for k in rows[0])
        body = "".join(
            "<tr>" + "".join(f"<td>{html.escape(str(v))}</td>" for v in r.values()) + "</tr>"
            for r in rows)
        return f"<table><tr>{head}</tr>{body}</table>"


class CsvReport(Report):
    def render(self, rows):
        if not rows:
            return ""
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows([{k: safe_cell(v) for k, v in row.items()} for row in rows])
        return buf.getvalue()


class TextReport(Report):
    def render(self, rows):
        return "\n".join(" | ".join(str(v) for v in r.values()) for r in rows)


class ReportCreator(ABC):  # Creator
    @abstractmethod
    def factory_method(self) -> Report:
        ...

    def generate(self, rows: Rows) -> str:
        return self.factory_method().render(rows)


class HtmlReportCreator(ReportCreator):
    def factory_method(self):
        return HtmlReport()


class CsvReportCreator(ReportCreator):
    def factory_method(self):
        return CsvReport()


class TextReportCreator(ReportCreator):
    def factory_method(self):
        return TextReport()


CREATORS = {"html": HtmlReportCreator, "csv": CsvReportCreator, "txt": TextReportCreator}


def get_creator(kind: str) -> ReportCreator:
    """Sozlamadagi hisobot turiga mos Creator'ni qaytaradi."""
    try:
        return CREATORS[kind]()
    except KeyError:
        raise ValueError(f"Noma'lum hisobot turi: {kind}") from None
