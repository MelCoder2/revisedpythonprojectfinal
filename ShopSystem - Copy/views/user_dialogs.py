from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QComboBox, QMessageBox, QTextEdit, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


# ================================================================= #
#  BANK DETAILS DIALOG
# ================================================================= #

class BankDetailsDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Bank Transfer Details")
        self.setFixedSize(500, 450)
        self.setModal(True)
        self.setWindowFlags(self.windowFlags() | Qt.WindowType.WindowStaysOnTopHint)
        self.setStyleSheet("""
            QDialog { background-color: #f8fafc; }
            QLabel  { background: transparent; border: none; }
            QLineEdit { background: transparent; border: none; }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("Enter Bank Transfer Details")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #0f172a;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)

        form_container = QFrame()
        form_container.setStyleSheet("""
            QFrame  { background: white; border: 1px solid #e2e8f0; border-radius: 12px; }
            QLabel  { background: transparent; border: none; }
        """)
        form_layout = QVBoxLayout(form_container)
        form_layout.setSpacing(8)
        form_layout.setContentsMargins(25, 25, 25, 25)

        _lbl = "font-weight: 700; color: #1e293b; font-size: 14px; background: transparent; border: none;"
        form_layout.addWidget(QLabel("Bank Name:", styleSheet=_lbl))

        self.bank_name = QComboBox()
        self.bank_name.addItems([
            "BDO (Banco de Oro)",
            "BPI (Bank of the Philippine Islands)",
            "Metrobank",
        ])
        self.bank_name.setFixedHeight(48)
        self.bank_name.setStyleSheet("""
            QComboBox { background: #ffffff; border: 2px solid #cbd5e1; border-radius: 6px;
                        padding: 12px; padding-right: 30px; color: #334155; font-size: 14px; }
            QComboBox:focus { border: 2px solid #009688; }
            QComboBox:hover { border: 2px solid #94a3b8; }
            QComboBox::drop-down { border: none; padding-right: 10px; }
            QComboBox QAbstractItemView { background: white; border: 1px solid #cbd5e1;
                border-radius: 6px; selection-background-color: #009688;
                selection-color: white; padding: 4px; font-size: 14px; color: #334155; }
        """)
        form_layout.addWidget(self.bank_name)
        form_layout.addSpacing(20)

        form_layout.addWidget(QLabel("Account Number:", styleSheet=_lbl))

        self.account_num = QLineEdit()
        self.account_num.setPlaceholderText("Your account number")
        self.account_num.setFixedHeight(48)
        self.account_num.setStyleSheet("""
            QLineEdit { background: #ffffff; border: 2px solid #cbd5e1; border-radius: 6px;
                        padding: 12px; color: #334155; font-size: 14px; }
            QLineEdit:focus { border: 2px solid #009688; background: #ffffff; }
        """)
        form_layout.addWidget(self.account_num)
        main_layout.addWidget(form_container)
        main_layout.addStretch()

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)

        btn_cancel = QPushButton("Cancel")
        btn_cancel.setFixedHeight(48)
        btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_cancel.setStyleSheet("""
            QPushButton { background: white; border: 1px solid #cbd5e1; color: #475569;
                          border-radius: 6px; font-weight: bold; font-size: 14px; }
            QPushButton:hover { background: #f1f5f9; }
        """)
        btn_cancel.clicked.connect(self.reject)

        btn_submit = QPushButton("Submit")
        btn_submit.setFixedHeight(48)
        btn_submit.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_submit.setStyleSheet("""
            QPushButton { background: #009688; color: white; border: none;
                          border-radius: 6px; font-weight: bold; font-size: 14px; }
            QPushButton:hover { background: #00796b; }
        """)
        btn_submit.clicked.connect(self.accept)
        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_submit)
        main_layout.addLayout(btn_layout)

    def get_bank_details(self):
        return self.bank_name.currentText(), self.account_num.text()


# ================================================================= #
#  PAYMENT DIALOG
# ================================================================= #

class PaymentDialog(QDialog):
    def __init__(self, parent, total_amount):
        super().__init__(parent)
        self.setWindowTitle("Payment Method")
        self.setFixedSize(520, 460)
        self.setModal(True)
        self.setWindowFlags(self.windowFlags() | Qt.WindowType.WindowStaysOnTopHint)
        self.setStyleSheet("QDialog { background-color: #f8fafc; }")

        self.total_amount     = total_amount
        self.bank_name_val    = None
        self.account_num_val  = None
        self._resolved_method = None
        self._resolved_cash   = 0.0
        self._resolved_change = 0.0

        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(16)
        main_layout.setContentsMargins(35, 28, 35, 28)

        lbl_title = QLabel("Select Payment Method")
        lbl_title.setStyleSheet(
            "font-size: 22px; font-weight: bold; color: #0f172a; background: transparent; border: none;"
        )
        lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(lbl_title)

        lbl_total = QLabel(f"Total Amount: ₱{total_amount:,.2f}")
        lbl_total.setStyleSheet(
            "font-size: 18px; color: #009688; font-weight: bold; background: transparent; border: none;"
        )
        lbl_total.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(lbl_total)

        # ── Radio buttons ─────────────────────────────────────────────
        from PyQt6.QtWidgets import QRadioButton, QButtonGroup
        options_container = QFrame()
        options_container.setStyleSheet(
            "QFrame { background: white; border: 1px solid #e2e8f0; border-radius: 12px; }"
        )
        options_layout = QVBoxLayout(options_container)
        options_layout.setContentsMargins(30, 18, 30, 18)
        options_layout.setSpacing(12)

        self.btn_group = QButtonGroup(self)
        rb_style = """
            QRadioButton { font-size: 15px; font-weight: 600; color: #334155;
                           spacing: 10px; background: transparent; border: none; }
            QRadioButton::indicator { width: 18px; height: 18px; }
        """
        self.rb_cash = QRadioButton("💵  Cash on Pickup")
        self.rb_cash.setStyleSheet(rb_style)
        self.rb_cash.setChecked(True)
        self.btn_group.addButton(self.rb_cash)
        options_layout.addWidget(self.rb_cash)

        self.rb_bank = QRadioButton("🏦  Bank Transfer")
        self.rb_bank.setStyleSheet(rb_style)
        self.btn_group.addButton(self.rb_bank)
        options_layout.addWidget(self.rb_bank)
        main_layout.addWidget(options_container)

        # ── Cash input section ────────────────────────────────────────
        self.cash_section = QFrame()
        self.cash_section.setStyleSheet(
            "QFrame { background: white; border: 1px solid #e2e8f0; border-radius: 12px; }"
        )
        cash_layout = QVBoxLayout(self.cash_section)
        cash_layout.setContentsMargins(28, 16, 28, 16)
        cash_layout.setSpacing(8)

        cash_layout.addWidget(QLabel(
            "💰  Cash Tendered:",
            styleSheet="font-size: 14px; font-weight: bold; color: #334155; background: transparent; border: none;"
        ))

        self.tendered_input = QLineEdit()
        self.tendered_input.setPlaceholderText(f"e.g. {int(total_amount) + 100}")
        self.tendered_input.setFixedHeight(44)
        self.tendered_input.setStyleSheet(
            "QLineEdit { background: white; border: 2px solid #cbd5e1; border-radius: 6px; "
            "padding: 10px; color: #334155; font-size: 15px; font-weight: bold; } "
            "QLineEdit:focus { border: 2px solid #009688; }"
        )
        cash_layout.addWidget(self.tendered_input)

        self.change_lbl = QLabel(f"Min: ₱{total_amount:,.2f}")
        self.change_lbl.setStyleSheet(
            "font-size: 14px; color: #64748b; background: transparent; border: none;"
        )
        cash_layout.addWidget(self.change_lbl)
        main_layout.addWidget(self.cash_section)

        self.rb_cash.toggled.connect(lambda checked: self.cash_section.setVisible(checked))

        # ── Buttons ───────────────────────────────────────────────────
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)

        btn_cancel = QPushButton("Cancel")
        btn_cancel.setFixedHeight(46)
        btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_cancel.setStyleSheet(
            "QPushButton { background: white; border: 1px solid #cbd5e1; color: #475569; "
            "border-radius: 6px; font-weight: bold; font-size: 14px; } "
            "QPushButton:hover { background: #f1f5f9; }"
        )
        btn_cancel.clicked.connect(self.reject)

        self.btn_confirm = QPushButton("Confirm Payment")
        self.btn_confirm.setFixedHeight(46)
        self.btn_confirm.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_confirm.setStyleSheet(
            "QPushButton { background: #009688; color: white; border: none; "
            "border-radius: 6px; font-weight: bold; font-size: 14px; } "
            "QPushButton:hover { background: #00796b; }"
        )
        self.btn_confirm.clicked.connect(self.on_confirm_clicked)
        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(self.btn_confirm)
        main_layout.addLayout(btn_layout)

    def on_confirm_clicked(self):
        if self.rb_cash.isChecked():
            raw = self.tendered_input.text().replace(",", "").strip()
            if not raw:
                QMessageBox.warning(self, "Missing Amount", "Please enter the cash tendered amount.")
                return
            try:
                tendered = float(raw)
            except ValueError:
                QMessageBox.warning(self, "Invalid Amount", "Please enter a valid number.")
                return
            if tendered < self.total_amount:
                QMessageBox.warning(
                    self, "Insufficient",
                    f"₱{tendered:,.2f} is less than the total ₱{self.total_amount:,.2f}."
                )
                return
            self._resolved_method = "Cash on Pickup"
            self._resolved_cash   = tendered
            self._resolved_change = tendered - self.total_amount
            self.accept()
        else:
            dlg = BankDetailsDialog(self)
            if dlg.exec():
                self.bank_name_val, self.account_num_val = dlg.get_bank_details()
                if not self.bank_name_val or not self.account_num_val:
                    QMessageBox.warning(self, "Missing Info",
                                        "Please enter both bank name and account number.")
                    return
                self._resolved_method = "Bank Transfer"
                self.accept()

    def get_payment_info(self):
        if self._resolved_method == "Cash on Pickup":
            return "Cash on Pickup", None, None, self._resolved_cash, self._resolved_change
        return "Bank Transfer", self.bank_name_val, self.account_num_val, None, None


# ================================================================= #
#  RECEIPT WINDOW
# ================================================================= #

class ReceiptWindow(QDialog):
    def __init__(self, parent, receipt_text):
        super().__init__(parent)
        self.setWindowTitle("Official Receipt")
        self.setFixedSize(450, 650)
        self.setStyleSheet("QDialog { background-color: #f8fafc; }")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        lbl = QLabel("✅ Transaction Complete")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setStyleSheet(
            "QLabel { color: #059669; font-size: 20px; font-weight: bold; "
            "background: transparent; border: none; }"
        )
        layout.addWidget(lbl)

        self.text_area = QTextEdit()
        self.text_area.setReadOnly(True)
        self.text_area.setText(receipt_text)
        font = QFont("Courier New", 10)
        font.setStyleHint(QFont.StyleHint.Monospace)
        self.text_area.setFont(font)
        self.text_area.setStyleSheet("""
            QTextEdit { background-color: white; border: 1px solid #cbd5e1;
                        border-radius: 8px; padding: 15px; color: #334155; }
        """)
        layout.addWidget(self.text_area)

        btn_close = QPushButton("Close")
        btn_close.setFixedHeight(48)
        btn_close.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_close.setStyleSheet("""
            QPushButton { background-color: #009688; color: white; border-radius: 6px;
                          font-weight: bold; border: none; font-size: 14px; }
            QPushButton:hover { background-color: #00796b; }
        """)
        btn_close.clicked.connect(self.accept)
        layout.addWidget(btn_close)