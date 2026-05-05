from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QAbstractItemView, QFileDialog
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont
import qtawesome as qta
from views.widgets.manager_buttons import (
    accept_row_btn, cancel_row_btn, complete_row_btn, secondary_btn
)


class ServicesMixin:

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

        # on_export_services_clicked comes from ReportMixin
        page_layout, self.srv_btn_prev, self.srv_btn_next = self._make_page_controls(
            "lbl_srv_page", self.prev_services_page, self.next_services_page,
            export_slot=self.on_export_services_clicked,
            export_label="  Export PDF"
        )

        br = secondary_btn("Refresh", "fa5s.sync-alt", width=120, height=40)
        br.clicked.connect(self.refresh_all)
        page_layout.addWidget(br)
        l.addLayout(page_layout)
        self.stack.addWidget(page)  # index 1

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

    def refresh_services(self):
        try:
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

                action_w = QWidget()
                action_w.setStyleSheet("background: transparent;")
                action_l = QHBoxLayout(action_w)
                action_l.setAlignment(Qt.AlignmentFlag.AlignCenter)
                action_l.setContentsMargins(10, 4, 10, 4)
                action_l.setSpacing(0)

                if status == "Pending":
                    btn_accept = accept_row_btn()
                    btn_accept.clicked.connect(lambda _, x=sid: self.on_mark_accepted_clicked(x))
                    btn_cancel = cancel_row_btn()
                    btn_cancel.clicked.connect(lambda _, x=sid: self.on_cancel_service_clicked(x))
                    action_l.addWidget(btn_accept)
                    action_l.addStretch()
                    action_l.addWidget(btn_cancel)

                elif status == "Accepted":
                    btn_complete = complete_row_btn()
                    btn_complete.clicked.connect(lambda _, x=sid: self.on_mark_complete_clicked(x))
                    action_l.addWidget(btn_complete)

                self.srv_t.setCellWidget(r, 6, action_w)

        except Exception as e:
            print("Services Error:", e)