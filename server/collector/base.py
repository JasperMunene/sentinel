class BaseCollector:
    def fetch_logs(self, minutes: int):
        raise NotImplementedError
