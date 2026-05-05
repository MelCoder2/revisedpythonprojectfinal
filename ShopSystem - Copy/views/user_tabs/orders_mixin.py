# views/user_tabs/orders_mixin.py - PURE VIEW with correct layout
import qtawesome as qta
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox, QDateEdit,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView, QFrame
)
from PyQt6.QtCore import Qt, QDate


class OrdersMixin:
    """
    PURE VIEW - Handles the My Orders tab UI with filtering.
    Total on LEFT, pagination on RIGHT - exactly like manager.
    """

    def init_orders_tab(self):
        page, layout = self._make_page()

        # ===== FILTER BAR =====
        filter_bar = QHBoxLayout()
        filter_bar.setSpacing(8)

        # Payment filter (LEFT)
        filter_bar.addWidget(QLabel("Payment:",
                                    styleSheet="font-weight: bold; color: #334155; font-size: 13px; border: none;"))
        self.orders_payment = QComboBox()
        self.orders_payment.addItems(["All", "Cash on Pickup", "Bank Transfer"])
        self.orders_payment.setFixedHeight(38)
        self.orders_payment.setFixedWidth(140)
        self.orders_payment.setStyleSheet("""
            QComboBox { background: white; border: 1px solid #e2e8f0; border-radius: 6px;
                        padding: 6px 8px; font-size: 13px; color: #334155; }
            QComboBox:focus { border: 2px solid #009688; }
        """)
        filter_bar.addWidget(self.orders_payment)

        # From date
        filter_bar.addWidget(QLabel("From:",
                                    styleSheet="font-weight: bold; color: #334155; font-size: 13px; border: none;"))
        self.orders_from = QDateEdit()
        self.orders_from.setDate(QDate.currentDate().addMonths(-1))
        self.orders_from.setCalendarPopup(True)
        self.orders_from.setDisplayFormat("yyyy-MM-dd")
        self.orders_from.setFixedHeight(38)
        self.orders_from.setFixedWidth(120)
        self.orders_from.setStyleSheet("""
            QDateEdit { background: white; border: 1px solid #e2e8f0; border-radius: 6px;
                        padding: 6px 8px; color: #334155; font-size: 13px; }
            QDateEdit:focus { border: 2px solid #009688; }
        """)
        filter_bar.addWidget(self.orders_from)

        # To date
        filter_bar.addWidget(QLabel("To:",
                                    styleSheet="font-weight: bold; color: #334155; font-size: 13px; border: none;"))
        self.orders_to = QDateEdit()
        self.orders_to.setDate(QDate.currentDate())
        self.orders_to.setCalendarPopup(True)
        self.orders_to.setDisplayFormat("yyyy-MM-dd")
        self.orders_to.setFixedHeight(38)
        self.orders_to.setFixedWidth(120)
        self.orders_to.setStyleSheet("""
            QDateEdit { background: white; border: 1px solid #e2e8f0; border-radius: 6px;
                        padding: 6px 8px; color: #334155; font-size: 13px; }
            QDateEdit:focus { border: 2px solid #009688; }
        """)
        filter_bar.addWidget(self.orders_to)

        # Apply button
        btn_apply = QPushButton("  Apply Filter")
        btn_apply.setIcon(qta.icon('fa5s.search', color='white'))
        btn_apply.setFixedHeight(38)
        btn_apply.setFixedWidth(140)
        btn_apply.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_apply.setStyleSheet("""
            QPushButton { background: #009688; color: white; border-radius: 6px;
                          font-weight: bold; font-size: 13px; border: none; }
            QPushButton:hover { background: #00796b; }
        """)
        btn_apply.clicked.connect(self.apply_orders_filter)
        filter_bar.addWidget(btn_apply)

        # Reset button
        btn_clear = QPushButton("  Reset")
        btn_clear.setIcon(qta.icon('fa5s.undo-alt', color='#b91c1c'))
        btn_clear.setFixedHeight(38)
        btn_clear.setFixedWidth(100)
        btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_clear.setStyleSheet("""
            QPushButton { background: #fee2e2; border: 1px solid #fecaca; border-radius: 6px;
                          color: #b91c1c; font-weight: bold; font-size: 13px; }
            QPushButton:hover { background: #fca5a5; color: #7f1d1d; }
        """)
        btn_clear.clicked.connect(self.clear_orders_filter)
        filter_bar.addWidget(btn_clear)

        filter_bar.addStretch()
        layout.addLayout(filter_bar)

        # ===== ORDERS TABLE =====
        self.orders_table = QTableWidget(0, 5)
        self.orders_table.setHorizontalHeaderLabels(
            ["DATE", "PRODUCT", "QTY", "TOTAL", "PAYMENT"]
        )
        self.orders_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.orders_table.verticalHeader().setVisible(False)
        self.orders_table.setAlternatingRowColors(True)
        self.orders_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.orders_table.setShowGrid(False)
        self.orders_table.setFrameShape(QFrame.Shape.NoFrame)
        self.orders_table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.orders_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.orders_table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        self.orders_table.verticalHeader().setDefaultSectionSize(50)
        self.orders_table.setStyleSheet(self._TABLE_STYLE)
        layout.addWidget(self.orders_table, stretch=1)

        # ===== BOTTOM BAR =====
        btn_style = """
            QPushButton { background: white; border: 1px solid #cbd5e1; border-radius: 6px;
                          color: #475569; font-weight: bold; }
            QPushButton:hover { background: #f1f5f9; }
            QPushButton:disabled { background: #f8fafc; color: #cbd5e1; }
        """
        bottom_bar = QHBoxLayout()
        bottom_bar.setSpacing(10)

        self.orders_total_lbl = QLabel("Total: ₱0.00")
        self.orders_total_lbl.setStyleSheet(
            "font-size: 15px; font-weight: bold; color: #10b981; border: none; background: transparent;"
        )
        bottom_bar.addWidget(self.orders_total_lbl)

        self.orders_btn_prev = QPushButton("  Previous")
        self.orders_btn_prev.setIcon(qta.icon('fa5s.chevron-left', color='#475569'))
        self.orders_btn_prev.setFixedWidth(120)
        self.orders_btn_prev.setFixedHeight(40)
        self.orders_btn_prev.setStyleSheet(btn_style)
        self.orders_btn_prev.clicked.connect(self._orders_prev_page)
        bottom_bar.addWidget(self.orders_btn_prev)

        self.orders_lbl_page = QLabel("Page 1 of 1")
        self.orders_lbl_page.setStyleSheet(
            "font-weight: bold; color: #334155; border: none; background: transparent;"
        )
        bottom_bar.addWidget(self.orders_lbl_page)

        self.orders_btn_next = QPushButton("  Next")
        self.orders_btn_next.setIcon(qta.icon('fa5s.chevron-right', color='#475569'))
        self.orders_btn_next.setFixedWidth(120)
        self.orders_btn_next.setFixedHeight(40)
        self.orders_btn_next.setStyleSheet(btn_style)
        self.orders_btn_next.clicked.connect(self._orders_next_page)
        bottom_bar.addWidget(self.orders_btn_next)

        bottom_bar.addStretch()

        btn_refresh = QPushButton("  Refresh")
        btn_refresh.setIcon(qta.icon('fa5s.sync', color='white'))
        btn_refresh.setFixedWidth(120)
        btn_refresh.setFixedHeight(40)
        btn_refresh.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_refresh.setStyleSheet("""
            QPushButton { background: #009688; color: white; border-radius: 6px; font-weight: bold; }
            QPushButton:hover { background: #00796b; }
        """)
        btn_refresh.clicked.connect(self.refresh_orders)
        bottom_bar.addWidget(btn_refresh)

        layout.addLayout(bottom_bar)

        self.stack.addWidget(page)  # index 2
        self.refresh_orders()

    def apply_orders_filter(self):
        self.controller.orders_page = 0
        self.refresh_orders()

    def clear_orders_filter(self):
        self.orders_from.setDate(QDate.currentDate().addMonths(-1))
        self.orders_to.setDate(QDate.currentDate())
        self.orders_payment.setCurrentText("All")
        self.controller.orders_page = 0
        self.refresh_orders()

    def _orders_prev_page(self):
        if self.controller.orders_page > 0:
            self.controller.orders_page -= 1
            self.refresh_orders()

    def _orders_next_page(self):
        from_str = self.orders_from.date().toString("yyyy-MM-dd")
        to_str = self.orders_to.date().toString("yyyy-MM-dd")
        payment_filter = self.orders_payment.currentText()
        if self.controller.orders_page < self.controller.get_total_order_pages(from_str, to_str, payment_filter) - 1:
            self.controller.orders_page += 1
            self.refresh_orders()

    def refresh_orders(self):
        self.orders_table.setRowCount(0)

        from_str = self.orders_from.date().toString("yyyy-MM-dd")
        to_str = self.orders_to.date().toString("yyyy-MM-dd")
        payment_filter = self.orders_payment.currentText()

        total_amount = self.controller.get_orders_total(from_str, to_str, payment_filter)
        self.orders_total_lbl.setText(f"Total: ₱{total_amount:,.2f}")

        total_pages = self.controller.get_total_order_pages(from_str, to_str, payment_filter)
        current_page = self.controller.orders_page

        self.orders_lbl_page.setText(f"Page {current_page + 1} of {total_pages}")
        self.orders_btn_prev.setEnabled(current_page > 0)
        self.orders_btn_next.setEnabled(current_page < total_pages - 1)

        page_orders = self.controller.get_order_history_page(from_str, to_str, payment_filter)

        for row in page_orders:
            d, prod_name, qty, sub, payment = row
            r = self.orders_table.rowCount()
            self.orders_table.insertRow(r)
            self.orders_table.setRowHeight(r, 50)

            def make_item(val):
                i = QTableWidgetItem(str(val))
                i.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                return i

            self.orders_table.setItem(r, 0, make_item(str(d)))
            self.orders_table.setItem(r, 1, make_item(prod_name))
            self.orders_table.setItem(r, 2, make_item(str(qty)))
            self.orders_table.setItem(r, 3, make_item(f"₱{sub:,.2f}"))
            self.orders_table.setItem(r, 4, make_item(payment))