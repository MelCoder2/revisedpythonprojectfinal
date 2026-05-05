import database


class UserModel:
    """Encapsulates all user/customer-related data access."""

    def get_all_customers(self):
        return database.get_all_customers()