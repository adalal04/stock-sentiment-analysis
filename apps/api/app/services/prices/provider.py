from abc import ABC, abstractmethod
from datetime import date


class PriceProvider(ABC):
    @abstractmethod
    def fetch_daily(self, symbol: str, start_date: date, end_date: date) -> list[dict]:
        raise NotImplementedError
