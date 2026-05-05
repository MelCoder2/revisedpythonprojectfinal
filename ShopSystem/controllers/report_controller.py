from models.sales_model import SalesModel      # explicit import — not "from models import ..."
from models.service_model import ServiceModel  # explicit import — not "from models import ..."


def _service_date(row) -> str:
    """Same helper as in manager_controller — pick the best date for filtering."""
    end_dt = row[5]
    if end_dt is not None:
        return str(end_dt)[:10]
    start_dt = row[4]
    return str(start_dt)[:10] if start_dt is not None else ""


def _filter_history(rows, from_str, to_str, status_filter):
    """Python safety-net filter — works even if the model ignores its params."""
    out = []
    for r in rows:
        if status_filter and r[7] != status_filter:
            continue
        d = _service_date(r)
        if d and not (from_str <= d <= to_str):
            continue
        out.append(r)
    return out


class ReportController:

    def __init__(self):
        self._sales   = SalesModel()
        self._service = ServiceModel()

    # ------------------------------------------------------------------ #
    #  SALES REPORT
    # ------------------------------------------------------------------ #

    def get_sales_data(self, from_str, to_str, payment_method=None):
        rows = self._sales.get_all(from_str, to_str)
        filtered = [
            r for r in rows
            if payment_method is None or str(r[6]) == payment_method
        ]
        headers = ["ID", "Date", "Customer", "Item", "Qty", "Total", "Payment", "Bank"]
        data = [
            [r[0] + 999, str(r[1])[:10], r[2], r[3], r[4], f"₱{r[5]:,.2f}", r[6], r[7] or "N/A"]
            for r in filtered
        ]
        total = sum(r[5] for r in filtered)
        return data, headers, total

    # ------------------------------------------------------------------ #
    #  ACTIVE SERVICES REPORT
    # ------------------------------------------------------------------ #

    def get_active_services_data(self):
        rows   = self._service.get_all()
        active = [r for r in rows if r[4] not in ("Completed", "Cancelled")]
        headers = ["ID", "Customer", "Service Type", "Description", "Status", "Price"]
        data = [
            [r[0] + 999, r[1], r[2], (r[3] or "")[:60], r[4], f"₱{r[5]:,.2f}"]
            for r in active
        ]
        return data, headers

    # ------------------------------------------------------------------ #
    #  HISTORY REPORT
    # ------------------------------------------------------------------ #

    def get_history_data(self, from_str, to_str, status_filter=None):
        # Pass params to model; then always apply Python safety-net filter.
        raw  = self._service.get_completed_cancelled(status_filter, from_str, to_str)
        rows = _filter_history(raw, from_str, to_str, status_filter)

        headers = ["ID", "Date Completed", "Customer", "Service", "Status", "Total", "Date Started"]
        data = [
            [r[0] + 999, str(r[5])[:10], r[1], r[2], r[7], f"₱{r[6]:,.2f}", str(r[4])[:10]]
            for r in rows
        ]
        total = sum(r[6] for r in rows if r[7] == "Completed")
        return data, headers, total

    # ------------------------------------------------------------------ #
    #  SUMMARY REPORT
    # ------------------------------------------------------------------ #

    def get_summary_data(self, from_str, to_str):
        sales_rows = self._sales.get_all(from_str, to_str)

        # Pass date params to model, then apply Python safety-net (no status filter = both statuses).
        raw_services = self._service.get_completed_cancelled(None, from_str, to_str)
        f_services   = _filter_history(raw_services, from_str, to_str, status_filter=None)

        sales_data = [
            [r[0] + 999, str(r[1])[:10], r[2], r[3], r[4], r[5], r[6]]
            for r in sales_rows
        ]
        sales_headers = ["ID", "Date", "Customer", "Item", "Qty", "Amount", "Payment"]
        sales_total   = sum(r[5] for r in sales_rows)

        service_data = [
            [r[0] + 999, _service_date(r), r[1], r[2], r[7], r[6]]
            for r in sorted(f_services, key=_service_date, reverse=True)
        ]
        service_headers = ["ID", "Date Completed", "Customer", "Service", "Status", "Amount"]
        service_total   = sum(r[6] for r in f_services if r[7] == "Completed")

        grand_total = sales_total + service_total

        return (
            sales_data,   sales_headers,   sales_total,
            service_data, service_headers, service_total,
            grand_total,
        )