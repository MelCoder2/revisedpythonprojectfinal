# controllers/user_controller.py
import database


class UserController:

    def __init__(self, user_id, username, full_name):
        # Stores the logged-in user's identity and initializes an empty cart.
        # Also sets up pagination state for orders and bookings tabs.
        self.user_id = user_id
        self.username = username
        self.full_name = full_name
        self.cart = []
        self.orders_page = 0
        self.orders_per_page = 10
        self.bookings_page = 0
        self.bookings_per_page = 10

    # ------------------------------------------------------------------ #
    #  PRODUCT OPERATIONS
    # ------------------------------------------------------------------ #

    def get_all_products(self, category=None, search=None):
        # Retrieves all available products from the database, optionally
        # filtered by category or search keyword. Delegates to the Model.
        return database.get_products(category, search)

    def get_categories(self):
        # Fetches the list of all distinct product categories from the database.
        # Used to populate the category filter dropdown in the shop tab.
        return database.get_categories()

    # ------------------------------------------------------------------ #
    #  CART OPERATIONS
    # ------------------------------------------------------------------ #

    def add_to_cart(self, code, name, price, max_stock, qty):
        # Adds a product to the cart or increases its quantity if already present.
        # Validates against stock limits so the customer can't order more than available.
        # Returns a success/failure tuple with a message for the View to display.
        if qty <= 0:
            return False, "Invalid quantity"
        for item in self.cart:
            if item['code'] == code:
                if item['qty'] + qty > max_stock:
                    return False, f"Stock limit reached. You have {item['qty']} in cart."
                item['qty'] += qty
                item['total'] = item['qty'] * item['price']
                return True, f"Updated quantity to {item['qty']}"
        self.cart.append({
            "code": code, "name": name, "price": float(price),
            "qty": qty, "total": float(price) * qty
        })
        return True, f"Added {qty} x {name} to Cart"

    def update_cart_quantity(self, code, new_qty, max_stock):
        # Updates the quantity of an existing cart item.
        # If the new quantity is 0 or less, the item is removed entirely.
        # Prevents exceeding the available stock limit.
        if new_qty <= 0:
            return self.remove_from_cart(code)
        if new_qty > max_stock:
            return False, f"Cannot exceed stock limit of {max_stock}"
        for item in self.cart:
            if item['code'] == code:
                item['qty'] = new_qty
                item['total'] = item['qty'] * item['price']
                return True, "Quantity updated"
        return False, "Item not found in cart"

    def remove_from_cart(self, code):
        # Removes the item with the matching product code from the cart entirely.
        self.cart = [item for item in self.cart if item['code'] != code]
        return True, "Item removed"

    def get_cart_items(self):
        # Returns the current list of cart items so the View can display them.
        return self.cart

    def get_cart_total(self):
        # Calculates and returns the sum of all item totals in the cart.
        return sum(item['total'] for item in self.cart)

    def clear_cart(self):
        # Empties the cart completely. Called after a successful checkout
        # or if the customer manually clears their cart.
        self.cart = []
        return True, "Cart cleared"

    # ------------------------------------------------------------------ #
    #  CHECKOUT
    # ------------------------------------------------------------------ #

    def process_checkout(self, payment_method, bank_name=None, account_number=None,
                         cash_tendered=None, change=None):
        # Validates the cart and payment details, then submits the order to
        # the database via checkout_cart(). On success, returns a receipt_data
        # dict for the View to format. The View owns all receipt presentation.
        # Returns (success, message, receipt_data | None).
        if not self.cart:
            return False, "Cart is empty", None
        if payment_method == "Bank Transfer":
            if not bank_name or not account_number:
                return False, "Please provide bank details", None

        receipt_items = list(self.cart)
        grand_total = sum(i['total'] for i in receipt_items)

        result = database.checkout_cart(
            self.username, self.cart, payment_method, bank_name, account_number
        )

        if result == "Success":
            self.cart = []
            receipt_data = {
                "full_name": self.full_name,
                "payment_method": payment_method,
                "bank_name": bank_name,
                "account_number": account_number,
                "items": receipt_items,
                "grand_total": grand_total,
                "cash_tendered": cash_tendered,
                "change": change,
            }
            return True, "Checkout successful", receipt_data
        else:
            return False, f"Checkout Failed: {result}", None

    # ------------------------------------------------------------------ #
    #  ORDER HISTORY WITH FILTERS
    # ------------------------------------------------------------------ #

    def get_filtered_orders(self, from_str, to_str, payment_filter=None):
        # Fetches all orders for this customer from the database then filters
        # them by the given date range and optional payment method.
        # Both None and "All" are treated as no payment filter applied.
        all_orders = database.get_user_sales(self.username)
        filtered = []
        for order in all_orders:
            date, prod_name, qty, total, payment = order
            if from_str <= str(date)[:10] <= to_str:
                if payment_filter in (None, "All") or payment_filter == payment:
                    filtered.append(order)
        return filtered

    def get_order_history_page(self, from_str=None, to_str=None, payment_filter=None):
        # Returns the current page slice of filtered orders.
        # If no date range is provided, falls back to all orders unfiltered.
        # This is what the My Orders table displays.
        if from_str and to_str:
            orders = self.get_filtered_orders(from_str, to_str, payment_filter)
        else:
            orders = database.get_user_sales(self.username)
        start = self.orders_page * self.orders_per_page
        return orders[start:start + self.orders_per_page]

    def get_total_order_pages(self, from_str=None, to_str=None, payment_filter=None):
        # Calculates the total number of pages needed for the filtered order list.
        # If no filters are given, counts all orders for this customer.
        if from_str and to_str:
            total = len(self.get_filtered_orders(from_str, to_str, payment_filter))
        else:
            total = len(database.get_user_sales(self.username))
        return max(1, (total + self.orders_per_page - 1) // self.orders_per_page)

    def get_orders_total(self, from_str, to_str, payment_filter=None):
        # Sums the total column (order[3]) from the filtered orders.
        # Displayed in the total label at the bottom of the My Orders tab.
        filtered = self.get_filtered_orders(from_str, to_str, payment_filter)
        return sum(order[3] for order in filtered)

    def next_orders_page(self):
        # Advances orders pagination by one page if more pages exist.
        if self.orders_page < self.get_total_order_pages() - 1:
            self.orders_page += 1
            return True
        return False

    def prev_orders_page(self):
        # Goes back one page in orders pagination if not already on page 1.
        if self.orders_page > 0:
            self.orders_page -= 1
            return True
        return False

    # ------------------------------------------------------------------ #
    #  SERVICE BOOKING
    # ------------------------------------------------------------------ #

    def book_service(self, service_type, scheduled_date, description):
        # Looks up the price for the selected service type, builds the full
        # description with the scheduled date, and submits it to the database.
        # Returns a confirmation message with the service ID and estimated cost.
        try:
            service_prices = {
                "System Reformat": 500.00,
                "Deep Cleaning / Dust Removal": 350.00,
                "Hardware Installation": 300.00,
                "Troubleshooting / Diagnostics": 250.00,
                "Thermal Paste Repasting": 200.00,
                "Software Installation": 150.00,
                "Others (Custom Request)": 500.00,
            }
            price = service_prices.get(service_type, 0.00)
            full_desc = f"[Scheduled: {scheduled_date}] {description}"
            service_id = database.book_service(self.username, service_type, full_desc, price)
            if service_type == "Others (Custom Request)":
                return True, f"Service request submitted! (ID: {service_id})\nOur team will contact you with a quote."
            return True, f"Service booked for {scheduled_date}! (ID: {service_id})\nEstimated Cost: PHP {price:,.2f}"
        except Exception as e:
            return False, str(e)

    def get_my_bookings_page(self):
        # Fetches all service bookings for this customer from the database
        # and returns just the current page slice for display.
        all_bookings = database.get_user_services(self.username)
        start = self.bookings_page * self.bookings_per_page
        return all_bookings[start:start + self.bookings_per_page]

    def get_total_bookings_pages(self):
        # Counts all bookings for this customer and calculates total pages needed.
        total = len(database.get_user_services(self.username))
        return max(1, (total + self.bookings_per_page - 1) // self.bookings_per_page)

    def cancel_booking(self, service_id):
        # Updates the status of the given service booking to "Cancelled".
        # Called when the customer clicks Cancel on one of their bookings.
        database.update_service_status(service_id, "Cancelled")
        return True, "Booking cancelled"

    def next_bookings_page(self):
        # Advances bookings pagination by one page if more pages exist.
        if self.bookings_page < self.get_total_bookings_pages() - 1:
            self.bookings_page += 1
            return True
        return False

    def prev_bookings_page(self):
        # Goes back one page in bookings pagination if not already on page 1.
        if self.bookings_page > 0:
            self.bookings_page -= 1
            return True
        return False