from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QAbstractItemView, QFileDialog, QComboBox, QDateEdit
)
from PyQt6.QtCore import Qt, QDate, QSize
from PyQt6.QtGui import QFont
import qtawesome as qta
from views.widgets.manager_buttons import primary_btn, danger_btn


class HistoryMixin:

    def init_history_tab(self):
        page, l = self._make_page()

        filter_bar = QHBoxLayout()
        filter_bar.setSpacing(10)

        filter_bar.addWidget(QLabel("Status:",
            styleSheet="font-weight: bold; color: #334155; font-size: 14px; border: none;"))

        self.hist_status_filter = QComboBox()
        self.hist_status_filter.addItems(["All", "Completed", "Cancelled"])
        self.hist_status_filter.setFixedHeight(40)
        self.hist_status_filter.setFixedWidth(150)
        self.hist_status_filter.setStyleSheet("""
            QComboBox { background: white; border: 1px solid #e2e8f0; border-radius: 6px;
                        padding: 8px; font-size: 14px; color: #334155; }
            QComboBox:focus { border: 2px solid #009688; }
        """)
        filter_bar.addWidget(self.hist_status_filter)

        filter_bar.addWidget(QLabel("From:",
            styleSheet="font-weight: bold; color: #334155; font-size: 14px; border: none;"))

        self.hist_from = QDateEdit()
        self.hist_from.setDate(QDate.currentDate().addMonths(-1))
        self.hist_from.setCalendarPopup(True)
        self.hist_from.setDisplayFormat("yyyy-MM-dd")
        self.hist_from.setFixedHeight(40)
        self.hist_from.setStyleSheet("""
            QDateEdit { background: white; border: 1px solid #e2e8f0; border-radius: 6px;
                        padding: 8px; font-size: 14px; color: #334155; }
            QDateEdit:focus { border: 2px solid #009688; }
        """)
        filter_bar.addWidget(self.hist_from)

        filter_bar.addWidget(QLabel("To:",
            styleSheet="font-weight: bold; color: #334155; font-size: 14px; border: none;"))

        self.hist_to = QDateEdit()
        self.hist_to.setDate(QDate.currentDate())
        self.hist_to.setCalendarPopup(True)
        self.hist_to.setDisplayFormat("yyyy-MM-dd")
        self.hist_to.setFixedHeight(40)
        self.hist_to.setStyleSheet("""
            QDateEdit { background: white; border: 1px solid #e2e8f0; border-radius: 6px;
                        padding: 8px; font-size: 14px; color: #334155; }
            QDateEdit:focus { border: 2px solid #009688; }
        """)
        filter_bar.addWidget(self.hist_to)

        btn_apply = primary_btn("Apply Filter", "fa5s.search", width=140, height=40)
        btn_apply.clicked.connect(self.apply_history_filter)
        filter_bar.addWidget(btn_apply)

        btn_clear = danger_btn("Reset", "fa5s.undo", width=120, height=40)
        btn_clear.clicked.connect(self.clear_history_filter)
        filter_bar.addWidget(btn_clear)
        filter_bar.addStretch()
        l.addLayout(filter_bar)

        self.hist_t = QTableWidget(0, 7)
        self.hist_t.setHorizontalHeaderLabels(
            ["ID", "COMPLETED", "CUSTOMER", "SERVICE", "STATUS", "TOTAL", "STARTED"]
        )
        self.hist_t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.hist_t.setAlternatingRowColors(True)
        self.hist_t.verticalHeader().setVisible(False)
        self.hist_t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.hist_t.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.hist_t.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.hist_t.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        self.hist_t.verticalHeader().setDefaultSectionSize(50)
        self.hist_t.setStyleSheet("""
            QTableWidget { border: 1px solid #e2e8f0; border-radius: 8px; outline: none;
                           gridline-color: transparent; background-color: white; }
            QTableWidget::item { border: none; outline: none; padding: 8px; }
            QHeaderView::section { background-color: #f8fafc; padding: 12px; border: none;
                                   border-bottom: 2px solid #e2e8f0; font-weight: bold; color: #1e293b; }
        """)
        l.addWidget(self.hist_t, stretch=1)

        self.hist_total_lbl = QLabel("Total: ₱0.00  |  Records: 0")
        self.hist_total_lbl.setStyleSheet(
            "font-size: 15px; font-weight: bold; color: #059669; border: none; background: transparent;"
        )

        page_layout, self.btn_prev, self.btn_next = self._make_page_controls(
            "lbl_page", self.prev_page, self.next_page,
            export_slot=self.on_export_history_clicked
        )
        page_layout.insertWidget(0, self.hist_total_lbl)
        l.addLayout(page_layout)
        self.stack.addWidget(page)  # index 2

    def apply_history_filter(self):
        # Bug 4 fix: reset_history_page no longer emits a signal, so there is
        # exactly ONE refresh triggered here — the explicit call below.
        self.controller.reset_history_page()
        self.refresh_history()

    def clear_history_filter(self):
        self.hist_from.setDate(QDate.currentDate().addMonths(-1))
        self.hist_to.setDate(QDate.currentDate())
        self.hist_status_filter.setCurrentText("All")
        # Bug 4 fix: same as above — one explicit refresh, no signal double-fire.
        self.controller.reset_history_page()
        self.refresh_history()

    def prev_page(self):
        # Bug 5 fix: prev_history_page() emits history_changed → refresh_history via signal.
        # Do NOT call self.refresh_history() here as well — that causes a double refresh.
        self.controller.prev_history_page()

    def next_page(self):
        from_str = self.hist_from.date().toString("yyyy-MM-dd")
        to_str   = self.hist_to.date().toString("yyyy-MM-dd")
        status_filter = (
            None if self.hist_status_filter.currentText() == "All"
            else self.hist_status_filter.currentText()
        )
        # Bug 5 fix: next_history_page() emits history_changed → refresh_history via signal.
        # Do NOT call self.refresh_history() here as well.
        self.controller.next_history_page(from_str, to_str, status_filter)

    def refresh_history(self):
        try:
            from_str = self.hist_from.date().toString("yyyy-MM-dd")
            to_str   = self.hist_to.date().toString("yyyy-MM-dd")
            status_filter = (
                None if self.hist_status_filter.currentText() == "All"
                else self.hist_status_filter.currentText()
            )
            page_rows, current_page, total_pages, grand_total, total_records = (
                self.controller.get_history_page_data(from_str, to_str, status_filter)
            )
            self.lbl_page.setText(f"Page {current_page + 1} of {total_pages}")
            self.btn_prev.setEnabled(current_page > 0)
            self.btn_next.setEnabled(current_page < total_pages - 1)
            self.hist_total_lbl.setText(f"Total: ₱{grand_total:,.2f}  |  Records: {total_records}")
            self.hist_t.setRowCount(0)

            for row in page_rows:
                sid, cname, svc_type, desc, start_dt, end_dt, price, status = row
                r = self.hist_t.rowCount()
                self.hist_t.insertRow(r)
                self.hist_t.setRowHeight(r, 50)

                def make_item(text):
                    it = QTableWidgetItem(str(text))
                    it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    return it

                self.hist_t.setItem(r, 0, make_item(str(sid + 999)))
                self.hist_t.setItem(r, 1, make_item(str(end_dt)))
                self.hist_t.setItem(r, 2, make_item(cname))
                self.hist_t.setItem(r, 3, make_item(svc_type))

                container = QWidget()
                container.setStyleSheet("background: transparent;")
                clayout = QHBoxLayout(container)
                clayout.setContentsMargins(0, 0, 0, 0)
                clayout.setAlignment(Qt.AlignmentFlag.AlignCenter)
                lbl_status = QLabel(status)
                lbl_status.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
                color_map = {"Completed": "#059669", "Cancelled": "#ef4444"}
                color = color_map.get(status, "#64748b")
                lbl_status.setStyleSheet(f"color: {color}; background: transparent; border: none;")
                clayout.addWidget(lbl_status)
                self.hist_t.setCellWidget(r, 4, container)

                self.hist_t.setItem(r, 5, make_item(f"₱{price:,.2f}"))
                self.hist_t.setItem(r, 6, make_item(str(start_dt)))

        except Exception as e:
            print("History Error:", e)