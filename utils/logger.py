import logging
import sys
from typing import Optional
from config import get_settings


class Logger:
    _instance: Optional["Logger"] = None
    _logger: Optional[logging.Logger] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def setup(self):
        if self._logger is None:
            settings = get_settings()
            self._logger = logging.getLogger("prime_trade")
            self._logger.setLevel(getattr(logging, settings.LOG_LEVEL))

            if not self._logger.handlers:
                handler = logging.StreamHandler(sys.stdout)
                handler.setLevel(getattr(logging, settings.LOG_LEVEL))

                formatter = logging.Formatter(
                    "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
                )
                handler.setFormatter(formatter)
                self._logger.addHandler(handler)

    def debug(self, message: str):
        self.setup()
        self._logger.debug(message)

    def info(self, message: str):
        self.setup()
        self._logger.info(message)

    def warning(self, message: str):
        self.setup()
        self._logger.warning(message)

    def error(self, message: str):
        self.setup()
        self._logger.error(message)

    def critical(self, message: str):
        self.setup()
        self._logger.critical(message)


logger = Logger()
