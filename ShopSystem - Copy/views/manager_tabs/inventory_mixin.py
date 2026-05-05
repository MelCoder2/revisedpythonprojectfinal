# views/manager_tabs/inventory_mixin.py - PURE VIEW
# The View ONLY renders data the Controller gives it.
# It NEVER reads or writes Controller internal state directly.

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QFrame, QLineEdit, QGridLayout, QAbstractItemView, QComboBox, QSpinBox
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QColor, QFont
import qtawesome as qta


class InventoryMixin:
    """PURE VIEW - Handles Inventory tab UI. No business logic."""

    def init_inventory_tab(self):
        page, l = self._make_page()

        c = QFrame()
        c.setStyleSheet("QFrame { background: white; border: 1px solid #cbd5e1; border-radius: 12px; }")
        cl = QVBoxLayout(c)
        cl.setContentsMargins(20, 20, 20, 20)

        g = QGridLayout()
        g.setVerticalSpacing(15)
        g.setHorizontalSpacing(20)

        self.ic = QLineEdit()
        self.ic.setPlaceholderText("Auto")
        self.ic.setReadOnly(True)
        self.ic.setStyleSheet("""
            QLineEdit { background-color: #e0f2f1; color: #00796b; border: 0px;
                        border-radius: 6px; padding: 10px; font-weight: bold; font-size: 14px; }
        """)

        self.inm = QLineEdit(placeholderText="Name")
        self.ip = QLineEdit(placeholderText="0.00")

        self.is_ = QSpinBox()
        self.is_.setMinimum(1)
        self.is_.setMaximum(10000)
        self.is_.setValue(1)
        self.is_.setButtonSymbols(QSpinBox.ButtonSymbols.UpDownArrows)
        self.is_.setStyleSheet("""
            QSpinBox { background-color: white; border: 1px solid #e2e8f0; border-radius: 6px;
                       padding-left: 10px; color: #334155; font-size: 14px; }
            QSpinBox:focus { border: 2px solid #009688; }
        """)

        self.icat = QComboBox()
        self.icat.addItems([
            "CPU", "GPU", "RAM", "Storage", "Motherboard",
            "PSU", "Case", "Cooling", "Peripherals", "Other"
        ])
        self.icat.setStyleSheet("""
            QComboBox { background-color: white; border: 1px solid #e2e8f0; border-radius: 6px;
                        padding: 10px; padding-right: 30px; color: #334155; font-size: 14px; }
            QComboBox:focus { border: 2px solid #009688; }
        """)

        input_style = """
            QLineEdit { background-color: white; border: 1px solid #e2e8f0; border-radius: 6px;
                        padding: 10px; color: #334155; font-size: 14px; }
            QLineEdit:focus { border: 2px solid #009688; }
        """
        for w in [self.inm, self.ip]:
            w.setFixedHeight(45)
            w.setStyleSheet(input_style)
        self.icat.setFixedHeight(45)
        self.icat.setFixedWidth(200)
        self.ic.setFixedHeight(45)
        self.is_.setFixedHeight(45)

        lbl_style = "background-color: transparent; font-weight: bold; color: #1e293b; border: none;"
        g.addWidget(QLabel("Code:",     styleSheet=lbl_style), 0, 0)
        g.addWidget(self.ic, 1, 0)
        g.addWidget(QLabel("Name:",     styleSheet=lbl_style), 0, 1)
        g.addWidget(self.inm, 1, 1)
        g.addWidget(QLabel("Price:",    styleSheet=lbl_style), 0, 2)
        g.addWidget(self.ip, 1, 2)
        g.addWidget(QLabel("Stock:",    styleSheet=lbl_style), 0, 3)
        g.addWidget(self.is_, 1, 3)
        g.addWidget(QLabel("Category:", styleSheet=lbl_style), 0, 4)
        g.addWidget(self.icat, 1, 4)

        btn = QPushButton("  Add Product", cursor=Qt.CursorShape.PointingHandCursor)
        btn.setIcon(qta.icon("fa5s.plus", color="white"))
        btn.setIconSize(QSize(14, 14))
        btn.setFixedHeight(40)
        btn.setFixedWidth(150)
        btn.setStyleSheet(
            "background-color: #009688; color: white; border-radius: 6px; "
            "font-weight: bold; font-size: 14px; border: none;"
        )
        btn.clicked.connect(self.on_add_product_clicked)
        g.addWidget(btn, 1, 5)

        cl.addLayout(g)
        l.addWidget(c)

        # Filter bar
        filter_bar = QHBoxLayout()
        filter_bar.setSpacing(15)
        filter_bar.addWidget(
            QLabel("Filter:", styleSheet="font-weight: bold; color: #334155; font-size: 14px; border: none;"))

        self.filter_cat = QComboBox()
        self.filter_cat.addItem("All Categories")
        self.filter_cat.setFixedHeight(45)
        self.filter_cat.setStyleSheet("""
            QComboBox { background: white; border: 1px solid #e2e8f0; border-radius: 6px;
                        padding: 10px; padding-right: 30px; min-width: 180px;
                        font-size: 14px; color: #334155; }
            QComboBox:focus { border: 2px solid #009688; }
        """)
        self.filter_cat.currentTextChanged.connect(lambda: self.refresh_inventory())
        filter_bar.addWidget(self.filter_cat)

        self.filter_search = QLineEdit()
        self.filter_search.setPlaceholderText("🔍 Search products...")
        self.filter_search.setFixedWidth(350)
        self.filter_search.setFixedHeight(45)
        self.filter_search.setStyleSheet("""
            QLineEdit { background: white; border: 1px solid #e2e8f0; border-radius: 6px;
                        padding: 10px; font-size: 14px; }
            QLineEdit:focus { border: 2px solid #009688; }
        """)
        self.filter_search.textChanged.connect(lambda: self.refresh_inventory())
        filter_bar.addWidget(self.filter_search)
        filter_bar.addStretch()
        l.addLayout(filter_bar)

        # Inventory table
        self.inv_t = QTableWidget(0, 6)
        self.inv_t.setHorizontalHeaderLabels(["CODE", "NAME", "PRICE", "STOCK", "CATEGORY", "ACTION"])
        self.inv_t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.inv_t.setAlternatingRowColors(True)
        self.inv_t.verticalHeader().setVisible(False)
        self.inv_t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.inv_t.setShowGrid(False)
        self.inv_t.setFrameShape(QFrame.Shape.NoFrame)
        self.inv_t.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.inv_t.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.inv_t.setStyleSheet("""
            QTableWidget { border: 1px solid #e2e8f0; border-radius: 8px; outline: none;
                           gridline-color: transparent; background-color: white; }
            QTableWidget::item { border: none; outline: none; padding: 8px; }
            QHeaderView::section { background-color: #f8fafc; padding: 12px; border: none;
                                   border-bottom: 2px solid #e2e8f0; font-weight: bold; color: #1e293b; }
        """)
        l.addWidget(self.inv_t)
        self.stack.addWidget(page)  # index 0

    # ------------------------------------------------------------------ #
    #  USER ACTIONS — tell the Controller what happened, then re-render
    # ------------------------------------------------------------------ #

    def on_add_product_clicked(self):
        next_code = self.controller.get_next_product_code()
        if self.ic.text() and self.ic.text() != "Auto":
            next_code = self.ic.text()
        success, msg = self.controller.add_product(
            next_code, self.inm.text(), self.ip.text(),
            str(self.is_.value()), self.icat.currentText(), ""
        )
        if success:
            self.inm.clear()
            self.ip.clear()
            self.is_.setValue(1)
            self.refresh_all()
            QMessageBox.information(self, "Success", msg)
        else:
            QMessageBox.warning(self, "Error", msg)

    def on_restock_product_clicked(self, pid):
        # Controller provides the product data — View never fetches and filters itself
        product = self.controller.get_product_by_id(pid)
        if not product:
            QMessageBox.warning(self, "Error", "Product not found")
            return

        _, code, name, price, current_stock, cat, details = product

        from views.manager_dialogs import RestockDialog
        dialog = RestockDialog(self, code, name, current_stock)
        if dialog.exec():
            qty = dialog.get_quantity()
            success, msg = self.controller.restock_product(pid, qty)
            if success:
                self.refresh_all()
                QMessageBox.information(self, "Success", f"Added {qty} units to {name}")
            else:
                QMessageBox.warning(self, "Error", msg)

    def on_delete_product_clicked(self, pid):
        if QMessageBox.question(self, "Confirm", "Delete this product?") == QMessageBox.StandardButton.Yes:
            self.controller.delete_product(pid)
            self.refresh_all()

    # ------------------------------------------------------------------ #
    #  RENDER — receives data from Controller, draws it, nothing more
    # ------------------------------------------------------------------ #

    def refresh_inventory(self):
        try:
            category = (
                None if self.filter_cat.currentText() == "All Categories"
                else self.filter_cat.currentText()
            )
            search = self.filter_search.text() if self.filter_search.text() else None

            # One controller call returns everything needed — no filtering in the View
            products = self.controller.get_all_products(category, search)
            self.inv_t.setRowCount(0)

            for row_data in products:
                pid, code, name, price, stock, cat, details = row_data
                r = self.inv_t.rowCount()
                self.inv_t.insertRow(r)
                self.inv_t.setRowHeight(r, 70)

                def make_item(text):
                    it = QTableWidgetItem(str(text))
                    it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    return it

                self.inv_t.setItem(r, 0, make_item(code))
                self.inv_t.setItem(r, 1, make_item(name))
                self.inv_t.setItem(r, 2, make_item(f"₱{price:,.2f}"))

                st = make_item(str(stock))
                st.setForeground(QColor("#ef4444") if stock == 0 else QColor("#10b981"))
                st.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                self.inv_t.setItem(r, 3, st)
                self.inv_t.setItem(r, 4, make_item(cat))

                # Action buttons
                action_widget = QWidget()
                action_widget.setStyleSheet("background: transparent;")
                action_layout = QHBoxLayout(action_widget)
                action_layout.setContentsMargins(5, 0, 5, 0)
                action_layout.setSpacing(16)
                action_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

                btn_restock = QPushButton("  Restock")
                btn_restock.setIcon(qta.icon("fa5s.plus-circle", color="#065f46"))
                btn_restock.setIconSize(QSize(13, 13))
                btn_restock.setFixedSize(90, 34)
                btn_restock.setCursor(Qt.CursorShape.PointingHandCursor)
                btn_restock.setStyleSheet("""
                    QPushButton { background: #d1fae5; color: #065f46; border: 1px solid #a7f3d0;
                                  border-radius: 6px; font-weight: bold; font-size: 10px; }
                    QPushButton:hover { background: #a7f3d0; color: #064e3b; }
                """)
                btn_restock.clicked.connect(lambda _, x=pid: self.on_restock_product_clicked(x))
                action_layout.addWidget(btn_restock)

                btn_delete = QPushButton("  Delete")
                btn_delete.setIcon(qta.icon("fa5s.trash", color="#b91c1c"))
                btn_delete.setIconSize(QSize(13, 13))
                btn_delete.setFixedSize(90, 34)
                btn_delete.setCursor(Qt.CursorShape.PointingHandCursor)
                btn_delete.setStyleSheet("""
                    QPushButton { background: #fee2e2; color: #b91c1c; border: 1px solid #fecaca;
                                  border-radius: 6px; font-weight: bold; font-size: 10px; }
                    QPushButton:hover { background: #fca5a5; color: #7f1d1d; }
                """)
                btn_delete.clicked.connect(lambda _, x=pid: self.on_delete_product_clicked(x))
                action_layout.addWidget(btn_delete)

                self.inv_t.setCellWidget(r, 5, action_widget)

        except Exception as e:
            print(f"Inventory Error: {e}")