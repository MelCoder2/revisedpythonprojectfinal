# views/manager_tabs/sales_mixin.py - PURE VIEW
# The View ONLY renders data the Controller gives it.
# export_to_pdf has been moved to the Controller where it belongs.

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QAbstractItemView, QFileDialog, QComboBox, QDateEdit
)
from PyQt6.QtCore import Qt, QDate, QSize
import qtawesome as qta


class SalesMixin:
    """PURE VIEW - Handles Sales Report tab UI. No business logic."""

    def init_sales_tab(self):
        page, l = self._make_page()

        filter_bar = QHBoxLayout()
        filter_bar.setSpacing(10)

        filter_bar.addWidget(QLabel("Payment:",
                                    styleSheet="font-weight: bold; color: #334155; font-size: 14px; border: none;"))

        self.sales_payment_filter = QComboBox()
        self.sales_payment_filter.addItems(["All", "Cash on Pickup", "Bank Transfer"])
        self.sales_payment_filter.setFixedHeight(40)
        self.sales_payment_filter.setFixedWidth(150)
        self.sales_payment_filter.setStyleSheet("""
            QComboBox { background: white; border: 1px solid #e2e8f0; border-radius: 6px;
                        padding: 8px; font-size: 14px; color: #334155; }
            QComboBox:focus { border: 2px solid #009688; }
        """)
        filter_bar.addWidget(self.sales_payment_filter)

        filter_bar.addWidget(QLabel("From:",
                                    styleSheet="font-weight: bold; color: #334155; font-size: 14px; border: none;"))

        self.sal_from = QDateEdit()
        self.sal_from.setDate(QDate.currentDate().addMonths(-1))
        self.sal_from.setCalendarPopup(True)
        self.sal_from.setDisplayFormat("yyyy-MM-dd")
        self.sal_from.setFixedHeight(40)
        self.sal_from.setStyleSheet("""
            QDateEdit { background: white; border: 1px solid #e2e8f0; border-radius: 6px;
                        padding: 8px; font-size: 14px; color: #334155; }
            QDateEdit:focus { border: 2px solid #009688; }
        """)
        filter_bar.addWidget(self.sal_from)

        filter_bar.addWidget(QLabel("To:",
                                    styleSheet="font-weight: bold; color: #334155; font-size: 14px; border: none;"))

        self.sal_to = QDateEdit()
        self.sal_to.setDate(QDate.currentDate())
        self.sal_to.setCalendarPopup(True)
        self.sal_to.setDisplayFormat("yyyy-MM-dd")
        self.sal_to.setFixedHeight(40)
        self.sal_to.setStyleSheet("""
            QDateEdit { background: white; border: 1px solid #e2e8f0; border-radius: 6px;
                        padding: 8px; font-size: 14px; color: #334155; }
            QDateEdit:focus { border: 2px solid #009688; }
        """)
        filter_bar.addWidget(self.sal_to)

        btn_apply = QPushButton("  Apply Filter")
        btn_apply.setIcon(qta.icon("fa5s.search", color="white"))
        btn_apply.setIconSize(QSize(14, 14))
        btn_apply.setFixedHeight(40)
        btn_apply.setFixedWidth(140)
        btn_apply.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_apply.setStyleSheet("""
            QPushButton { background: #009688; color: white; border-radius: 6px;
                          font-weight: bold; font-size: 13px; border: none; }
            QPushButton:hover { background: #00796b; }
        """)
        btn_apply.clicked.connect(self.apply_sales_filter)
        filter_bar.addWidget(btn_apply)

        btn_clear = QPushButton("  Reset")
        btn_clear.setIcon(qta.icon("fa5s.undo", color="#b91c1c"))
        btn_clear.setIconSize(QSize(14, 14))
        btn_clear.setFixedHeight(40)
        btn_clear.setFixedWidth(120)
        btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_clear.setStyleSheet("""
            QPushButton { background: #fee2e2; border: 1px solid #fecaca; border-radius: 6px;
                          color: #b91c1c; font-weight: bold; font-size: 13px; }
            QPushButton:hover { background: #fca5a5; color: #7f1d1d; }
        """)
        btn_clear.clicked.connect(self.clear_sales_filter)
        filter_bar.addWidget(btn_clear)
        filter_bar.addStretch()

        l.addLayout(filter_bar)

        self.sal_t = QTableWidget(0, 8)
        self.sal_t.setHorizontalHeaderLabels(
            ["ID", "DATE", "CUSTOMER", "ITEM", "QTY", "TOTAL", "PAYMENT", "BANK"]
        )
        self.sal_t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.sal_t.setAlternatingRowColors(True)
        self.sal_t.verticalHeader().setVisible(False)
        self.sal_t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.sal_t.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.sal_t.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.sal_t.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        self.sal_t.verticalHeader().setDefaultSectionSize(50)
        self.sal_t.setStyleSheet("""
            QTableWidget { border: 1px solid #e2e8f0; border-radius: 8px; outline: none;
                           gridline-color: transparent; background-color: white; }
            QTableWidget::item { border: none; outline: none; padding: 8px; }
            QHeaderView::section { background-color: #f8fafc; padding: 12px; border: none;
                                   border-bottom: 2px solid #e2e8f0; font-weight: bold; color: #1e293b; }
        """)
        l.addWidget(self.sal_t, stretch=1)

        self.sal_total_lbl = QLabel("Total: ₱0.00  |  Records: 0")
        self.sal_total_lbl.setStyleSheet(
            "font-size: 15px; font-weight: bold; color: #10b981; border: none; background: transparent;"
        )

        page_layout, self.sal_btn_prev, self.sal_btn_next = self._make_page_controls(
            "lbl_sal_page", self.prev_sales_page, self.next_sales_page,
            export_slot=self.on_export_sales_clicked
        )
        page_layout.insertWidget(0, self.sal_total_lbl)
        l.addLayout(page_layout)
        self.stack.addWidget(page)  # index 3

    # ------------------------------------------------------------------ #
    #  USER ACTIONS — tell the Controller what happened, then re-render
    # ------------------------------------------------------------------ #

    def apply_sales_filter(self):
        # Tell the Controller to reset the page; never touch its internals directly.
        self.controller.reset_sales_page()
        self.refresh_sales()

    def clear_sales_filter(self):
        self.sal_from.setDate(QDate.currentDate().addMonths(-1))
        self.sal_to.setDate(QDate.currentDate())
        self.sales_payment_filter.setCurrentText("All")
        self.controller.reset_sales_page()
        self.refresh_sales()

    def prev_sales_page(self):
        if self.controller.prev_sales_page():
            self.refresh_sales()

    def next_sales_page(self):
        from_str = self.sal_from.date().toString("yyyy-MM-dd")
        to_str   = self.sal_to.date().toString("yyyy-MM-dd")
        payment_method = (
            None if self.sales_payment_filter.currentText() == "All"
            else self.sales_payment_filter.currentText()
        )
        # Pass filter context so the Controller can validate the page boundary
        if self.controller.next_sales_page(from_str, to_str, payment_method):
            self.refresh_sales()

    def on_export_sales_clicked(self):
        try:
            from_str = self.sal_from.date().toString("yyyy-MM-dd")
            to_str   = self.sal_to.date().toString("yyyy-MM-dd")
            payment_method = (
                None if self.sales_payment_filter.currentText() == "All"
                else self.sales_payment_filter.currentText()
            )

            # Controller provides formatted data — View only picks a filename
            formatted, headers, grand_total = self.controller.get_sales_export_data(
                from_str, to_str, payment_method
            )

            fn, _ = QFileDialog.getSaveFileName(self, "Export", "Sales_Report.pdf", "PDF (*.pdf)")
            if fn:
                # Controller handles PDF generation (export_to_pdf no longer lives here)
                success, msg = self.controller.export_to_pdf(
                    "Sales Report", headers, formatted, fn, grand_total
                )
                if success:
                    QMessageBox.information(self, "Saved", msg)
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    # ------------------------------------------------------------------ #
    #  RENDER — receives data from Controller, draws it, nothing more
    # ------------------------------------------------------------------ #

    def refresh_sales(self):
        try:
            from_str = self.sal_from.date().toString("yyyy-MM-dd")
            to_str   = self.sal_to.date().toString("yyyy-MM-dd")
            payment_method = (
                None if self.sales_payment_filter.currentText() == "All"
                else self.sales_payment_filter.currentText()
            )

            # One controller call returns everything needed — no slicing in the View
            page_rows, current_page, total_pages, grand_total, total_records = (
                self.controller.get_sales_page_data(from_str, to_str, payment_method)
            )

            self.lbl_sal_page.setText(f"Page {current_page + 1} of {total_pages}")
            self.sal_btn_prev.setEnabled(current_page > 0)
            self.sal_btn_next.setEnabled(current_page < total_pages - 1)
            self.sal_total_lbl.setText(f"Total: ₱{grand_total:,.2f}  |  Records: {total_records}")

            self.sal_t.setRowCount(0)

            for row_data in page_rows:
                sale_id, date, cust, item, qty, total, payment, bank = row_data
                r = self.sal_t.rowCount()
                self.sal_t.insertRow(r)
                self.sal_t.setRowHeight(r, 50)

                def make_item(text):
                    it = QTableWidgetItem(str(text) if text else "N/A")
                    it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    return it

                self.sal_t.setItem(r, 0, make_item(str(sale_id + 999)))
                self.sal_t.setItem(r, 1, make_item(str(date)))
                self.sal_t.setItem(r, 2, make_item(cust))
                self.sal_t.setItem(r, 3, make_item(item))
                self.sal_t.setItem(r, 4, make_item(str(qty)))
                self.sal_t.setItem(r, 5, make_item(f"₱{total:,.2f}"))
                self.sal_t.setItem(r, 6, make_item(payment))
                self.sal_t.setItem(r, 7, make_item(bank if bank else "N/A"))

        except Exception as e:
            print("Sales Error:", e)