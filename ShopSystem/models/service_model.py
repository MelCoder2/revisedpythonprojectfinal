import database


class ServiceModel:
    """Encapsulates all service-related data access."""

    def get_all(self):
        """Returns all services (pending/accepted) — 6-column layout."""
        return database.get_all_services_joined()

    def get_completed_cancelled(self, status_filter=None,
                                from_date=None, to_date=None):
        """
        Returns completed/cancelled services — 8-column layout:
        [0] service_id  [1] full_name    [2] service_type  [3] description
        [4] created_at  [5] completed_at [6] price         [7] status
        """
        return database.get_completed_cancelled_services(
            status_filter, from_date, to_date
        )

    def update_status(self, service_id, status):
        return database.update_service_status(service_id, status)