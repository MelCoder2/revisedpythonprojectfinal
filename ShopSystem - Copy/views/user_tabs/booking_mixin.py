# views/user_tabs/booking_mixin.py - PURE VIEW
import qtawesome as qta
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton,
    QFrame, QComboBox, QDateEdit, QTextEdit, QMessageBox
)
from PyQt6.QtCore import Qt, QDate


class BookingMixin:
    """PURE VIEW - Handles Request Service tab UI. No business logic."""

    def init_booking_tab(self):
        page, layout = self._make_page()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QFrame()
        card.setFixedWidth(550)
        card.setStyleSheet("QFrame { background: white; border: 1px solid #cbd5e1; border-radius: 12px; }")
        cl = QVBoxLayout(card)
        cl.setSpacing(4)
        cl.setContentsMargins(40, 40, 40, 40)

        header_lbl = QLabel("Book Service Appointment")
        header_lbl.setStyleSheet("font-size: 20px; font-weight: bold; color: #1e293b; border:none;")
        header_lbl.setGraphicsEffect(None)
        header_icon = qta.icon('fa5s.calendar-alt', color='#009688')
        header_lbl.setPixmap(header_icon.pixmap(20, 20))

        # Use a small inline icon next to the heading text
        from PyQt6.QtWidgets import QHBoxLayout as _HBox
        heading_row = _HBox()
        heading_row.setSpacing(8)
        heading_row.setContentsMargins(0, 0, 0, 0)
        icon_lbl = QLabel()
        icon_lbl.setPixmap(qta.icon('fa5s.calendar-alt', color='#009688').pixmap(20, 20))
        icon_lbl.setStyleSheet("border:none;")
        text_lbl = QLabel("Book Service Appointment")
        text_lbl.setStyleSheet("font-size: 20px; font-weight: bold; color: #1e293b; border:none;")
        heading_row.addWidget(icon_lbl)
        heading_row.addWidget(text_lbl)
        heading_row.addStretch()
        cl.addLayout(heading_row)
        cl.addSpacing(16)

        _lbl = "border:none; font-weight:bold; color: #334155;"
        cl.addWidget(QLabel("Service Type:", styleSheet=_lbl))

        self.service_combo = QComboBox()
        self.service_combo.setFixedHeight(45)
        self.service_combo.setStyleSheet("""
            QComboBox { background: white; border: 1px solid #e2e8f0; border-radius: 6px;
                        padding: 10px; padding-right: 30px; color: #334155; font-size: 14px; }
            QComboBox:focus { border: 2px solid #009688; }
        """)
        self.service_combo.addItems([
            "System Reformat", "Deep Cleaning / Dust Removal", "Hardware Installation",
            "Troubleshooting / Diagnostics", "Thermal Paste Repasting",
            "Software Installation", "Others (Custom Request)",
        ])
        cl.addWidget(self.service_combo)
        cl.addSpacing(14)

        cl.addWidget(QLabel("Preferred Date:", styleSheet=_lbl))
        self.bk_date = QDateEdit()
        self.bk_date.setDate(QDate.currentDate())
        self.bk_date.setCalendarPopup(True)
        self.bk_date.setDisplayFormat("yyyy-MM-dd")
        self.bk_date.setFixedHeight(45)
        self.bk_date.setStyleSheet("""
            QDateEdit { background: white; border: 1px solid #e2e8f0; border-radius: 6px;
                        padding: 10px; color: #334155; font-size: 14px; }
            QDateEdit:focus { border: 2px solid #009688; }
        """)
        cl.addWidget(self.bk_date)
        cl.addSpacing(14)

        cl.addWidget(QLabel("Description / Notes:", styleSheet=_lbl))
        self.bk_detail = QTextEdit()
        self.bk_detail.setPlaceholderText("Describe the issue or request in detail...")
        self.bk_detail.setFixedHeight(100)
        self.bk_detail.setStyleSheet("""
            QTextEdit { background: white; border: 1px solid #e2e8f0; border-radius: 6px;
                        padding: 10px; color: #334155; font-size: 14px; }
            QTextEdit:focus { border: 2px solid #009688; }
        """)
        cl.addWidget(self.bk_detail)
        cl.addSpacing(14)

        btn = QPushButton("  Submit Booking")
        btn.setIcon(qta.icon('fa5s.paper-plane', color='white'))
        btn.setFixedHeight(45)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet("""
            QPushButton { background: #009688; color: white; border-radius: 6px;
                          font-weight: bold; border: none; }
            QPushButton:hover { background: #00796b; }
        """)
        btn.clicked.connect(self.on_submit_booking_clicked)
        cl.addWidget(btn)

        layout.addWidget(card)
        self.stack.addWidget(page)  # index 3

    def on_submit_booking_clicked(self):
        service_type = self.service_combo.currentText()
        pref_date = self.bk_date.date().toString("yyyy-MM-dd")
        description = self.bk_detail.toPlainText()
        if not description:
            QMessageBox.warning(self, "Missing Info", "Please provide details about your service request")
            return
        # Delegate to controller
        success, msg = self.controller.book_service(service_type, pref_date, description)
        if success:
            QMessageBox.information(self, "Success", msg)
            self.bk_detail.clear()
            self.refresh_my_bookings()
        else:
            QMessageBox.critical(self, "Error", msg)