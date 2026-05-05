import math
from models.product_model import ProductModel
from models.sales_model import SalesModel
from models.service_model import ServiceModel

PAGE_SIZE = 10


class UserController:
    """
    Business logic layer for the customer window.
    Owns cart state (in-memory).
    Talks exclusively to Models — never to database directly.
    """

    def __init__(self, user_id, username, full_name):
        self.user_id   = user_id
        self.username  = username
        self.full_name = full_name

        # Models — the ONLY things allowed to touch the database
        self._products = ProductModel()
        self._sales    = SalesModel()
        self._services = ServiceModel()

        # In-memory cart: { code: {name, price, qty} }
        self._cart: dict = {}

        # Pagination state
        self.orders_page   = 0
        self.bookings_page = 0

    # ------------------------------------------------------------------ #
    #  SHOP
    # ------------------------------------------------------------------ #

    def get_all_products(self, category=None, search=None):
        return self._products.get_all(category, search)

    def get_categories(self):
        return self._products.get_categories()

    # ------------------------------------------------------------------ #
    #  CART  (pure in-memory — no DB access needed)
    # ------------------------------------------------------------------ #

    def add_to_cart(self, code, name, price, max_stock, qty) -> tuple[bool, str]:
        if qty <= 0:
            return False, "Quantity must be at least 1."
        in_cart = self._cart.get(code, {}).get("qty", 0)
        if in_cart + qty > max_stock:
            return False, f"Only {max_stock} units available (you already have {in_cart} in cart)."
        if code in self._cart:
            self._cart[code]["qty"] += qty
        else:
            self._cart[code] = {"name": name, "price": price, "qty": qty}
        return True, f"{qty}× {name} added to cart."

    def remove_from_cart(self, code):
        self._cart.pop(code, None)

    def clear_cart(self):
        self._cart.clear()

    def update_cart_quantity(self, code, new_qty, max_stock) -> tuple[bool, str]:
        if new_qty > max_stock:
            return False, f"Only {max_stock} units in stock."
        if code in self._cart:
            self._cart[code]["qty"] = new_qty
        return True, "Quantity updated."

    def get_cart_items(self) -> list[dict]:
        """Returns a list of dicts the View can render directly."""
        return [
            {
                "code":  code,
                "name":  item["name"],
                "price": item["price"],
                "qty":   item["qty"],
                "total": item["price"] * item["qty"],
            }
            for code, item in self._cart.items()
        ]

    def get_cart_total(self) -> float:
        return sum(i["price"] * i["qty"] for i in self._cart.values())

    # ------------------------------------------------------------------ #
    #  CHECKOUT
    # ------------------------------------------------------------------ #

    def process_checkout(self, payment_method, bank_name, account_number,
                         cash_tendered, change) -> tuple[bool, str, dict]:
        """
        Validates, calls the SalesModel, and returns receipt data.
        Returns (success, message, receipt_data_dict).
        """
        items = self.get_cart_items()
        if not items:
            return False, "Cart is empty.", {}

        result = self._sales.checkout_cart(
            self.username, items, payment_method, bank_name, account_number
        )
        if result != "Success":
            return False, result, {}

        receipt_data = {
            "full_name":      self.full_name,
            "payment_method": payment_method,
            "bank_name":      bank_name,
            "account_number": account_number,
            "items":          items,
            "grand_total":    self.get_cart_total(),
            "cash_tendered":  cash_tendered,
            "change":         change,
        }
        self.clear_cart()
        return True, "Checkout successful.", receipt_data

    # ------------------------------------------------------------------ #
    #  ORDER HISTORY  (paginated + filtered)
    # ------------------------------------------------------------------ #

    def _get_filtered_orders(self, from_date, to_date, payment_filter):
        """Pull from model and apply date/payment filters."""
        all_orders = self._sales.get_user_sales(self.username)
        result = []
        for row in all_orders:
            sale_date, prod_name, qty, subtotal, method = row
            date_str = str(sale_date)[:10]
            if date_str < from_date or date_str > to_date:
                continue
            if payment_filter != "All" and method != payment_filter:
                continue
            result.append(row)
        return result

    def get_order_history_page(self, from_date, to_date, payment_filter) -> list:
        rows  = self._get_filtered_orders(from_date, to_date, payment_filter)
        start = self.orders_page * PAGE_SIZE
        return rows[start:start + PAGE_SIZE]

    def get_total_order_pages(self, from_date, to_date, payment_filter) -> int:
        rows = self._get_filtered_orders(from_date, to_date, payment_filter)
        return max(1, math.ceil(len(rows) / PAGE_SIZE))

    def get_orders_total(self, from_date, to_date, payment_filter) -> float:
        rows = self._get_filtered_orders(from_date, to_date, payment_filter)
        return sum(row[3] for row in rows)

    # ------------------------------------------------------------------ #
    #  BOOKINGS
    # ------------------------------------------------------------------ #

    def book_service(self, service_type, pref_date, description) -> tuple[bool, str]:
        if not description.strip():
            return False, "Please describe the issue."
        full_desc = f"{description}\n[Scheduled: {pref_date}]"
        try:
            self._services.book(self.username, service_type, full_desc, price=0.0)
            return True, "Your appointment has been submitted. We'll confirm shortly."
        except Exception as e:
            return False, str(e)

    def cancel_booking(self, service_id):
        self._services.update_status(service_id, "Cancelled")

    def _get_user_bookings(self) -> list:
        return self._services.get_user_services(self.username)

    def get_my_bookings_page(self) -> list:
        rows  = self._get_user_bookings()
        start = self.bookings_page * PAGE_SIZE
        return rows[start:start + PAGE_SIZE]

    def get_total_bookings_pages(self) -> int:
        return max(1, math.ceil(len(self._get_user_bookings()) / PAGE_SIZE))

    def prev_bookings_page(self) -> bool:
        if self.bookings_page > 0:
            self.bookings_page -= 1
            return True
        return False

    def next_bookings_page(self) -> bool:
        if self.bookings_page < self.get_total_bookings_pages() - 1:
            self.bookings_page += 1
            return True
        return False