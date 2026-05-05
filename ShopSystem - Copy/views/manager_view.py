# views/manager_view.py
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QStackedWidget, QFrame, QLineEdit, QDateEdit, QAbstractItemView,
    QTableWidget, QTableWidgetItem, QHeaderView
)
from PyQt6.QtCore import Qt, QTimer, QDate, QSize
from PyQt6.QtGui import QColor, QFont, QCursor
import qtawesome as qta

import matplotlib
matplotlib.use("QtAgg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas

from controllers.manager_controller import ManagerController
from .manager_dialogs import StatDetailDialog
from .manager_tabs import InventoryMixin, ServicesMixin, HistoryMixin, SalesMixin

# ── Shared colour palette (matches the app's teal/slate theme) ──────────────
_PALETTE   = ["#009688", "#14b8a6", "#0f766e", "#2dd4bf", "#5eead4",
               "#99f6e4", "#ccfbf1", "#f0fdfa"]
_DANGER    = "#ef4444"
_WARNING   = "#f59e0b"
_SUCCESS   = "#10b981"
_INFO      = "#3b82f6"
_PURPLE    = "#8b5cf6"
_BG        = "#f8fafc"
_TEXT      = "#1e293b"
_GRID      = "#e2e8f0"


def _apply_chart_style(ax, fig):
    """Common style applied to every embedded chart."""
    fig.patch.set_facecolor(_BG)
    ax.set_facecolor(_BG)
    ax.tick_params(colors=_TEXT, labelsize=9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(_GRID)
    ax.spines["bottom"].set_color(_GRID)
    ax.yaxis.label.set_color(_TEXT)
    ax.xaxis.label.set_color(_TEXT)
    ax.title.set_color(_TEXT)


class ManagerView(
    QMainWindow,
    InventoryMixin,
    ServicesMixin,
    HistoryMixin,
    SalesMixin,
):
    """
    PURE VIEW - Main manager window.
    No business logic - everything delegated to controller.
    """

    def __init__(self):
        super().__init__()
        self.controller = ManagerController()

        self.setWindowTitle("Manager Window")
        self.resize(1200, 800)

        self.current_sales_page    = 0
        self.sales_per_page        = 10
        self.current_services_page = 0
        self.services_per_page     = 10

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

        content_v.addWidget(self._build_header())
        content_v.addWidget(self._build_stat_row())

        self.stack = QStackedWidget()
        self.stack.setStyleSheet("background: #f1f5f9;")
        content_v.addWidget(self.stack, stretch=1)

        root_layout.addWidget(content_wrapper, stretch=1)

        self.init_inventory_tab()   # index 0
        self.init_services_tab()    # index 1
        self.init_history_tab()     # index 2
        self.init_sales_tab()       # index 3

        self._switch_page(0, self._nav_buttons[0])
        QTimer.singleShot(100, self.refresh_all)

    # ================================================================= #
    #  SIDEBAR
    # ================================================================= #

    def _build_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setFixedWidth(280)
        sidebar.setStyleSheet(
            "QFrame { background-color: #1e293b; border-right: 1px solid #0f172a; }"
        )
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.nav_items = [
            ("  Inventory",                     0, "fa5s.boxes"),
            ("  Pending Services",              1, "fa5s.tools"),
            ("  Completed/Cancelled Services",  2, "fa5s.history"),
            ("  Sales Report",                  3, "fa5s.chart-line"),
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
        footer.setStyleSheet(
            "QFrame { background: #1e293b; border: none; border-top: 1px solid #334155; }"
        )
        fl = QVBoxLayout(footer)
        fl.setContentsMargins(14, 12, 14, 14)
        fl.setSpacing(6)

        lbl_style  = "font-size: 11px; color: #64748b; background: transparent; border: none;"
        name_style = "font-size: 12px; font-weight: 700; color: #94a3b8; background: transparent; border: none;"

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

    # ================================================================= #
    #  HEADER BAR
    # ================================================================= #

    def _build_header(self) -> QWidget:
        bar = QWidget()
        bar.setFixedHeight(80)
        bar.setStyleSheet("background: white; border-bottom: 1px solid #e2e8f0;")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(30, 0, 30, 0)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        title_col.addWidget(QLabel(
            "Manager Dashboard",
            styleSheet="font-size: 24px; font-weight: bold; color: #1e293b; background: none; border: none;"
        ))
        title_col.addWidget(QLabel(
            "Manage inventory & services.",
            styleSheet="color: #64748b; font-size: 14px; background: none; border: none;"
        ))

        self.btn_profile = QPushButton("  Store Manager")
        self.btn_profile.setIcon(qta.icon("fa5s.user", color="#334155"))
        self.btn_profile.setIconSize(QSize(16, 16))
        self.btn_profile.setStyleSheet(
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
        layout.addWidget(self.btn_profile)
        layout.addWidget(logout)
        return bar

    def on_logout_clicked(self):
        from views.login_view import LoginView
        self.login_window = LoginView()
        self.login_window.show()
        self.close()

    # ================================================================= #
    #  STAT CARDS ROW
    # ================================================================= #

    def _build_stat_row(self) -> QWidget:
        wrapper = QWidget()
        wrapper.setStyleSheet("background: #f1f5f9; border: none;")
        layout = QHBoxLayout(wrapper)
        layout.setContentsMargins(30, 20, 30, 10)
        layout.setSpacing(16)

        self.c1, self.l1 = self._stat_card("Total Revenue", "fa5s.coins",   "#10b981", self.show_revenue_details)
        self.c2, self.l2 = self._stat_card("Total Orders",  "fa5s.receipt", "#3b82f6", self.show_orders_details)
        self.c3, self.l3 = self._stat_card("Stock Count",   "fa5s.boxes",   "#f59e0b", self.show_stock_details)
        self.c4, self.l4 = self._stat_card("Customers",     "fa5s.users",   "#8b5cf6", self.show_customers_details)

        for card in [self.c1, self.c2, self.c3, self.c4]:
            layout.addWidget(card)
        return wrapper

    def _stat_card(self, title, icon_name, color, click_handler):
        f = QFrame()
        f.setStyleSheet(f"""
            QFrame {{ background-color: white; border-radius: 12px;
                      border: 1px solid #cbd5e1; border-left: 5px solid {color}; }}
            QFrame:hover {{ background-color: #f8fafc;
                            border: 1px solid #94a3b8; border-left: 5px solid {color}; }}
        """)
        f.setFixedHeight(90)
        f.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        f.mousePressEvent = lambda event: click_handler()

        l = QVBoxLayout(f)
        l.setContentsMargins(18, 12, 18, 12)

        title_row = QHBoxLayout()
        title_row.setSpacing(6)
        icon_lbl = QLabel()
        icon_lbl.setPixmap(qta.icon(icon_name, color=color).pixmap(QSize(16, 16)))
        icon_lbl.setStyleSheet("background: transparent; border: none;")
        t = QLabel(title)
        t.setStyleSheet(
            "color: #64748b; font-weight: bold; border: none; background: transparent; font-size: 12px;"
        )
        title_row.addWidget(icon_lbl)
        title_row.addWidget(t)
        title_row.addStretch()

        v = QLabel("0")
        v.setStyleSheet(
            "color: #1e293b; font-size: 24px; font-weight: 900; border: none; background: transparent;"
        )
        l.addLayout(title_row)
        l.addWidget(v)
        return f, v

    # ================================================================= #
    #  CHART HELPERS
    # ================================================================= #

    def _make_canvas(self, figsize=(4.5, 3.2)) -> tuple:
        """Return (fig, ax, FigureCanvas widget)."""
        fig, ax = plt.subplots(figsize=figsize)
        canvas = FigureCanvas(fig)
        canvas.setStyleSheet("background: transparent;")
        return fig, ax, canvas

    def _make_donut(self, labels, values, colors, title=""):
        """Donut / pie chart embedded in a QWidget."""
        values = [float(v) for v in values]
        fig, ax, canvas = self._make_canvas(figsize=(4.2, 3.4))
        _apply_chart_style(ax, fig)

        total = sum(values) or 1
        wedge_props = dict(width=0.52, edgecolor="white", linewidth=2)
        wedges, _ = ax.pie(
            values, labels=None, colors=colors,
            wedgeprops=wedge_props, startangle=90
        )
        # Centre label
        ax.text(0, 0, f"{total:,.0f}", ha="center", va="center",
                fontsize=13, fontweight="bold", color=_TEXT)

        legend_patches = [
            mpatches.Patch(color=c, label=f"{l}  ({v/total*100:.1f}%)")
            for l, v, c in zip(labels, values, colors)
        ]
        ax.legend(handles=legend_patches, loc="lower center",
                  bbox_to_anchor=(0.5, -0.08), ncol=2,
                  frameon=False, fontsize=8.5)
        ax.set_title(title, fontsize=11, fontweight="bold", pad=10, color=_TEXT)
        fig.tight_layout(pad=1.2)
        return canvas

    def _make_hbar(self, labels, values, colors, title="", xlabel=""):
        """Horizontal bar chart embedded in a QWidget."""
        values = [float(v) for v in values]
        fig, ax, canvas = self._make_canvas(figsize=(4.8, max(2.8, len(labels) * 0.48 + 0.8)))
        _apply_chart_style(ax, fig)

        y_pos = range(len(labels))
        bars  = ax.barh(list(y_pos), values,
                        color=colors if isinstance(colors, list) else [colors] * len(values),
                        height=0.55, edgecolor="white", linewidth=0.8)

        # Value labels on bars
        for bar, val in zip(bars, values):
            ax.text(bar.get_width() + max(values) * 0.01, bar.get_y() + bar.get_height() / 2,
                    f"{val:,.0f}", va="center", fontsize=8, color=_TEXT)

        ax.set_yticks(list(y_pos))
        ax.set_yticklabels(labels, fontsize=8.5)
        ax.set_xlabel(xlabel, fontsize=9)
        ax.set_title(title, fontsize=11, fontweight="bold", pad=8, color=_TEXT)
        ax.set_xlim(0, max(values) * 1.18 if values else 1)
        ax.grid(axis="x", color=_GRID, linewidth=0.7)
        ax.invert_yaxis()
        fig.tight_layout(pad=1.2)
        return canvas

    # ================================================================= #
    #  STAT DETAIL DIALOGS  
    # ================================================================= #

    def show_revenue_details(self):
        breakdown    = self.controller.get_revenue_breakdown()
        total_rev    = sum(a for _, a in breakdown)
        labels       = [s for s, _ in breakdown]
        values       = [a for _, a in breakdown]
        colors_pie   = [_SUCCESS, "#14b8a6"]

        # ── Chart ──
        chart = self._make_donut(labels, values, colors_pie, "Revenue Split")

        # ── Table ──
        table = self._make_stat_table(["Source", "Amount", "Percentage"])
        for source, amount in breakdown:
            r = table.rowCount(); table.insertRow(r); table.setRowHeight(r, 50)
            pct = (amount / total_rev * 100) if total_rev else 0
            for c, v in enumerate([source, f"₱{amount:,.2f}", f"{pct:.1f}%"]):
                i = QTableWidgetItem(v)
                i.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                table.setItem(r, c, i)

        # ── Layout ──
        content = QWidget()
        body    = QHBoxLayout(content)
        body.setSpacing(20)

        left = QVBoxLayout()
        left.addWidget(QLabel("Revenue Breakdown",
                               styleSheet="font-size:16px;font-weight:bold;color:#1e293b;"))
        left.addWidget(chart)
        left.addWidget(QLabel(f"Total: ₱{total_rev:,.2f}",
                               styleSheet="font-size:18px;font-weight:900;color:#10b981;"))
        left.addStretch()

        right = QVBoxLayout()
        right.addWidget(table)

        body.addLayout(left, 2)
        body.addLayout(right, 3)

        dlg = StatDetailDialog(self, "Revenue Details", content)
        dlg.showMaximized()
        dlg.exec()

    def show_orders_details(self):
        breakdown   = self.controller.get_orders_breakdown()
        total_ord   = sum(c for _, c in breakdown)
        labels      = [s for s, _ in breakdown]
        values      = [c for _, c in breakdown]
        bar_colors  = [_INFO, _SUCCESS, _WARNING, _DANGER]

        # ── Chart ──
        chart = self._make_hbar(labels, values, bar_colors,
                                title="Orders by Category", xlabel="Count")

        # ── Table ──
        table = self._make_stat_table(["Category", "Count", "Percentage"])
        for cat, count in breakdown:
            r = table.rowCount(); table.insertRow(r); table.setRowHeight(r, 50)
            pct = (count / total_ord * 100) if total_ord else 0
            for c, v in enumerate([cat, str(count), f"{pct:.1f}%"]):
                i = QTableWidgetItem(v)
                i.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                table.setItem(r, c, i)

        # ── Layout ──
        content = QWidget()
        body    = QHBoxLayout(content)
        body.setSpacing(20)

        left = QVBoxLayout()
        left.addWidget(QLabel("Orders Overview",
                               styleSheet="font-size:16px;font-weight:bold;color:#1e293b;"))
        left.addWidget(chart)
        left.addWidget(QLabel(f"Total Orders: {total_ord}",
                               styleSheet="font-size:18px;font-weight:900;color:#3b82f6;"))
        left.addStretch()

        right = QVBoxLayout()
        right.addWidget(table)

        body.addLayout(left, 2)
        body.addLayout(right, 3)

        dlg = StatDetailDialog(self, "Orders Details", content)
        dlg.showMaximized()
        dlg.exec()

    def show_stock_details(self):
        products = self.controller.get_all_products()
        all_product_data = [(p[5], p[2], p[1], p[4]) for p in products]
        total_stock     = sum(p[4] for p in products)
        low_stock_count = len([p for p in products if p[4] <= 5])

        # Top-15 products for chart, sorted by stock asc (low stock first)
        sorted_prods  = sorted(all_product_data, key=lambda x: x[3])[:15]
        chart_labels  = [name[:18] for _, name, _, _ in sorted_prods]
        chart_values  = [stock for _, _, _, stock in sorted_prods]
        chart_colors  = [_DANGER if s <= 5 else _SUCCESS for s in chart_values]

        chart = self._make_hbar(chart_labels, chart_values, chart_colors,
                                title="Stock Levels (bottom 15)", xlabel="Units")

        # ── Search + Table ──
        search_input = self._make_search_bar("🔍 Search products...")
        table = self._make_stat_table(["Category", "Product Name", "Code", "Stock"])

        def populate_table(search_text=""):
            table.setRowCount(0)
            filtered = [
                (cat, name, code, stock) for cat, name, code, stock in all_product_data
                if (search_text.lower() in name.lower()
                    or search_text.lower() in code.lower()
                    or search_text.lower() in cat.lower())
            ]
            filtered.sort(key=lambda x: (x[0], x[1]))
            for cat, name, code, stock in filtered:
                r = table.rowCount(); table.insertRow(r); table.setRowHeight(r, 50)
                cat_item = QTableWidgetItem(cat)
                cat_item.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                cat_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                table.setItem(r, 0, cat_item)
                for col, val in enumerate([name, code], start=1):
                    i = QTableWidgetItem(str(val))
                    i.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    table.setItem(r, col, i)
                s_item = QTableWidgetItem(str(stock))
                s_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if stock <= 5:
                    s_item.setForeground(QColor(_DANGER))
                    s_item.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                else:
                    s_item.setForeground(QColor(_SUCCESS))
                table.setItem(r, 3, s_item)

        search_input.textChanged.connect(populate_table)
        populate_table()

        # ── Layout ──
        content = QWidget()
        body    = QHBoxLayout(content)
        body.setSpacing(20)

        left = QVBoxLayout()
        left.addWidget(QLabel("Inventory Status",
                               styleSheet="font-size:16px;font-weight:bold;color:#1e293b;"))
        left.addWidget(chart)
        # Legend
        legend_row = QHBoxLayout()
        for color, label in [(_SUCCESS, "OK"), (_DANGER, "Low Stock (≤5)")]:
            dot = QLabel("●")
            dot.setStyleSheet(f"color:{color}; font-size:14px; border:none;")
            lbl = QLabel(label)
            lbl.setStyleSheet("font-size:12px; color:#334155; border:none;")
            legend_row.addWidget(dot)
            legend_row.addWidget(lbl)
            legend_row.addSpacing(12)
        legend_row.addStretch()
        left.addLayout(legend_row)
        left.addWidget(QLabel(f"Total: {total_stock} units  |  Low stock: {low_stock_count}",
                               styleSheet="font-size:14px;font-weight:bold;color:#f59e0b;"))
        left.addStretch()

        right = QVBoxLayout()
        right.addWidget(QLabel("All Products",
                                styleSheet="font-size:14px;font-weight:bold;color:#1e293b;"))
        right.addWidget(search_input)
        right.addWidget(table)

        body.addLayout(left, 2)
        body.addLayout(right, 3)

        dlg = StatDetailDialog(self, "Stock Details", content)
        dlg.showMaximized()
        dlg.exec()

    def show_customers_details(self):
        customers    = self.controller.get_customer_activity()
        sorted_custs = sorted(customers.items(), key=lambda x: (-x[1]["spent"], x[0]))
        total_custs  = len(customers)

        # Top-10 by spend for chart
        top10        = sorted_custs[:10]
        chart_labels = [name[:20] for name, _ in top10]
        chart_values = [data["spent"] for _, data in top10]
        bar_colors   = [_PALETTE[i % len(_PALETTE)] for i in range(len(top10))]

        chart = self._make_hbar(chart_labels, chart_values, bar_colors,
                                title="Top 10 Customers by Spending", xlabel="₱ Spent")

        # ── Search + Table ──
        search_input = self._make_search_bar("🔍 Search customers...")
        table = self._make_stat_table(["Customer", "Total Orders", "Total Spent"])

        def populate_table(search_text=""):
            table.setRowCount(0)
            for customer, data in sorted_custs:
                if search_text.lower() in customer.lower():
                    r = table.rowCount(); table.insertRow(r); table.setRowHeight(r, 50)
                    for c, v in enumerate([customer, str(data["orders"]), f"₱{data['spent']:,.2f}"]):
                        i = QTableWidgetItem(v)
                        i.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                        table.setItem(r, c, i)

        search_input.textChanged.connect(populate_table)
        populate_table()

        # ── Layout ──
        content = QWidget()
        body    = QHBoxLayout(content)
        body.setSpacing(20)

        left = QVBoxLayout()
        left.addWidget(QLabel("Customer Activity",
                               styleSheet="font-size:16px;font-weight:bold;color:#1e293b;"))
        left.addWidget(chart)
        left.addWidget(QLabel(f"Total Customers: {total_custs}",
                               styleSheet="font-size:18px;font-weight:900;color:#8b5cf6;"))
        left.addStretch()

        right = QVBoxLayout()
        right.addWidget(QLabel("All Customers",
                                styleSheet="font-size:14px;font-weight:bold;color:#1e293b;"))
        right.addWidget(search_input)
        right.addWidget(table)

        body.addLayout(left, 2)
        body.addLayout(right, 3)

        dlg = StatDetailDialog(self, "Customer Details", content)
        dlg.showMaximized()
        dlg.exec()

    # ================================================================= #
    #  SHARED UI HELPERS
    # ================================================================= #

    def _make_page(self) -> tuple:
        page = QWidget()
        page.setStyleSheet("background: #f1f5f9;")
        inner = QVBoxLayout(page)
        inner.setContentsMargins(30, 20, 30, 20)
        inner.setSpacing(16)
        return page, inner

    def _make_stat_table(self, headers):
        table = QTableWidget(0, len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setAlternatingRowColors(True)
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        table.setShowGrid(False)
        table.setStyleSheet("""
            QTableWidget { border: 1px solid #e2e8f0; border-radius: 8px;
                           background-color: white; outline: none; gridline-color: transparent; }
            QTableWidget::item { border: none; padding: 10px; }
            QHeaderView::section { background-color: #f8fafc; padding: 12px; border: none;
                                   border-bottom: 2px solid #e2e8f0; font-weight: bold; color: #1e293b; }
        """)
        return table

    def _make_search_bar(self, placeholder="🔍 Search..."):
        si = QLineEdit()
        si.setPlaceholderText(placeholder)
        si.setFixedHeight(40)
        si.setStyleSheet("""
            QLineEdit { background: white; border: 1px solid #e2e8f0; border-radius: 6px;
                        padding: 10px; font-size: 14px; }
            QLineEdit:focus { border: 2px solid #009688; outline: none; }
        """)
        return si

    def _make_page_controls(self, lbl_attr, prev_slot, next_slot,
                            export_slot=None, export_label="  Export PDF"):
        btn_style = """
            QPushButton { background: white; border: 1px solid #cbd5e1; border-radius: 6px;
                          color: #475569; font-weight: bold; }
            QPushButton:hover { background: #f1f5f9; }
            QPushButton:disabled { background: #f8fafc; color: #cbd5e1; }
        """
        layout = QHBoxLayout()

        btn_prev = QPushButton("  Previous")
        btn_prev.setIcon(qta.icon("fa5s.chevron-left", color="#475569"))
        btn_prev.setIconSize(QSize(12, 12))
        btn_prev.setFixedWidth(120)
        btn_prev.setFixedHeight(40)
        btn_prev.setStyleSheet(btn_style)
        btn_prev.clicked.connect(prev_slot)

        lbl = QLabel("Page 1 of 1")
        lbl.setStyleSheet("font-weight: bold; color: #334155; border: none;")
        setattr(self, lbl_attr, lbl)

        btn_next = QPushButton("  Next")
        btn_next.setIcon(qta.icon("fa5s.chevron-right", color="#475569"))
        btn_next.setIconSize(QSize(12, 12))
        btn_next.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        btn_next.setFixedWidth(120)
        btn_next.setFixedHeight(40)
        btn_next.setStyleSheet(btn_style)
        btn_next.clicked.connect(next_slot)

        layout.addWidget(btn_prev)
        layout.addWidget(lbl)
        layout.addWidget(btn_next)
        layout.addStretch()

        if export_slot:
            bp = QPushButton(export_label)
            bp.setIcon(qta.icon("fa5s.file-export", color="white"))
            bp.setIconSize(QSize(14, 14))
            bp.setFixedWidth(150)
            bp.setFixedHeight(40)
            bp.setStyleSheet("""
                QPushButton { background: #009688; color: white; border-radius: 6px; font-weight: bold; }
                QPushButton:hover { background: #00796b; }
            """)
            bp.clicked.connect(export_slot)
            layout.addWidget(bp)

        return layout, btn_prev, btn_next

    def _make_date_filter_bar(self, from_attr, to_attr, apply_slot, clear_slot):
        bar = QHBoxLayout()
        bar.setSpacing(10)

        _ls = ("font-weight: bold; color: #334155; font-size: 13px; "
               "border: none; background: transparent;")
        _ds = """
            QDateEdit {
                background: white; border: 1px solid #cbd5e1; border-radius: 6px;
                padding: 5px 8px; color: #334155; font-size: 13px;
            }
            QDateEdit:focus { border: 2px solid #009688; }
        """

        bar.addWidget(QLabel("From:", styleSheet=_ls))
        from_edit = QDateEdit()
        from_edit.setDate(QDate.currentDate().addMonths(-1))
        from_edit.setCalendarPopup(True)
        from_edit.setDisplayFormat("yyyy-MM-dd")
        from_edit.setFixedSize(120, 36)
        from_edit.setStyleSheet(_ds)
        setattr(self, from_attr, from_edit)
        bar.addWidget(from_edit)

        bar.addWidget(QLabel("To:", styleSheet=_ls))
        to_edit = QDateEdit()
        to_edit.setDate(QDate.currentDate())
        to_edit.setCalendarPopup(True)
        to_edit.setDisplayFormat("yyyy-MM-dd")
        to_edit.setFixedSize(120, 36)
        to_edit.setStyleSheet(_ds)
        setattr(self, to_attr, to_edit)
        bar.addWidget(to_edit)

        btn_apply = QPushButton("  Apply Filter")
        btn_apply.setIcon(qta.icon("fa5s.search", color="white"))
        btn_apply.setIconSize(QSize(13, 13))
        btn_apply.setFixedSize(130, 36)
        btn_apply.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_apply.setStyleSheet("""
            QPushButton { background-color: #009688; color: white; border: none;
                          border-radius: 6px; font-weight: bold; font-size: 13px; }
            QPushButton:hover { background-color: #00796b; }
        """)
        btn_apply.clicked.connect(apply_slot)
        bar.addWidget(btn_apply)

        btn_clear = QPushButton("  Reset")
        btn_clear.setIcon(qta.icon("fa5s.undo", color="#b91c1c"))
        btn_clear.setIconSize(QSize(13, 13))
        btn_clear.setFixedSize(100, 36)
        btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_clear.setStyleSheet("""
            QPushButton { background-color: #fee2e2; border: 1px solid #fecaca;
                          border-radius: 6px; color: #b91c1c; font-weight: bold; font-size: 13px; }
            QPushButton:hover { background-color: #fca5a5; color: #7f1d1d; }
        """)
        btn_clear.clicked.connect(clear_slot)
        bar.addWidget(btn_clear)

        bar.addStretch()
        return bar

    # ================================================================= #
    #  REFRESH METHODS
    # ================================================================= #

    def refresh_all(self):
        self.refresh_stats()
        self.refresh_inventory()
        self.refresh_services()
        self.refresh_history()
        self.refresh_sales()

        if hasattr(self, 'filter_cat'):
            categories   = self.controller.get_categories()
            current_text = self.filter_cat.currentText()
            self.filter_cat.blockSignals(True)
            self.filter_cat.clear()
            self.filter_cat.addItem("All Categories")
            self.filter_cat.addItems(categories)
            if current_text in categories or current_text == "All Categories":
                self.filter_cat.setCurrentText(current_text)
            self.filter_cat.blockSignals(False)

    def refresh_stats(self):
        try:
            rev, orders, stk, custs = self.controller.get_stats()
            self.l1.setText(f"₱{rev:,.2f}")
            self.l2.setText(str(orders))
            self.l3.setText(str(stk))
            self.l4.setText(str(custs))
            self.ic.setText(self.controller.get_next_product_code())
        except Exception as e:
            print("Stats Error:", e)