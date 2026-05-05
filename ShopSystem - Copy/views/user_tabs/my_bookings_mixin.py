# views/user_tabs/my_bookings_mixin.py - PURE VIEW
import re
import qtawesome as qta
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QAbstractItemView, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class MyBookingsMixin:
    """PURE VIEW - Handles My Bookings tab UI. No business logic."""

    def init_my_bookings_tab(self):
        page, layout = self._make_page()

        self.bookings_table = QTableWidget(0, 6)
        self.bookings_table.setHorizontalHeaderLabels(
            ["SERVICE", "SCHEDULED", "DETAILS", "PRICE", "STATUS", "ACTION"]
        )
        self.bookings_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.bookings_table.verticalHeader().setVisible(False)
        self.bookings_table.setAlternatingRowColors(True)
        self.bookings_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.bookings_table.setShowGrid(False)
        self.bookings_table.setFrameShape(QFrame.Shape.NoFrame)
        self.bookings_table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.bookings_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.bookings_table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        self.bookings_table.verticalHeader().setDefaultSectionSize(60)
        self.bookings_table.setStyleSheet(self._TABLE_STYLE)
        layout.addWidget(self.bookings_table, stretch=1)

        page_bar = self._make_pagination_bar(
            self._bookings_prev_page, self._bookings_next_page, self.refresh_my_bookings,
            "bookings_btn_prev", "bookings_btn_next", "bookings_lbl_page"
        )
        layout.addLayout(page_bar)
        self.stack.addWidget(page)  # index 4
        self.refresh_my_bookings()

    def _bookings_prev_page(self):
        if self.controller.prev_bookings_page():
            self.refresh_my_bookings()

    def _bookings_next_page(self):
        if self.controller.next_bookings_page():
            self.refresh_my_bookings()

    def on_cancel_booking_clicked(self, sid):
        if QMessageBox.question(self, "Cancel", "Cancel this appointment?") == QMessageBox.StandardButton.Yes:
            self.controller.cancel_booking(sid)
            self.refresh_my_bookings()

    def refresh_my_bookings(self):
        self.bookings_table.setRowCount(0)
        # Get data FROM CONTROLLER
        rows = self.controller.get_my_bookings_page()
        total_pages = self.controller.get_total_bookings_pages()
        current_page = self.controller.bookings_page

        self.bookings_lbl_page.setText(f"Page {current_page + 1} of {total_pages}")
        self.bookings_btn_prev.setEnabled(current_page > 0)
        self.bookings_btn_next.setEnabled(current_page < total_pages - 1)

        for row in rows:
            sid, submitted_date, svc_type, raw_desc, status, price = row

            scheduled_display = "TBD"
            date_match = re.search(r'\[Scheduled: (.*?)\]', raw_desc)
            if date_match:
                scheduled_display = date_match.group(1)
                raw_desc = raw_desc.replace(date_match.group(0), "").strip()

            r = self.bookings_table.rowCount()
            self.bookings_table.insertRow(r)
            self.bookings_table.setRowHeight(r, 60)

            def make_item(val):
                i = QTableWidgetItem(str(val))
                i.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                return i

            self.bookings_table.setItem(r, 0, make_item(svc_type))
            self.bookings_table.setItem(r, 1, make_item(scheduled_display))
            self.bookings_table.setItem(r, 2, make_item(raw_desc))
            self.bookings_table.setItem(r, 3, make_item(f"₱{price:,.2f}" if price > 0 else "TBD"))

            container = QWidget()
            container.setStyleSheet("background: transparent;")
            clayout = QHBoxLayout(container)
            clayout.setContentsMargins(0, 0, 0, 0)
            clayout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_status = QLabel(status)
            lbl_status.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            color_map = {
                "Pending": "#f97316",
                "Accepted": "#d97706",
                "Completed": "#059669",
                "Cancelled": "#ef4444",
            }
            color = color_map.get(status, "#64748b")
            lbl_status.setStyleSheet(f"color: {color}; background: transparent; border: none;")
            clayout.addWidget(lbl_status)
            self.bookings_table.setCellWidget(r, 4, container)

            if status == "Pending":
                btn = QPushButton("  Cancel")
                btn.setIcon(qta.icon('fa5s.times-circle', color='#b91c1c'))
                btn.setFixedSize(100, 34)
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.setStyleSheet("""
                    QPushButton { background: #fee2e2; border: 1px solid #fecaca; color: #b91c1c;
                                  border-radius: 6px; font-weight: bold; font-size: 13px; }
                    QPushButton:hover { background: #fca5a5; color: #7f1d1d; }
                """)
                btn.clicked.connect(lambda _, x=sid: self.on_cancel_booking_clicked(x))
                w = QWidget()
                w.setStyleSheet("background: transparent;")
                wl = QHBoxLayout(w)
                wl.setContentsMargins(0, 0, 0, 0)
                wl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                wl.addWidget(btn)
                self.bookings_table.setCellWidget(r, 5, w)
            else:
                dash = QWidget()
                dash.setStyleSheet("background: transparent;")
                dl = QHBoxLayout(dash)
                dl.setContentsMargins(0, 0, 0, 0)
                dl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                lbl_dash = QLabel("—")
                lbl_dash.setStyleSheet("color: #94a3b8; background: transparent; border: none;")
                dl.addWidget(lbl_dash)
                self.bookings_table.setCellWidget(r, 5, dash)