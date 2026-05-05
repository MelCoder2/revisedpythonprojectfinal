# views/manager_tabs/services_mixin.py - PURE VIEW
# The View ONLY renders data the Controller gives it.
# It NEVER reads or writes Controller internal state directly.

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QAbstractItemView
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont
import qtawesome as qta


class ServicesMixin:
    """PURE VIEW - Handles Services tab UI. No business logic."""

    def init_services_tab(self):
        page, l = self._make_page()

        self.srv_t = QTableWidget(0, 7)
        self.srv_t.setHorizontalHeaderLabels(
            ["ID", "CUSTOMER", "SERVICE TYPE", "DETAILS", "TOTAL", "STATUS", "ACTION"]
        )
        self.srv_t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.srv_t.horizontalHeader().setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)
        self.srv_t.setColumnWidth(6, 230)
        self.srv_t.setAlternatingRowColors(True)
        self.srv_t.verticalHeader().setVisible(False)
        self.srv_t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.srv_t.setWordWrap(True)
        self.srv_t.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.srv_t.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.srv_t.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.srv_t.setStyleSheet("""
            QTableWidget { border: 1px solid #e2e8f0; border-radius: 8px; outline: none;
                           gridline-color: transparent; background-color: white; }
            QTableWidget::item { border: none; outline: none; padding: 8px; }
            QHeaderView::section { background-color: #f8fafc; padding: 12px; border: none;
                                   border-bottom: 2px solid #e2e8f0; font-weight: bold; color: #1e293b; }
        """)
        l.addWidget(self.srv_t, stretch=1)

        page_layout, self.srv_btn_prev, self.srv_btn_next = self._make_page_controls(
            "lbl_srv_page", self.prev_services_page, self.next_services_page
        )

        br = QPushButton("  Refresh")
        br.setIcon(qta.icon("fa5s.sync-alt", color="#475569"))
        br.setIconSize(QSize(13, 13))
        br.setFixedWidth(120)
        br.setFixedHeight(40)
        br.setStyleSheet("""
            QPushButton { background: white; border: 1px solid #cbd5e1; border-radius: 6px;
                          color: #475569; font-weight: bold; }
            QPushButton:hover { background: #f1f5f9; }
        """)
        br.clicked.connect(self.refresh_all)
        page_layout.addWidget(br)
        l.addLayout(page_layout)
        self.stack.addWidget(page)  # index 1

    # ------------------------------------------------------------------ #
    #  USER ACTIONS — tell the Controller what happened, then re-render
    # ------------------------------------------------------------------ #

    def prev_services_page(self):
        if self.controller.prev_services_page():
            self.refresh_services()

    def next_services_page(self):
        if self.controller.next_services_page():
            self.refresh_services()

    def on_mark_accepted_clicked(self, sid):
        if QMessageBox.question(self, "Confirm", "Mark as Accepted?") == QMessageBox.StandardButton.Yes:
            self.controller.mark_service_accepted(sid)
            self.refresh_all()

    def on_mark_complete_clicked(self, sid):
        if QMessageBox.question(self, "Confirm", "Mark as Completed?") == QMessageBox.StandardButton.Yes:
            self.controller.mark_service_complete(sid)
            self.refresh_all()

    def on_cancel_service_clicked(self, sid):
        if QMessageBox.question(self, "Confirm", "Cancel this service request?") == QMessageBox.StandardButton.Yes:
            self.controller.cancel_service(sid)
            self.refresh_all()

    # ------------------------------------------------------------------ #
    #  RENDER — receives data from Controller, draws it, nothing more
    # ------------------------------------------------------------------ #

    def refresh_services(self):
        try:
            # One controller call returns everything needed — no state reading in the View
            page_services, current_page, total_pages = self.controller.get_services_page_data()

            self.lbl_srv_page.setText(f"Page {current_page + 1} of {total_pages}")
            self.srv_btn_prev.setEnabled(current_page > 0)
            self.srv_btn_next.setEnabled(current_page < total_pages - 1)

            self.srv_t.setRowCount(0)

            for row_data in page_services:
                sid, cust, svc_type, raw_desc, status, price = row_data
                r = self.srv_t.rowCount()
                self.srv_t.insertRow(r)

                def make_item(text):
                    it = QTableWidgetItem(str(text))
                    it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    it.setFlags(it.flags() & ~Qt.ItemFlag.ItemIsEditable)
                    return it

                self.srv_t.setItem(r, 0, make_item(str(sid + 999)))
                self.srv_t.setItem(r, 1, make_item(cust))
                self.srv_t.setItem(r, 2, make_item(svc_type))

                details_item = QTableWidgetItem(raw_desc)
                details_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                details_item.setFlags(details_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.srv_t.setItem(r, 3, details_item)
                self.srv_t.setItem(r, 4, make_item(f"₱{price:,.2f}"))

                # Status badge
                status_container = QWidget()
                status_container.setStyleSheet("background: transparent;")
                status_layout = QHBoxLayout(status_container)
                status_layout.setContentsMargins(0, 0, 0, 0)
                status_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
                lbl_status = QLabel(status)
                lbl_status.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
                color_map = {"Pending": "#f97316", "Accepted": "#d97706"}
                color = color_map.get(status, "#64748b")
                lbl_status.setStyleSheet(f"color: {color}; background: transparent; border: none;")
                status_layout.addWidget(lbl_status)
                self.srv_t.setCellWidget(r, 5, status_container)

                # Action buttons
                action_w = QWidget()
                action_w.setStyleSheet("background: transparent;")
                action_l = QHBoxLayout(action_w)
                action_l.setAlignment(Qt.AlignmentFlag.AlignCenter)
                action_l.setContentsMargins(10, 4, 10, 4)
                action_l.setSpacing(0)

                if status == "Pending":
                    btn_accept = QPushButton("  Accept")
                    btn_accept.setIcon(qta.icon("fa5s.check", color="#92400e"))
                    btn_accept.setIconSize(QSize(12, 12))
                    btn_accept.setFixedSize(95, 34)
                    btn_accept.setCursor(Qt.CursorShape.PointingHandCursor)
                    btn_accept.setStyleSheet("""
                        QPushButton { background: #fef3c7; color: #92400e; border: 1px solid #fcd34d;
                                      border-radius: 6px; font-weight: bold; font-size: 12px; }
                        QPushButton:hover { background: #fcd34d; color: #78350f; }
                    """)
                    btn_accept.clicked.connect(lambda _, x=sid: self.on_mark_accepted_clicked(x))

                    btn_cancel = QPushButton("  Cancel")
                    btn_cancel.setIcon(qta.icon("fa5s.times", color="#b91c1c"))
                    btn_cancel.setIconSize(QSize(12, 12))
                    btn_cancel.setFixedSize(95, 34)
                    btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
                    btn_cancel.setStyleSheet("""
                        QPushButton { background: #fee2e2; color: #b91c1c; border: 1px solid #fecaca;
                                      border-radius: 6px; font-weight: bold; font-size: 12px; }
                        QPushButton:hover { background: #fca5a5; color: #7f1d1d; }
                    """)
                    btn_cancel.clicked.connect(lambda _, x=sid: self.on_cancel_service_clicked(x))

                    action_l.addWidget(btn_accept)
                    action_l.addStretch()
                    action_l.addWidget(btn_cancel)

                elif status == "Accepted":
                    btn_complete = QPushButton("  Complete")
                    btn_complete.setIcon(qta.icon("fa5s.check-circle", color="#047857"))
                    btn_complete.setIconSize(QSize(13, 13))
                    btn_complete.setFixedSize(120, 34)
                    btn_complete.setCursor(Qt.CursorShape.PointingHandCursor)
                    btn_complete.setStyleSheet("""
                        QPushButton { background-color: #d1fae5; color: #047857;
                                      border: 1px solid #a7f3d0; border-radius: 6px;
                                      font-weight: bold; font-size: 12px; }
                        QPushButton:hover { background-color: #a7f3d0; color: #065f46; }
                    """)
                    btn_complete.clicked.connect(lambda _, x=sid: self.on_mark_complete_clicked(x))
                    action_l.addWidget(btn_complete)

                self.srv_t.setCellWidget(r, 6, action_w)

        except Exception as e:
            print("Services Error:", e)