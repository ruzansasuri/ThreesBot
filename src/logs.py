
from datetime import datetime
from enum import IntEnum
import logging
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"


class LEVELS(IntEnum):
    DEBUG = logging.DEBUG
    INFO = logging.INFO
    WARNING = logging.WARNING
    ERROR = logging.ERROR


class Logs:
    """The game's debug log, and the only code that writes it. Silent until start() is called."""

    def __init__(self):
        self._logger = logging.getLogger("ThreesBot")    # the same logger every time
        if not self._logger.handlers:
            self._logger.addHandler(logging.NullHandler())

    def start(self, level=LEVELS.DEBUG):
        """Start a new log file for this run."""
        LOG_DIR.mkdir(exist_ok=True)
        path = LOG_DIR / f"{datetime.now():%Y-%m-%d_%H-%M-%S}.log"
        handler = logging.FileHandler(path, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        self._logger.addHandler(handler)
        self._logger.setLevel(level)

    def debug(self, msg):
        self._logger.debug(msg)

    def info(self, msg):
        self._logger.info(msg)

    def warning(self, msg):
        self._logger.warning(msg)

    def error(self, msg):
        self._logger.error(msg)
