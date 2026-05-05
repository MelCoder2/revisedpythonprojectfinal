import database


class SalesModel:
    """Encapsulates all sales-related data access."""

    def checkout_cart(self, username, cart_items, payment_method,
                      bank_name=None, account_number=None):
        return database.checkout_cart(
            username, cart_items, payment_method, bank_name, account_number
        )

    def get_user_sales(self, username):
        return database.get_user_sales(username)

    def get_all(self, from_date=None, to_date=None):
        return database.get_all_sales(from_date, to_date)