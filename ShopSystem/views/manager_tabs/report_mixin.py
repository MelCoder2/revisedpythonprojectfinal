from PyQt6.QtWidgets import QFileDialog, QMessageBox


class ReportMixin:

    def on_export_sales_clicked(self):
        try:
            from_str       = self.sal_from.date().toString("yyyy-MM-dd")
            to_str         = self.sal_to.date().toString("yyyy-MM-dd")
            payment_method = (
                None if self.sales_payment_filter.currentText() == "All"
                else self.sales_payment_filter.currentText()
            )
            data, headers, total = self.report_controller.get_sales_data(from_str, to_str, payment_method)

            if not data:
                QMessageBox.information(self, "No Data", "No sales records found for the selected filters.")
                return

            fn, _ = QFileDialog.getSaveFileName(self, "Export Sales Report", "Sales_Report.pdf", "PDF (*.pdf)")
            if fn:
                ok, msg = self.pdf_renderer.export_table(
                    "Sales Report", headers, data, fn, total
                )
                QMessageBox.information(self, "Saved", msg) if ok else QMessageBox.warning(self, "Failed", msg)

        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def on_export_services_clicked(self):
        try:
            data, headers = self.report_controller.get_active_services_data()

            if not data:
                QMessageBox.information(self, "No Data", "There are no active services to export.")
                return

            fn, _ = QFileDialog.getSaveFileName(self, "Export Active Services", "Active_Services.pdf", "PDF (*.pdf)")
            if fn:
                ok, msg = self.pdf_renderer.export_table(
                    "Active Services Report", headers, data, fn
                )
                QMessageBox.information(self, "Saved", msg) if ok else QMessageBox.warning(self, "Failed", msg)

        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def on_export_history_clicked(self):
        try:
            from_str      = self.hist_from.date().toString("yyyy-MM-dd")
            to_str        = self.hist_to.date().toString("yyyy-MM-dd")
            status_filter = (
                None if self.hist_status_filter.currentText() == "All"
                else self.hist_status_filter.currentText()
            )
            data, headers, total = self.report_controller.get_history_data(from_str, to_str, status_filter)

            if not data:
                QMessageBox.information(self, "No Data", "No history records found for the selected filters.")
                return

            fn, _ = QFileDialog.getSaveFileName(self, "Export Service History", "Service_History.pdf", "PDF (*.pdf)")
            if fn:
                ok, msg = self.pdf_renderer.export_table(
                    "Service History Report", headers, data, fn, total,
                    dim_col=4, dim_value="Cancelled"
                )
                QMessageBox.information(self, "Saved", msg) if ok else QMessageBox.warning(self, "Failed", msg)

        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def on_export_summary_clicked(self):
        try:
            from_str = self.sal_from.date().toString("yyyy-MM-dd")
            to_str   = self.sal_to.date().toString("yyyy-MM-dd")

            (
                sales_data,   sales_headers,   sales_total,
                service_data, service_headers, service_total,
                grand_total,
            ) = self.report_controller.get_summary_data(from_str, to_str)

            if not sales_data and not service_data:
                QMessageBox.information(self, "No Data", "No records found for the selected date range.")
                return

            fn, _ = QFileDialog.getSaveFileName(self, "Export Summary Report", "Summary_Report.pdf", "PDF (*.pdf)")
            if fn:
                ok, msg = self.pdf_renderer.export_summary(
                    fn,
                    sales_data,   sales_headers,   sales_total,
                    service_data, service_headers, service_total,
                    grand_total,
                )
                QMessageBox.information(self, "Saved", msg) if ok else QMessageBox.warning(self, "Failed", msg)

        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))