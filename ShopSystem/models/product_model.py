import database


class ProductModel:
    """Encapsulates all product-related data access."""

    def get_all(self, category=None, search=None):
        return database.get_products(category, search)

    def get_all_codes(self):
        return database.get_all_codes()

    def get_categories(self):
        return database.get_categories()

    def add(self, code, name, price, stock, category, details):
        database.add_product(code, name, float(price), int(stock), category, details)

    def restock(self, product_id, quantity):
        database.restock_product(product_id, quantity)

    def delete(self, product_id):
        database.delete_product(product_id)