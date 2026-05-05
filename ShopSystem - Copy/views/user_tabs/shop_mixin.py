# views/user_tabs/shop_mixin.py
import qtawesome as qta
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QAbstractItemView, QFrame, QLineEdit, QComboBox, QSpinBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont


class ShopMixin:
    """PURE VIEW - Handles Shop Products tab UI. No business logic."""

    def init_shop_tab(self):
        page, layout = self._make_page()

        # Filter bar
        filter_bar = QHBoxLayout()
        filter_bar.setSpacing(15)
        filter_bar.addWidget(QLabel("Filter:",
                                    styleSheet="font-weight: bold; color: #334155; font-size: 14px; border: none;"))

        self.shop_cat_filter = QComboBox()
        self.shop_cat_filter.addItem("All Categories")
        self.shop_cat_filter.setFixedHeight(45)
        self.shop_cat_filter.setStyleSheet("""
            QComboBox { background: white; border: 1px solid #e2e8f0; border-radius: 6px;
                        padding: 10px; padding-right: 30px; min-width: 180px;
                        font-size: 14px; color: #334155; }
            QComboBox:focus { border: 2px solid #009688; }
        """)
        self.shop_cat_filter.currentTextChanged.connect(self.refresh_shop)
        filter_bar.addWidget(self.shop_cat_filter)

        # Search bar left untouched (emoji placeholder preserved)
        self.shop_search = QLineEdit()
        self.shop_search.setPlaceholderText("🔍 Search products...")
        self.shop_search.setFixedWidth(350)
        self.shop_search.setFixedHeight(45)
        self.shop_search.setStyleSheet("""
            QLineEdit { background: white; border: 1px solid #e2e8f0; border-radius: 6px;
                        padding: 10px; font-size: 14px; }
            QLineEdit:focus { border: 2px solid #009688; }
        """)
        self.shop_search.textChanged.connect(self.refresh_shop)
        filter_bar.addWidget(self.shop_search)
        filter_bar.addStretch()
        layout.addLayout(filter_bar)

        # Products table
        self.shop_table = QTableWidget(0, 6)
        self.shop_table.setHorizontalHeaderLabels(["CODE", "NAME", "PRICE", "STOCK", "CATEGORY", "QTY"])
        header = self.shop_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        self.shop_table.setColumnWidth(5, 200)
        self.shop_table.setAlternatingRowColors(True)
        self.shop_table.verticalHeader().setVisible(False)
        self.shop_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.shop_table.setShowGrid(False)
        self.shop_table.setFrameShape(QFrame.Shape.NoFrame)
        self.shop_table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.shop_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.shop_table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        self.shop_table.verticalHeader().setDefaultSectionSize(60)
        self.shop_table.setStyleSheet(self._TABLE_STYLE)
        layout.addWidget(self.shop_table, stretch=1)

        # Refresh button
        btn_refresh = QPushButton("  Refresh")
        btn_refresh.setIcon(qta.icon('fa5s.sync', color='#475569'))
        btn_refresh.setFixedWidth(150)
        btn_refresh.setFixedHeight(40)
        btn_refresh.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_refresh.setStyleSheet("""
            QPushButton { background: white; border: 1px solid #cbd5e1; border-radius: 6px;
                          color: #475569; font-weight: bold; }
            QPushButton:hover { background: #f1f5f9; }
        """)
        btn_refresh.clicked.connect(self.refresh_shop)
        bl = QHBoxLayout()
        bl.addStretch()
        bl.addWidget(btn_refresh)
        layout.addLayout(bl)

        self.stack.addWidget(page)  # index 0
        self.refresh_shop()

    def refresh_shop(self):
        """Refresh shop with data from controller"""
        try:
            self.shop_table.setRowCount(0)

            # Get categories FROM CONTROLLER
            categories = self.controller.get_categories()
            current = self.shop_cat_filter.currentText()
            self.shop_cat_filter.blockSignals(True)
            self.shop_cat_filter.clear()
            self.shop_cat_filter.addItem("All Categories")
            self.shop_cat_filter.addItems(categories)
            if current in categories or current == "All Categories":
                self.shop_cat_filter.setCurrentText(current)
            self.shop_cat_filter.blockSignals(False)

            # Get products FROM CONTROLLER
            category = (
                None if self.shop_cat_filter.currentText() == "All Categories"
                else self.shop_cat_filter.currentText()
            )
            search = self.shop_search.text() if self.shop_search.text() else None
            products = self.controller.get_all_products(category, search)

            # Display products
            for row_data in products:
                pid, code, name, price, stock, cat, details = row_data
                r = self.shop_table.rowCount()
                self.shop_table.insertRow(r)
                self.shop_table.setRowHeight(r, 60)

                def make_item(val):
                    i = QTableWidgetItem(str(val))
                    i.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    return i

                self.shop_table.setItem(r, 0, make_item(code))
                self.shop_table.setItem(r, 1, make_item(name))
                self.shop_table.setItem(r, 2, make_item(f"₱{price:,.2f}"))

                # Stock display
                s_text = f"{stock} available" if stock > 0 else "OUT OF STOCK"
                s_color = QColor("#10b981") if stock > 0 else QColor("#ef4444")
                s_item = QTableWidgetItem(s_text)
                s_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                s_item.setForeground(s_color)
                s_item.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                self.shop_table.setItem(r, 3, s_item)
                self.shop_table.setItem(r, 4, make_item(cat))

                # Quantity selector
                if stock > 0:
                    qty_widget = QWidget()
                    qty_widget.setStyleSheet("background: transparent;")
                    qty_layout = QHBoxLayout(qty_widget)
                    qty_layout.setContentsMargins(5, 3, 5, 3)
                    qty_layout.setSpacing(8)
                    qty_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

                    spin = QSpinBox()
                    spin.setRange(0, stock)
                    spin.setValue(0)
                    spin.setFixedWidth(60)
                    spin.setFixedHeight(34)
                    spin.setStyleSheet("""
                        QSpinBox { background: white; border: 1px solid #cbd5e1; border-radius: 5px;
                                   padding: 4px; color: #334155; font-weight: bold; font-size: 13px; }
                        QSpinBox:focus { border: 2px solid #009688; }
                    """)

                    btn_add = QPushButton("  Add to Cart")
                    btn_add.setIcon(qta.icon('fa5s.cart-plus', color='white'))
                    btn_add.setFixedWidth(120)
                    btn_add.setFixedHeight(34)
                    btn_add.setCursor(Qt.CursorShape.PointingHandCursor)
                    btn_add.setStyleSheet("""
                        QPushButton { background: #009688; color: white; border: none; border-radius: 5px;
                                      font-weight: 700; font-size: 11px; padding: 4px 6px; }
                        QPushButton:hover { background: #00796b; }
                    """)
                    btn_add.clicked.connect(
                        lambda _, c=code, n=name, p=price, s=stock, sp=spin:
                        self.add_to_cart_inline(c, n, p, s, sp)
                    )
                    qty_layout.addWidget(spin)
                    qty_layout.addWidget(btn_add)
                    self.shop_table.setCellWidget(r, 5, qty_widget)
                else:
                    label = QLabel("—")
                    label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    label.setStyleSheet("color: #94a3b8; background: transparent; border: none;")
                    self.shop_table.setCellWidget(r, 5, label)

        except Exception as e:
            print(f"Error in refresh_shop: {e}")

    def add_to_cart_inline(self, code, name, price, max_stock, spinner):
        """Add item to cart - delegates to controller"""
        qty = spinner.value()
        if qty <= 0:
            QMessageBox.warning(self, "Invalid", "Please select a quantity")
            return
        # Delegate to controller
        success, msg = self.controller.add_to_cart(code, name, price, max_stock, qty)
        if success:
            spinner.setValue(0)
            self.refresh_cart()
            QMessageBox.information(self, "Cart", msg)
        else:
            QMessageBox.warning(self, "Error", msg)