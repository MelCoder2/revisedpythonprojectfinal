from datetime import datetime
from PyQt6.QtGui import QTextDocument
from PyQt6.QtPrintSupport import QPrinter

TEAL   = "#009688"
DARK   = "#1e293b"
MID    = "#334155"
MUTED  = "#64748b"
GREY   = "#94a3b8"
BG1    = "#ffffff"
BG2    = "#f8fafc"
BGHEAD = "#f1f5f9"
BORDER = "#e2e8f0"


class PDFRenderer:

    # ------------------------------------------------------------------ #
    #  Public entry points
    # ------------------------------------------------------------------ #

    def export_table(self, title, headers, data, filename, total=None,
                     dim_col=None, dim_value=None):
        date_str = self._date_str()
        body = self._table(headers, data, dim_col=dim_col, dim_value=dim_value)

        if total is not None:
            label = "GRAND TOTAL (Completed Only)" if dim_col is not None else "GRAND TOTAL"
            body += self._total_block(label, total)

        html = self._page(title, date_str, body)
        return self._print(html, filename)

    def export_summary(
        self,
        filename,
        sales_data,   sales_headers,   sales_total,
        service_data, service_headers, service_total,
        grand_total,
    ):
        date_str = self._date_str()

        sales_section = (
            self._section_heading("Sales") +
            self._table(sales_headers, sales_data, subtotal=("Sales Subtotal", sales_total))
            if sales_data
            else self._section_heading("Sales") + self._empty_notice("No sales records in this period.")
        )

        service_section = (
            self._section_heading("Service History") +
            self._table(
                service_headers, service_data,
                subtotal=("Services Subtotal (Completed only)", service_total),
                dim_col=4,
                dim_value="Cancelled",
            ) +
            f"<p style='font-size:11px;color:{GREY};margin:4px 0 0 4px;'>"
            f"* Cancelled services are shown in grey and excluded from the subtotal.</p>"
            if service_data
            else self._section_heading("Service History") +
                 self._empty_notice("No service history records in this period.")
        )

        footer = self._summary_footer(sales_total, service_total, grand_total)

        body  = sales_section + "<br/><br/>" + service_section + footer
        html  = self._page("Sales &amp; Services Summary Report", date_str, body)
        return self._print(html, filename)

    # ------------------------------------------------------------------ #
    #  HTML building blocks
    # ------------------------------------------------------------------ #

    def _page(self, title, date_str, body):
        return f"""
        <div style="font-family:'Segoe UI',Helvetica,sans-serif;padding:20px;color:{MID};">
            <div style="text-align:center;margin-bottom:30px;">
                <h1 style="color:{TEAL};margin:0;font-size:28px;font-weight:800;">{title}</h1>
                <p style="color:{MUTED};margin-top:5px;font-size:12px;">Generated on: {date_str}</p>
            </div>
            {body}
        </div>
        """

    def _section_heading(self, text):
        return (
            f"<h2 style='color:{DARK};font-size:16px;font-weight:700;"
            f"margin:0 0 10px 0;border-left:4px solid {TEAL};padding-left:10px;'>"
            f"{text}</h2>"
        )

    def _table(self, headers, data, subtotal=None, dim_col=None, dim_value=None):
        col_count = len(headers)

        ths = "".join(
            f"<th align='left' style='padding:12px;font-weight:700;"
            f"border-bottom:2px solid {BORDER};font-size:12px;"
            f"text-transform:uppercase;'>{h}</th>"
            for h in headers
        )
        head = f"<thead><tr style='background-color:{BGHEAD};color:{DARK};'>{ths}</tr></thead>"

        rows_html = ""
        for i, row in enumerate(data):
            bg    = BG1 if i % 2 == 0 else BG2
            color = GREY if (dim_col is not None and str(row[dim_col]) == dim_value) else MID
            tds   = "".join(
                f"<td style='padding:12px;border-bottom:1px solid {BGHEAD};"
                f"color:{color};font-size:13px;'>{v}</td>"
                for v in row
            )
            rows_html += f"<tr style='background-color:{bg};'>{tds}</tr>"
        body = f"<tbody>{rows_html}</tbody>"

        foot = ""
        if subtotal:
            label, amount = subtotal
            foot = (
                f"<tfoot><tr style='background-color:#e8f5f3;'>"
                f"<td colspan='{col_count - 1}' style='padding:12px;font-weight:700;"
                f"font-size:13px;color:{DARK};text-align:right;"
                f"border-top:2px solid {TEAL};'>{label}</td>"
                f"<td style='padding:12px;font-weight:900;font-size:14px;"
                f"color:{TEAL};border-top:2px solid {TEAL};'>₱{amount:,.2f}</td>"
                f"</tr></tfoot>"
            )

        return (
            f"<table width='100%' cellpadding='10' cellspacing='0' "
            f"style='border-collapse:collapse;border:1px solid {BORDER};'>"
            f"{head}{body}{foot}</table>"
        )

    def _total_block(self, label, amount):
        return (
            f"<div style='margin-top:20px;text-align:right;padding:15px;"
            f"background-color:{BGHEAD};border-radius:8px;'>"
            f"<span style='font-size:18px;font-weight:bold;color:{DARK};'>{label}: </span>"
            f"<span style='font-size:24px;font-weight:900;color:{TEAL};'>₱{amount:,.2f}</span>"
            f"</div>"
        )

    def _summary_footer(self, sales_total, service_total, grand_total):
        return (
            f"<div style='margin-top:28px;text-align:right;padding:18px 20px;"
            f"background-color:{BGHEAD};border-radius:8px;border-top:3px solid {TEAL};'>"
            f"<div style='font-size:13px;color:{MUTED};margin-bottom:4px;'>"
            f"Sales Subtotal: &nbsp;<strong style='color:{MID};'>₱{sales_total:,.2f}</strong>"
            f"&nbsp;&nbsp;+&nbsp;&nbsp;"
            f"Services Subtotal: &nbsp;<strong style='color:{MID};'>₱{service_total:,.2f}</strong>"
            f"</div>"
            f"<span style='font-size:18px;font-weight:bold;color:{DARK};'>GRAND TOTAL: </span>"
            f"<span style='font-size:26px;font-weight:900;color:{TEAL};'>₱{grand_total:,.2f}</span>"
            f"</div>"
        )

    def _empty_notice(self, text):
        return f"<p style='color:{GREY};font-size:13px;'>{text}</p>"

    # ------------------------------------------------------------------ #
    #  Qt printing
    # ------------------------------------------------------------------ #

    def _print(self, html, filename):
        try:
            doc = QTextDocument()
            doc.setHtml(html)
            printer = QPrinter()
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(filename)
            doc.print(printer)
            return True, f"Exported to {filename}"
        except Exception as e:
            return False, str(e)

    def _date_str(self):
        return datetime.now().strftime("%B %d, %Y | %I:%M %p")