# controllers/login_controller.py
import re
import database


class LoginController:

    def __init__(self):
        pass

    def initialize(self):
        database.initialize_db()

    def validate_username(self, username):
        if not username:
            return False, "Username is required"
        if len(username) < 3:
            return False, "Username must be at least 3 characters long"
        if len(username) > 20:
            return False, "Username must not exceed 20 characters"
        if not username[0].isalpha():
            return False, "Username must start with a letter"
        if not re.match(r'^[a-zA-Z][a-zA-Z0-9_]*$', username):
            return False, "Username can only contain letters, numbers, and underscores"
        return True, "Valid"

    def validate_password(self, password):
        if not password:
            return False, "Password is required"
        if len(password) < 8:
            return False, "Password must be at least 8 characters long"
        if not re.search(r'[A-Z]', password):
            return False, "Password must contain at least one uppercase letter"
        if not re.search(r'[a-z]', password):
            return False, "Password must contain at least one lowercase letter"
        if not re.search(r'[0-9]', password):
            return False, "Password must contain at least one number"
        return True, "Valid"

    def validate_email(self, email):
        if not email:
            return False, "Email is required"
        if '@gmail.com' not in email.lower():
            return False, "Email must be a Gmail address (@gmail.com)"
        if not re.match(r'^[a-zA-Z0-9._%+-]+@gmail\.com$', email, re.IGNORECASE):
            return False, "Invalid email format (example: user@gmail.com)"
        return True, "Valid"

    def validate_phone(self, phone):
        if not phone:
            return False, "Phone number is required"
        phone_clean = phone.replace(" ", "").replace("-", "")
        if not phone_clean.isdigit():
            return False, "Phone number must contain only numbers"
        if len(phone_clean) != 11:
            return False, "Phone number must be exactly 11 digits"
        if not phone_clean.startswith('09'):
            return False, "Philippine mobile number must start with 09"
        return True, "Valid"

    def validate_full_name(self, full_name):
        if not full_name:
            return False, "Full name is required"
        if len(full_name.strip()) < 2:
            return False, "Full name must be at least 2 characters long"
        if not re.match(r"^[a-zA-Z\s\-'\.]+$", full_name):
            return False, "Full name can only contain letters, spaces, hyphens, and apostrophes"
        return True, "Valid"

    def handle_login(self, username, password):
        if not username or not password:
            return False, None
        user_data = database.check_login(username, password)
        return (True, user_data) if user_data else (False, None)

    def handle_register(self, username, password, full_name, email, phone):
        for validate, value in [
            (self.validate_username, username),
            (self.validate_password, password),
            (self.validate_full_name, full_name),
            (self.validate_email, email),
            (self.validate_phone, phone),
        ]:
            valid, msg = validate(value)
            if not valid:
                return False, msg
        return database.register_user(username, password, full_name, email, phone)