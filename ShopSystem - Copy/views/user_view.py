# views/user_view.py - PURE VIEW
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QStackedWidget, QFrame, QTableWidget, QHeaderView, QAbstractItemView
)
from PyQt6.QtCore import Qt, QSize
import qtawesome as qta

from controllers.user_controller import UserController
from .user_tabs import ShopMixin, CartMixin, OrdersMixin, BookingMixin, MyBookingsMixin


class UserView(
    QMainWindow,
    ShopMixin,
    CartMixin,
    OrdersMixin,
    BookingMixin,
    MyBookingsMixin,
):
    """
    PURE VIEW - Main customer window.
    No business logic - everything delegated to controller.
    """

    _TABLE_STYLE = """
        QTableWidget { border: 1px solid #e2e8f0; border-radius: 8px; outline: none;
                       gridline-color: transparent; background-color: white; }
        QTableWidget::item { border: none; outline: none; padding: 8px; }
        QHeaderView::section { background-color: #f8fafc; padding: 12px; border: none;
                               border-bottom: 2px solid #e2e8f0; font-weight: bold; color: #1e293b; }
        QLabel { border: none; outline: none; }
    """

    def __init__(self, user_id, username, full_name):
        super().__init__()
        self.controller = UserController(user_id, username, full_name)
        self.setWindowTitle("Customer Window")
        self.resize(1200, 800)

        central = QWidget()
        self.setCentralWidget(central)
        central.setStyleSheet("background-color: #f1f5f9;")

        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        root_layout.addWidget(self._build_sidebar())

        content_wrapper = QWidget()
        content_wrapper.setStyleSheet("background: #f1f5f9;")
        content_v = QVBoxLayout(content_wrapper)
        content_v.setContentsMargins(0, 0, 0, 0)
        content_v.setSpacing(0)

        content_v.addWidget(self._build_header(full_name))

        self.stack = QStackedWidget()
        self.stack.setStyleSheet("background: #f1f5f9;")
        content_v.addWidget(self.stack, stretch=1)

        root_layout.addWidget(content_wrapper, stretch=1)

        self.init_shop_tab()        # index 0
        self.init_cart_tab()        # index 1
        self.init_orders_tab()      # index 2
        self.init_booking_tab()     # index 3
        self.init_my_bookings_tab() # index 4

        self._switch_page(0, self._nav_buttons[0])

    # --- SIDEBAR ---
    def _build_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setFixedWidth(220)
        sidebar.setStyleSheet("QFrame { background-color: #1e293b; border-right: 1px solid #0f172a; }")
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.nav_items = [
            ("  Shop Products",    0, "fa5s.store"),
            ("  My Cart",          1, "fa5s.shopping-cart"),
            ("  My Orders",        2, "fa5s.box"),
            ("  Request Service",  3, "fa5s.calendar-plus"),
            ("  My Bookings",      4, "fa5s.folder-open"),
        ]
        self._nav_buttons = []
        for label, idx, icon_name in self.nav_items:
            btn = QPushButton(f"   {label}")
            btn.setIcon(qta.icon(icon_name, color="#94a3b8"))
            btn.setIconSize(QSize(18, 18))
            btn.setFixedHeight(65)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setCheckable(True)
            btn.setStyleSheet(self._nav_btn_style(False))
            btn.clicked.connect(lambda checked, i=idx, b=btn: self._switch_page(i, b))
            layout.addWidget(btn)
            self._nav_buttons.append(btn)

        layout.addStretch()
        layout.addWidget(self._build_sidebar_footer())
        return sidebar

    def _build_sidebar_footer(self) -> QFrame:
        footer = QFrame()
        footer.setStyleSheet("QFrame { background: #1e293b; border: none; border-top: 1px solid #334155; }")
        fl = QVBoxLayout(footer)
        fl.setContentsMargins(14, 12, 14, 14)
        fl.setSpacing(6)

        name_style = "font-size: 12px; font-weight: 700; color: #94a3b8; background: transparent; border: none;"
        lbl_style  = "font-size: 11px; color: #64748b; background: transparent; border: none;"

        fl.addWidget(self._footer_row("fa5s.desktop",  "Mel Computer Parts & Services", "#64748b", name_style))
        fl.addWidget(self._footer_row("fa5s.phone",    "+63 912 345 6789",              "#64748b", lbl_style))
        fl.addWidget(self._footer_row("fa5s.envelope", "melcomputer@gmail.com",         "#64748b", lbl_style))

        return footer

    def _footer_row(self, icon_name, text, icon_color, text_style) -> QWidget:
        row = QWidget()
        row.setStyleSheet("background: transparent; border: none;")
        rl = QHBoxLayout(row)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(8)
        icon_lbl = QLabel()
        icon_lbl.setPixmap(qta.icon(icon_name, color=icon_color).pixmap(QSize(13, 13)))
        icon_lbl.setStyleSheet("background: transparent; border: none;")
        text_lbl = QLabel(text)
        text_lbl.setStyleSheet(text_style)
        rl.addWidget(icon_lbl)
        rl.addWidget(text_lbl)
        rl.addStretch()
        return row

    def _nav_btn_style(self, active: bool) -> str:
        if active:
            return """
                QPushButton { background: #0f4c47; border: none; border-left: 4px solid #14b8a6;
                              color: #5eead4; font-size: 15px; font-weight: bold;
                              text-align: left; padding-left: 16px; }
            """
        return """
            QPushButton { background: transparent; border: none; border-left: 4px solid transparent;
                          color: #94a3b8; font-size: 15px; font-weight: 500;
                          text-align: left; padding-left: 16px; }
            QPushButton:hover { background: #334155; color: #e2e8f0; }
        """

    def _switch_page(self, index: int, clicked_btn):
        self.stack.setCurrentIndex(index)
        for btn in self._nav_buttons:
            btn.setChecked(False)
            btn.setStyleSheet(self._nav_btn_style(False))
        clicked_btn.setChecked(True)
        clicked_btn.setStyleSheet(self._nav_btn_style(True))

    # --- HEADER ---
    def _build_header(self, full_name: str) -> QWidget:
        bar = QWidget()
        bar.setFixedHeight(80)
        bar.setStyleSheet("background: white; border-bottom: 1px solid #e2e8f0;")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(30, 0, 30, 0)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        title_col.addWidget(QLabel(
            "Customer Dashboard",
            styleSheet="font-size: 24px; font-weight: bold; color: #1e293b; background: none; border: none;"
        ))
        title_col.addWidget(QLabel(
            "Purchase Premium Computer Parts & Professional Services",
            styleSheet="color: #64748b; font-size: 13px; background: none; border: none;"
        ))

        self.prof_btn = QPushButton(f"  {full_name}")
        self.prof_btn.setIcon(qta.icon("fa5s.user", color="#334155"))
        self.prof_btn.setIconSize(QSize(16, 16))
        self.prof_btn.setStyleSheet(
            "QPushButton { background: transparent; border: none; color: #334155; "
            "font-size: 14px; font-weight: bold; }"
        )

        logout = QPushButton("  Sign Out")
        logout.setIcon(qta.icon("fa5s.sign-out-alt", color="#b91c1c"))
        logout.setIconSize(QSize(14, 14))
        logout.setFixedWidth(140)
        logout.setFixedHeight(40)
        logout.setCursor(Qt.CursorShape.PointingHandCursor)
        logout.setStyleSheet("""
            QPushButton { background: #fee2e2; border: 1px solid #fecaca; border-radius: 6px;
                          padding: 8px; color: #b91c1c; font-weight: bold; font-size: 14px; }
            QPushButton:hover { background: #fca5a5; color: #7f1d1d; border-color: #fca5a5; }
        """)
        logout.clicked.connect(self.on_logout_clicked)

        layout.addLayout(title_col)
        layout.addStretch()
        layout.addWidget(self.prof_btn)
        layout.addWidget(logout)
        return bar

    def on_logout_clicked(self):
        from views.login_view import LoginView
        self.login_window = LoginView()
        self.login_window.show()
        self.close()

    # --- SHARED UI HELPERS ---
    def _make_page(self) -> tuple:
        page = QWidget()
        page.setStyleSheet("background: #f1f5f9;")
        inner = QVBoxLayout(page)
        inner.setContentsMargins(30, 20, 30, 20)
        inner.setSpacing(16)
        return page, inner

    def _make_pagination_bar(self, prev_slot, next_slot, refresh_slot,
                             prev_attr, next_attr, lbl_attr):
        bar = QHBoxLayout()
        bar.setSpacing(10)

        _btn_style = """
            QPushButton { background: white; border: 1px solid #cbd5e1; border-radius: 6px;
                          color: #475569; font-weight: bold; }
            QPushButton:hover { background: #f1f5f9; }
            QPushButton:disabled { background: #f8fafc; color: #cbd5e1; border-color: #e2e8f0; }
        """

        btn_prev = QPushButton("  Previous")
        btn_prev.setIcon(qta.icon("fa5s.chevron-left", color="#475569"))
        btn_prev.setIconSize(QSize(12, 12))
        btn_prev.setFixedWidth(110)
        btn_prev.setFixedHeight(40)
        btn_prev.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_prev.setStyleSheet(_btn_style)
        btn_prev.clicked.connect(prev_slot)

        lbl = QLabel("Page 1 of 1")
        lbl.setFixedWidth(100)
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setStyleSheet("font-weight: bold; color: #334155; border: none; background: transparent;")

        btn_next = QPushButton("  Next")
        btn_next.setIcon(qta.icon("fa5s.chevron-right", color="#475569"))
        btn_next.setIconSize(QSize(12, 12))
        btn_next.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        btn_next.setFixedWidth(110)
        btn_next.setFixedHeight(40)
        btn_next.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_next.setStyleSheet(_btn_style)
        btn_next.clicked.connect(next_slot)

        btn_refresh = QPushButton("  Refresh")
        btn_refresh.setIcon(qta.icon("fa5s.sync-alt", color="#475569"))
        btn_refresh.setIconSize(QSize(13, 13))
        btn_refresh.setFixedWidth(110)
        btn_refresh.setFixedHeight(40)
        btn_refresh.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_refresh.setStyleSheet(_btn_style)
        btn_refresh.clicked.connect(refresh_slot)

        bar.addWidget(btn_prev)
        bar.addWidget(lbl)
        bar.addWidget(btn_next)
        bar.addStretch()
        bar.addWidget(btn_refresh)

        setattr(self, prev_attr, btn_prev)
        setattr(self, next_attr, btn_next)
        setattr(self, lbl_attr, lbl)
        return bar