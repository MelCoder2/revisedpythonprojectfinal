import math
from PyQt6.QtCore import QObject, pyqtSignal
from models.product_model import ProductModel
from models.sales_model import SalesModel
from models.service_model import ServiceModel
from models.user_model import UserModel
from models.stats_model import StatsModel

PAGE_SIZE = 10


def _service_date(row) -> str:
    end_dt = row[5]
    if end_dt is not None:
        return str(end_dt)[:10]
    start_dt = row[4]
    return str(start_dt)[:10] if start_dt is not None else ""


def _filter_history(rows, from_str, to_str, status_filter):
    out = []
    for r in rows:
        if status_filter and r[7] != status_filter:
            continue
        d = _service_date(r)
        if d and not (from_str <= d <= to_str):
            continue
        out.append(r)
    return out


class ManagerController(QObject):
    products_changed = pyqtSignal()
    services_changed = pyqtSignal()
    history_changed  = pyqtSignal()
    sales_changed    = pyqtSignal()
    stats_changed    = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._product_model = ProductModel()
        self._service_model = ServiceModel()
        self._sales_model   = SalesModel()
        self._user_model    = UserModel()
        self._stats_model   = StatsModel()

        self._history_page      = 0
        self._history_per_page  = 10
        self._sales_page        = 0
        self._sales_per_page    = 10
        self._services_page     = 0
        self._services_per_page = 10

    # ------------------------------------------------------------------ #
    #  PRODUCT MANAGEMENT
    # ------------------------------------------------------------------ #

    def get_next_product_code(self):
        try:
            all_codes = self._product_model.get_all_codes()
            if not all_codes:
                return "1000"
            numeric_codes = [int(c) for c in all_codes if str(c).isdigit()]
            if not numeric_codes:
                return "1000"
            return str(max(max(numeric_codes) + 1, 1000))
        except Exception as e:
            print("Next Code Error:", e)
            return "1000"

    def add_product(self, code, name, price, stock, category, details):
        if not name or not price or not stock or not category:
            return False, "Fill all required fields"
        try:
            self._product_model.add(code, name, float(price), int(stock), category, details)
            self.products_changed.emit()
            self.stats_changed.emit()
            return True, f"Product Added with Code: {code}"
        except Exception as e:
            if "already taken" in str(e):
                return False, str(e)
            return False, f"Invalid Input: {e}"

    def restock_product(self, product_id, quantity):
        if quantity <= 0:
            return False, "Quantity must be positive"
        try:
            self._product_model.restock(product_id, quantity)
            self.products_changed.emit()
            self.stats_changed.emit()
            return True, f"Successfully added {quantity} units"
        except Exception as e:
            return False, str(e)

    def delete_product(self, product_id):
        self._product_model.delete(product_id)
        self.products_changed.emit()
        self.stats_changed.emit()
        return True, "Product deleted"

    def get_all_products(self, category=None, search=None):
        return self._product_model.get_all(category, search)

    def get_product_by_id(self, pid):
        return next((p for p in self._product_model.get_all() if p[0] == pid), None)

    def get_categories(self):
        return self._product_model.get_categories()

    # ------------------------------------------------------------------ #
    #  CUSTOMER MANAGEMENT
    # ------------------------------------------------------------------ #

    def get_all_customers(self):
        return self._user_model.get_all_customers()

    # ------------------------------------------------------------------ #
    #  SERVICE MANAGEMENT  (pending / accepted)
    # ------------------------------------------------------------------ #

    def get_all_services(self):
        return self._service_model.get_all()

    def get_services_page_data(self):
        all_services = self.get_all_services()
        pending      = [s for s in all_services if s[4] not in ("Completed", "Cancelled")]
        total_pages  = max(1, (len(pending) + self._services_per_page - 1) // self._services_per_page)
        if self._services_page >= total_pages:
            self._services_page = max(0, total_pages - 1)
        start = self._services_page * self._services_per_page
        return pending[start:start + self._services_per_page], self._services_page, total_pages

    def mark_service_accepted(self, service_id):
        self._service_model.update_status(service_id, "Accepted")
        self.services_changed.emit()
        self.stats_changed.emit()
        return True, "Service marked as accepted"

    def mark_service_complete(self, service_id):
        self._service_model.update_status(service_id, "Completed")
        self.services_changed.emit()
        self.history_changed.emit()
        self.stats_changed.emit()
        return True, "Service marked as completed"

    def cancel_service(self, service_id):
        self._service_model.update_status(service_id, "Cancelled")
        self.services_changed.emit()
        self.history_changed.emit()
        self.stats_changed.emit()
        return True, "Service cancelled"

    def next_services_page(self):
        _, _, total_pages = self.get_services_page_data()
        if self._services_page < total_pages - 1:
            self._services_page += 1
            self.services_changed.emit()
            return True
        return False

    def prev_services_page(self):
        if self._services_page > 0:
            self._services_page -= 1
            self.services_changed.emit()
            return True
        return False

    def reset_services_page(self):
        self._services_page = 0

    # ------------------------------------------------------------------ #
    #  HISTORY  (Completed / Cancelled)
    # ------------------------------------------------------------------ #

    def get_history_page_data(self, from_str, to_str, status_filter=None):
        raw = self._service_model.get_completed_cancelled(status_filter, from_str, to_str)
        all_history = _filter_history(raw, from_str, to_str, status_filter)

        total_records = len(all_history)
        grand_total   = sum(r[6] for r in all_history if r[7] == "Completed")
        total_pages   = max(1, (total_records + self._history_per_page - 1) // self._history_per_page)
        if self._history_page >= total_pages:
            self._history_page = max(0, total_pages - 1)

        start = self._history_page * self._history_per_page
        return (
            all_history[start:start + self._history_per_page],
            self._history_page, total_pages, grand_total, total_records,
        )

    def next_history_page(self, from_str, to_str, status_filter=None):
        _, _, total_pages, _, _ = self.get_history_page_data(from_str, to_str, status_filter)
        if self._history_page < total_pages - 1:
            self._history_page += 1
            self.history_changed.emit()
            return True
        return False

    def prev_history_page(self):
        if self._history_page > 0:
            self._history_page -= 1
            self.history_changed.emit()
            return True
        return False

    def reset_history_page(self):
        self._history_page = 0

    # ------------------------------------------------------------------ #
    #  SALES DATA
    # ------------------------------------------------------------------ #

    def get_sales_page_data(self, from_str, to_str, payment_method=None):
        all_sales = self._sales_model.get_all(from_str, to_str)
        filtered  = [
            r for r in all_sales
            if payment_method is None or str(r[6]) == payment_method
        ]
        total_records = len(filtered)
        grand_total   = sum(r[5] for r in filtered)
        total_pages   = max(1, (total_records + self._sales_per_page - 1) // self._sales_per_page)
        if self._sales_page >= total_pages:
            self._sales_page = max(0, total_pages - 1)
        start = self._sales_page * self._sales_per_page
        return (
            filtered[start:start + self._sales_per_page],
            self._sales_page, total_pages, grand_total, total_records,
        )

    def next_sales_page(self, from_str, to_str, payment_method=None):
        _, _, total_pages, _, _ = self.get_sales_page_data(from_str, to_str, payment_method)
        if self._sales_page < total_pages - 1:
            self._sales_page += 1
            self.sales_changed.emit()
            return True
        return False

    def prev_sales_page(self):
        if self._sales_page > 0:
            self._sales_page -= 1
            self.sales_changed.emit()
            return True
        return False

    def reset_sales_page(self):
        self._sales_page = 0

    # ------------------------------------------------------------------ #
    #  STATISTICS
    # ------------------------------------------------------------------ #

    def get_stats(self):
        return self._stats_model.get_stats()

    def get_revenue_breakdown(self):
        sales_rev = sum(r[5] for r in self._sales_model.get_all())
        svc_rev   = sum(r[5] for r in self.get_all_services() if r[4] == "Completed")
        return [("Product Sales", sales_rev), ("Services", svc_rev)]

    def get_orders_breakdown(self):
        all_services = self.get_all_services()
        return [
            ("Product Sales",      len(self._sales_model.get_all())),
            ("Completed Services", sum(1 for s in all_services if s[4] == "Completed")),
            ("Pending Services",   sum(1 for s in all_services if s[4] == "Pending")),
            ("Cancelled Services", sum(1 for s in all_services if s[4] == "Cancelled")),
        ]

    def get_customer_activity(self):
        customers = {c[0]: {"orders": 0, "spent": 0} for c in self.get_all_customers()}
        for sale in self._sales_model.get_all():
            _, _, cust, _, _, total, _, _ = sale
            customers.setdefault(cust, {"orders": 0, "spent": 0})
            customers[cust]["orders"] += 1
            customers[cust]["spent"]  += total
        for svc in self.get_all_services():
            _, cust, _, _, status, price = svc
            if status == "Completed":
                customers.setdefault(cust, {"orders": 0, "spent": 0})
                customers[cust]["orders"] += 1
                customers[cust]["spent"]  += price
        return customers