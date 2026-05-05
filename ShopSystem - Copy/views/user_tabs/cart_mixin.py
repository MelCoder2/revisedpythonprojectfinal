# views/user_tabs/cart_mixin.py - PURE VIEW
import qtawesome as qta
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QAbstractItemView, QSpinBox, QFrame
)
from PyQt6.QtCore import Qt, QDateTime


class CartMixin:
    """PURE VIEW - Handles My Cart tab UI. No business logic."""

    def init_cart_tab(self):
        page, layout = self._make_page()

        self.cart_table = QTableWidget(0, 5)
        self.cart_table.setHorizontalHeaderLabels(["PRODUCT", "PRICE", "QTY", "TOTAL", "ACTION"])
        header = self.cart_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.cart_table.setColumnWidth(4, 220)
        self.cart_table.verticalHeader().setVisible(False)
        self.cart_table.setAlternatingRowColors(True)
        self.cart_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.cart_table.setShowGrid(False)
        self.cart_table.setFrameShape(QFrame.Shape.NoFrame)
        self.cart_table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.cart_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.cart_table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        self.cart_table.verticalHeader().setDefaultSectionSize(50)
        self.cart_table.setStyleSheet("""
            QTableWidget { border: 1px solid #e2e8f0; border-radius: 8px; outline: none;
                           gridline-color: transparent; background-color: white; }
            QTableWidget::item { border: none; outline: none; padding: 8px; }
            QHeaderView::section { background-color: #f8fafc; padding: 12px; border: none;
                                   border-bottom: 2px solid #e2e8f0; font-weight: bold; color: #1e293b; }
        """)
        layout.addWidget(self.cart_table, stretch=1)

        bottom_box = QHBoxLayout()

        btn_clear = QPushButton("  Clear Cart")
        btn_clear.setIcon(qta.icon('fa5s.trash', color='#b91c1c'))
        btn_clear.setFixedWidth(150)
        btn_clear.setFixedHeight(45)
        btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_clear.setStyleSheet("""
            QPushButton { background-color: #fee2e2; color: #b91c1c; border: 1px solid #fecaca;
                          border-radius: 6px; font-weight: bold; }
            QPushButton:hover { background-color: #fca5a5; }
        """)
        btn_clear.clicked.connect(self.on_clear_cart_clicked)

        self.lbl_total = QLabel("Total: ₱0.00")
        self.lbl_total.setStyleSheet(
            "font-size: 26px; font-weight: 900; color: #1e293b; border: none;"
        )

        btn_checkout = QPushButton("  Checkout")
        btn_checkout.setIcon(qta.icon('fa5s.credit-card', color='white'))
        btn_checkout.setFixedWidth(150)
        btn_checkout.setFixedHeight(45)
        btn_checkout.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_checkout.setStyleSheet("""
            QPushButton { background: #009688; color: white; border: none;
                          border-radius: 6px; font-weight: bold; font-size: 15px; }
            QPushButton:hover { background: #00796b; }
        """)
        btn_checkout.clicked.connect(self.on_checkout_clicked)

        bottom_box.addWidget(btn_clear)
        bottom_box.addStretch()
        bottom_box.addWidget(self.lbl_total)
        bottom_box.addWidget(btn_checkout)
        layout.addLayout(bottom_box)
        self.stack.addWidget(page)  # index 1

    def on_checkout_clicked(self):
        from views.user_dialogs import PaymentDialog, ReceiptWindow
        if not self.controller.get_cart_items():
            QMessageBox.warning(self, "Empty Cart", "Your cart is empty")
            return
        total = self.controller.get_cart_total()
        self.payment_dlg = PaymentDialog(self, total)
        if self.payment_dlg.exec():
            payment_method, bank_name, account_number, cash_tendered, change = \
                self.payment_dlg.get_payment_info()
            success, msg, receipt_data = self.controller.process_checkout(
                payment_method, bank_name, account_number, cash_tendered, change
            )
            if success:
                receipt_text = self._build_receipt(receipt_data)
                self.receipt_dlg = ReceiptWindow(self, receipt_text)
                self.receipt_dlg.exec()
                self.refresh_cart()
                self.refresh_shop()
                self.refresh_orders()
            else:
                QMessageBox.critical(self, "Error", msg)

    def _build_receipt(self, d):
        # Builds the formatted receipt string from the data dict returned by
        # the controller. All presentation logic lives here in the View.
        timestamp = QDateTime.currentDateTime().toString("yyyy-MM-dd hh:mm AP")
        line = "-" * 32
        dbl_line = "=" * 32

        text = (
            f"{dbl_line}\n"
            f"       OFFICIAL RECEIPT\n"
            f"{dbl_line}\n"
            f"Date:     {timestamp}\n"
            f"Customer: {d['full_name']}\n"
            f"Payment:  {d['payment_method']}\n"
        )
        if d['payment_method'] == "Bank Transfer":
            text += f"Bank:     {d['bank_name']}\nAccount:  {d['account_number']}\n"

        text += (
            f"\n{line}\n"
            f"{'ITEM':<16} {'QTY':>4} {'PRICE':>5} {'TOTAL':>5}\n"
            f"{line}\n"
        )
        for item in d['items']:
            name = item['name'][:14] + ".." if len(item['name']) > 16 else item['name']
            text += (
                f"{name:<16} {item['qty']:>4} "
                f"{item['price']:>5.0f} {item['total']:>5.0f}\n"
            )

        grand_total_str = f"PHP {d['grand_total']:,.2f}"
        text += f"\n{line}\n"
        text += f"{'GRAND TOTAL:':<14} {grand_total_str:>16}\n"

        if d['payment_method'] == "Cash on Pickup" and d['cash_tendered'] is not None:
            cash_str = f"PHP {d['cash_tendered']:,.2f}"
            change_str = f"PHP {d['change']:,.2f}"
            text += (
                f"{'CASH TENDERED:':<14} {cash_str:>16}\n"
                f"{'CHANGE:':<14} {change_str:>16}\n"
            )

        text += f"{dbl_line}\n  THANK YOU FOR SHOPPING!\n{dbl_line}\n"
        return text

    def on_clear_cart_clicked(self):
        self.controller.clear_cart()
        self.refresh_cart()

    def remove_from_cart(self, code):
        self.controller.remove_from_cart(code)
        self.refresh_cart()

    def on_cart_qty_change(self, code, new_qty, max_stock):
        if new_qty <= 0:
            self.remove_from_cart(code)
            return
        success, msg = self.controller.update_cart_quantity(code, new_qty, max_stock)
        if success:
            self.refresh_cart()
        else:
            QMessageBox.warning(self, "Error", msg)

    def refresh_cart(self):
        for row in range(self.cart_table.rowCount()):
            for col in range(self.cart_table.columnCount()):
                self.cart_table.removeCellWidget(row, col)
        self.cart_table.setRowCount(0)

        # Get data FROM CONTROLLER
        cart_items = self.controller.get_cart_items()
        all_products = self.controller.get_all_products()
        stock_map = {p[1]: p[4] for p in all_products}

        for item in cart_items:
            r = self.cart_table.rowCount()
            self.cart_table.insertRow(r)
            self.cart_table.setRowHeight(r, 56)

            def make_item(val):
                i = QTableWidgetItem(str(val))
                i.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                return i

            max_stock = stock_map.get(item['code'], item['qty'])

            self.cart_table.setItem(r, 0, make_item(item['name']))
            self.cart_table.setItem(r, 1, make_item(f"₱{item['price']:,.2f}"))
            self.cart_table.setItem(r, 3, make_item(f"₱{item['total']:,.2f}"))

            spin = QSpinBox()
            spin.setMinimum(1)
            spin.setMaximum(max_stock)
            spin.blockSignals(True)
            spin.setValue(item['qty'])
            spin.blockSignals(False)
            spin.setFixedWidth(80)
            spin.setFixedHeight(36)
            spin.setAlignment(Qt.AlignmentFlag.AlignCenter)
            spin.valueChanged.connect(
                lambda val, c=item['code'], s=max_stock: self.on_cart_qty_change(c, val, s)
            )

            spin_w = QWidget()
            spin_w.setStyleSheet("background: transparent;")
            spin_l = QHBoxLayout(spin_w)
            spin_l.setContentsMargins(4, 0, 4, 0)
            spin_l.setAlignment(Qt.AlignmentFlag.AlignCenter)
            spin_l.addWidget(spin)
            self.cart_table.setCellWidget(r, 2, spin_w)

            btn_remove = QPushButton("  Remove")
            btn_remove.setIcon(qta.icon('fa5s.times', color='#b91c1c'))
            btn_remove.setFixedHeight(32)
            btn_remove.setFixedWidth(110)
            btn_remove.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_remove.setStyleSheet("""
                QPushButton { background: #fee2e2; color: #b91c1c; border: 1px solid #fecaca;
                              border-radius: 6px; font-weight: bold; font-size: 12px; }
                QPushButton:hover { background: #fca5a5; color: #7f1d1d; }
            """)
            btn_remove.clicked.connect(lambda _, c=item['code']: self.remove_from_cart(c))

            w = QWidget()
            w.setStyleSheet("background: transparent;")
            wl = QHBoxLayout(w)
            wl.setContentsMargins(4, 0, 4, 0)
            wl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            wl.addWidget(btn_remove)
            self.cart_table.setCellWidget(r, 4, w)

        # Get total FROM CONTROLLER
        self.lbl_total.setText(f"Total: ₱{self.controller.get_cart_total():,.2f}")