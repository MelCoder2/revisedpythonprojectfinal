from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QSpinBox, QWidget, QTableWidget, QHeaderView, QAbstractItemView
)
from PyQt6.QtCore import Qt


class RestockDialog(QDialog):
    def __init__(self, parent, product_code, product_name, current_stock):
        super().__init__(parent)
        self.setWindowTitle("Restock Product")
        self.setFixedSize(450, 350)
        self.setModal(True)
        self.setWindowFlags(self.windowFlags() | Qt.WindowType.WindowStaysOnTopHint)
        self.setStyleSheet("QDialog { background-color: #f8fafc; }")

        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel(f"Restock: {product_name}")
        title.setStyleSheet(
            "font-size: 20px; font-weight: bold; color: #0f172a; background: transparent; border: none;"
        )
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)

        info_container = QWidget()
        info_container.setStyleSheet(
            "QWidget { background: white; border: 1px solid #e2e8f0; border-radius: 12px; }"
        )
        info_layout = QVBoxLayout(info_container)
        info_layout.setSpacing(15)
        info_layout.setContentsMargins(25, 25, 25, 25)

        current_label = QLabel(f"Current Stock: {current_stock} units")
        current_label.setStyleSheet(
            "font-size: 14px; color: #64748b; background: transparent; border: none;"
        )
        info_layout.addWidget(current_label)

        qty_label = QLabel("Add Quantity:")
        qty_label.setStyleSheet(
            "font-weight: 700; color: #1e293b; font-size: 14px; background: transparent; border: none;"
        )
        info_layout.addWidget(qty_label)

        self.qty_input = QSpinBox()
        self.qty_input.setMinimum(1)
        self.qty_input.setMaximum(10000)
        self.qty_input.setValue(10)
        self.qty_input.setFixedHeight(48)
        self.qty_input.setButtonSymbols(QSpinBox.ButtonSymbols.UpDownArrows)
        self.qty_input.setStyleSheet("""
            QSpinBox { background-color: #ffffff; border: 2px solid #cbd5e1; border-radius: 6px;
                       padding-left: 12px; color: #334155; font-size: 16px; font-weight: bold; }
            QSpinBox:focus { border: 2px solid #009688; }
        """)
        info_layout.addWidget(self.qty_input)
        main_layout.addWidget(info_container)
        main_layout.addStretch()

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)

        btn_cancel = QPushButton("Cancel")
        btn_cancel.setFixedHeight(48)
        btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_cancel.setStyleSheet("""
            QPushButton { background: white; border: 1px solid #cbd5e1; color: #475569;
                          border-radius: 6px; font-weight: bold; font-size: 14px; }
            QPushButton:hover { background: #f1f5f9; }
        """)
        btn_cancel.clicked.connect(self.reject)

        btn_confirm = QPushButton("Confirm Restock")
        btn_confirm.setFixedHeight(48)
        btn_confirm.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_confirm.setStyleSheet("""
            QPushButton { background: #009688; color: white; border: none;
                          border-radius: 6px; font-weight: bold; font-size: 14px; }
            QPushButton:hover { background: #00796b; }
        """)
        btn_confirm.clicked.connect(self.accept)
        btn_layout.addWidget(btn_cancel)
        btn_layout.addWidget(btn_confirm)
        main_layout.addLayout(btn_layout)

    def get_quantity(self):
        return self.qty_input.value()


class StatDetailDialog(QDialog):
    def __init__(self, parent, title, content_widget):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumSize(800, 600)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        header = QLabel(title)
        header.setStyleSheet("font-size: 24px; font-weight: bold; color: #1e293b;")
        layout.addWidget(header)
        layout.addWidget(content_widget)

        btn_close = QPushButton("Close")
        btn_close.setFixedWidth(120)
        btn_close.setFixedHeight(40)
        btn_close.setStyleSheet("""
            QPushButton { background: #009688; color: white; border-radius: 6px;
                          font-weight: bold; font-size: 14px; }
            QPushButton:hover { background: #00796b; }
        """)
        btn_close.clicked.connect(self.accept)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(btn_close)
        layout.addLayout(btn_layout)