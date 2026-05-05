import database


class StatsModel:
    """Encapsulates all statistics-related data access."""

    def get_stats(self):
        return database.get_stats()