# controllers/manager_controller.py
# CONTROLLER - Owns all business logic, state, and data formatting.
# The View calls action methods and receives ready-to-render data back.
# The View NEVER touches controller state directly.

import database
from datetime import datetime


class ManagerController:

    def __init__(self):
        # Pagination state is private to the Controller.
        # Views reset/advance pages through action methods only.
        self._history_page = 0
        self._history_per_page = 10
        self._sales_page = 0
        self._sales_per_page = 10
        self._services_page = 0
        self._services_per_page = 10

    # ------------------------------------------------------------------ #
    #  PRODUCT MANAGEMENT
    # ------------------------------------------------------------------ #

    def get_next_product_code(self):
        try:
            all_codes = database.get_all_codes()
            if not all_codes:
                return "1000"
            numeric_codes = [int(c) for c in all_codes if str(c).isdigit()]
            if not numeric_codes:
                return "1000"
            next_code = max(numeric_codes) + 1
            return str(max(next_code, 1000))
        except Exception as e:
            print("Next Code Error:", e)
            return "1000"

    def add_product(self, code, name, price, stock, category, details):
        if not name or not price or not stock or not category:
            return False, "Fill all required fields"
        try:
            database.add_product(code, name, float(price), int(stock), category, details)
            return True, f"Product Added with Code: {code}"
        except Exception as e:
            if "already taken" in str(e):
                return False, str(e)
            return False, f"Invalid Input: {e}"

    def restock_product(self, product_id, quantity):
        if quantity <= 0:
            return False, "Quantity must be positive"
        try:
            database.restock_product(product_id, quantity)
            return True, f"Successfully added {quantity} units"
        except Exception as e:
            return False, str(e)

    def delete_product(self, product_id):
        database.delete_product(product_id)
        return True, "Product deleted"

    def get_all_products(self, category=None, search=None):
        return database.get_products(category, search)

    def get_product_by_id(self, pid):
        """Returns a single product tuple by ID, or None if not found."""
        products = database.get_products()
        return next((p for p in products if p[0] == pid), None)

    def get_categories(self):
        return database.get_categories()

    # ------------------------------------------------------------------ #
    #  CUSTOMER MANAGEMENT
    # ------------------------------------------------------------------ #

    def get_all_customers(self):
        return database.get_all_customers()

    # ------------------------------------------------------------------ #
    #  SERVICE MANAGEMENT
    # ------------------------------------------------------------------ #

    def get_all_services(self):
        return database.get_all_services_joined()

    def get_services_page_data(self):
        """
        Returns everything the View needs to render the services tab in one call:
        (rows_for_page, current_page, total_pages)
        """
        all_services = self.get_all_services()
        pending = [s for s in all_services if s[4] not in ("Completed", "Cancelled")]
        total_pages = max(1, (len(pending) + self._services_per_page - 1) // self._services_per_page)

        # Guard against stale page index after items are removed
        if self._services_page >= total_pages:
            self._services_page = max(0, total_pages - 1)

        start = self._services_page * self._services_per_page
        rows = pending[start:start + self._services_per_page]
        return rows, self._services_page, total_pages

    def mark_service_accepted(self, service_id):
        database.update_service_status(service_id, "Accepted")
        return True, "Service marked as accepted"

    def mark_service_complete(self, service_id):
        database.update_service_status(service_id, "Completed")
        return True, "Service marked as completed"

    def cancel_service(self, service_id):
        database.update_service_status(service_id, "Cancelled")
        return True, "Service cancelled"

    def next_services_page(self):
        _, _, total_pages = self.get_services_page_data()
        if self._services_page < total_pages - 1:
            self._services_page += 1
            return True
        return False

    def prev_services_page(self):
        if self._services_page > 0:
            self._services_page -= 1
            return True
        return False

    def reset_services_page(self):
        self._services_page = 0

    # ------------------------------------------------------------------ #
    #  HISTORY (Completed / Cancelled)
    # ------------------------------------------------------------------ #

    def get_history_page_data(self, from_str, to_str, status_filter=None):
        """
        Returns everything the View needs to render the history tab in one call:
        (rows_for_page, current_page, total_pages, grand_total, total_records)
        """
        all_history = database.get_completed_cancelled_services(status_filter, 99999, 0)
        filtered = [
            row for row in all_history
            if from_str <= str(row[4])[:10] <= to_str
        ]

        total_records = len(filtered)
        grand_total = sum(row[6] for row in filtered)
        total_pages = max(1, (total_records + self._history_per_page - 1) // self._history_per_page)

        if self._history_page >= total_pages:
            self._history_page = max(0, total_pages - 1)

        start = self._history_page * self._history_per_page
        rows = filtered[start:start + self._history_per_page]
        return rows, self._history_page, total_pages, grand_total, total_records

    def get_history_export_data(self, from_str, to_str, status_filter=None):
        """
        Returns (formatted_rows, headers, grand_total) ready for export_to_pdf.
        Data transformation lives here in the Controller, not in the View.
        """
        all_history = database.get_completed_cancelled_services(status_filter, 99999, 0)
        filtered = [
            row for row in all_history
            if from_str <= str(row[4])[:10] <= to_str
        ]
        grand_total = sum(row[6] for row in filtered)
        formatted = [
            [str(row[0] + 999), str(row[5]), row[1], row[2], row[7], f"₱{row[6]:,.2f}", str(row[4])]
            for row in filtered
        ]
        headers = ["ID", "Date Completed", "Customer", "Service", "Status", "Total", "Date Started"]
        return formatted, headers, grand_total

    def next_history_page(self, from_str, to_str, status_filter=None):
        _, _, total_pages, _, _ = self.get_history_page_data(from_str, to_str, status_filter)
        if self._history_page < total_pages - 1:
            self._history_page += 1
            return True
        return False

    def prev_history_page(self):
        if self._history_page > 0:
            self._history_page -= 1
            return True
        return False

    def reset_history_page(self):
        self._history_page = 0

    # ------------------------------------------------------------------ #
    #  SALES DATA
    # ------------------------------------------------------------------ #

    def get_sales_page_data(self, from_str, to_str, payment_method=None):
        """
        Returns everything the View needs to render the sales tab in one call:
        (rows_for_page, current_page, total_pages, grand_total, total_records)
        """
        all_sales = database.get_all_sales(payment_method)
        filtered = [
            row for row in all_sales
            if from_str <= str(row[1])[:10] <= to_str
        ]

        total_records = len(filtered)
        grand_total = sum(row[5] for row in filtered)
        total_pages = max(1, (total_records + self._sales_per_page - 1) // self._sales_per_page)

        if self._sales_page >= total_pages:
            self._sales_page = max(0, total_pages - 1)

        start = self._sales_page * self._sales_per_page
        rows = filtered[start:start + self._sales_per_page]
        return rows, self._sales_page, total_pages, grand_total, total_records

    def get_sales_export_data(self, from_str, to_str, payment_method=None):
        """
        Returns (formatted_rows, headers, grand_total) ready for export_to_pdf.
        Data transformation lives here in the Controller, not in the View.
        """
        all_sales = database.get_all_sales(payment_method)
        filtered = [
            row for row in all_sales
            if from_str <= str(row[1])[:10] <= to_str
        ]
        grand_total = sum(row[5] for row in filtered)
        formatted = [[row[0] + 999] + list(row[1:]) for row in filtered]
        headers = ["ID", "Date", "Customer", "Item", "Qty", "Total", "Payment", "Bank"]
        return formatted, headers, grand_total

    def next_sales_page(self, from_str, to_str, payment_method=None):
        _, _, total_pages, _, _ = self.get_sales_page_data(from_str, to_str, payment_method)
        if self._sales_page < total_pages - 1:
            self._sales_page += 1
            return True
        return False

    def prev_sales_page(self):
        if self._sales_page > 0:
            self._sales_page -= 1
            return True
        return False

    def reset_sales_page(self):
        self._sales_page = 0

    # ------------------------------------------------------------------ #
    #  PDF EXPORT  — business logic belongs in the Controller, not the View
    # ------------------------------------------------------------------ #

    def export_to_pdf(self, title, headers, data, filename, grand_total=None):
        """
        Generates a styled PDF from tabular data.
        Moved here from sales_mixin.py so the View stays presentation-only.
        """
        try:
            from PyQt6.QtGui import QTextDocument
            from PyQt6.QtPrintSupport import QPrinter

            date_str = datetime.now().strftime("%B %d, %Y | %I:%M %p")

            html = f"""
            <div style="font-family: 'Segoe UI', Helvetica, sans-serif; padding: 20px; color: #334155;">
                <div style="text-align: center; margin-bottom: 30px;">
                    <h1 style="color: #009688; margin: 0; font-size: 28px; font-weight: 800;">{title}</h1>
                    <p style="color: #64748b; margin-top: 5px; font-size: 12px;">Generated on: {date_str}</p>
                </div>
                <table width="100%" cellpadding="10" cellspacing="0"
                       style="border-collapse: collapse; border: 1px solid #e2e8f0;">
                    <thead>
                        <tr style="background-color: #f1f5f9; color: #1e293b;">
            """
            for h in headers:
                html += (
                    f"<th align='left' style='padding: 12px; font-weight: 700; "
                    f"border-bottom: 2px solid #e2e8f0; font-size: 12px; "
                    f"text-transform: uppercase;'>{h}</th>"
                )
            html += "</tr></thead><tbody>"

            for i, row in enumerate(data):
                bg = "#ffffff" if i % 2 == 0 else "#f8fafc"
                html += f"<tr style='background-color: {bg};'>"
                for v in row:
                    html += (
                        f"<td style='padding: 12px; border-bottom: 1px solid #f1f5f9; "
                        f"color: #334155; font-size: 13px;'>{str(v)}</td>"
                    )
                html += "</tr>"

            html += "</tbody></table>"

            if grand_total is not None and grand_total > 0:
                html += f"""
                <div style="margin-top: 20px; text-align: right; padding: 15px;
                            background-color: #f1f5f9; border-radius: 8px;">
                    <span style="font-size: 18px; font-weight: bold; color: #1e293b;">GRAND TOTAL: </span>
                    <span style="font-size: 24px; font-weight: 900; color: #009688;">₱{grand_total:,.2f}</span>
                </div>
                """
            html += "</div>"

            doc = QTextDocument()
            doc.setHtml(html)
            printer = QPrinter()
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(filename)
            doc.print(printer)
            return True, f"Exported to {filename}"
        except Exception as e:
            return False, str(e)

    # ------------------------------------------------------------------ #
    #  STATISTICS
    # ------------------------------------------------------------------ #

    def get_stats(self):
        return database.get_stats()

    def get_revenue_breakdown(self):
        sales_revenue = sum(row[5] for row in database.get_all_sales())
        services_revenue = sum(
            row[5] for row in self.get_all_services() if row[4] == "Completed"
        )
        return [("Product Sales", sales_revenue), ("Services", services_revenue)]

    def get_orders_breakdown(self):
        all_services = self.get_all_services()
        return [
            ("Product Sales",        len(database.get_all_sales())),
            ("Completed Services",   sum(1 for s in all_services if s[4] == "Completed")),
            ("Pending Services",     sum(1 for s in all_services if s[4] == "Pending")),
            ("Cancelled Services",   sum(1 for s in all_services if s[4] == "Cancelled")),
        ]

    def get_customer_activity(self):
        customers = {c[0]: {"orders": 0, "spent": 0} for c in self.get_all_customers()}
        for sale in database.get_all_sales():
            sale_id, date, cust, item, qty, total, payment, bank = sale
            if cust not in customers:
                customers[cust] = {"orders": 0, "spent": 0}
            customers[cust]["orders"] += 1
            customers[cust]["spent"] += total
        for service in self.get_all_services():
            sid, cust, svc_type, desc, status, price = service
            if status == "Completed":
                if cust not in customers:
                    customers[cust] = {"orders": 0, "spent": 0}
                customers[cust]["orders"] += 1
                customers[cust]["spent"] += price
        return customers