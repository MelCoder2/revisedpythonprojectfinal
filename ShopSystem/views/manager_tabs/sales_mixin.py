from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QAbstractItemView, QFileDialog, QComboBox, QDateEdit
)
from PyQt6.QtCore import Qt, QDate, QSize
from PyQt6.QtGui import QFont
import qtawesome as qta
from views.widgets.manager_buttons import primary_btn, danger_btn


class SalesMixin:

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

        btn_apply = primary_btn("Apply Filter", "fa5s.search", width=140, height=40)
        btn_apply.clicked.connect(self.apply_sales_filter)
        filter_bar.addWidget(btn_apply)

        btn_clear = danger_btn("Reset", "fa5s.undo", width=120, height=40)
        btn_clear.clicked.connect(self.clear_sales_filter)
        filter_bar.addWidget(btn_clear)

        # ── Summary Report button — handler lives in ReportMixin ──────────
        btn_summary = primary_btn("Summary Report", "fa5s.file-pdf", width=170, height=40)
        btn_summary.clicked.connect(self.on_export_summary_clicked)
        filter_bar.addWidget(btn_summary)
        # ─────────────────────────────────────────────────────────────────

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

        # on_export_sales_clicked comes from ReportMixin
        page_layout, self.sal_btn_prev, self.sal_btn_next = self._make_page_controls(
            "lbl_sal_page", self.prev_sales_page, self.next_sales_page,
            export_slot=self.on_export_sales_clicked
        )
        page_layout.insertWidget(0, self.sal_total_lbl)
        l.addLayout(page_layout)
        self.stack.addWidget(page)  # index 3

    def apply_sales_filter(self):
        # Bug 4 fix: reset_sales_page no longer emits a signal, so there is
        # exactly ONE refresh triggered here — the explicit call below.
        self.controller.reset_sales_page()
        self.refresh_sales()

    def clear_sales_filter(self):
        self.sal_from.setDate(QDate.currentDate().addMonths(-1))
        self.sal_to.setDate(QDate.currentDate())
        self.sales_payment_filter.setCurrentText("All")
        # Bug 4 fix: same as above — one explicit refresh, no signal double-fire.
        self.controller.reset_sales_page()
        self.refresh_sales()

    def prev_sales_page(self):
        # Bug 5 fix: prev_sales_page() emits sales_changed → refresh_sales via signal.
        # Do NOT call self.refresh_sales() here as well — that is a double refresh.
        self.controller.prev_sales_page()

    def next_sales_page(self):
        from_str = self.sal_from.date().toString("yyyy-MM-dd")
        to_str   = self.sal_to.date().toString("yyyy-MM-dd")
        payment_method = (
            None if self.sales_payment_filter.currentText() == "All"
            else self.sales_payment_filter.currentText()
        )
        # Bug 5 fix: next_sales_page() emits sales_changed → refresh_sales via signal.
        # Do NOT call self.refresh_sales() here as well.
        self.controller.next_sales_page(from_str, to_str, payment_method)

    def refresh_sales(self):
        try:
            from_str = self.sal_from.date().toString("yyyy-MM-dd")
            to_str   = self.sal_to.date().toString("yyyy-MM-dd")
            payment_method = (
                None if self.sales_payment_filter.currentText() == "All"
                else self.sales_payment_filter.currentText()
            )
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