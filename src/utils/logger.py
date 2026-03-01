import logging
import os
from datetime import datetime
import re


class TestLogger:
    """
    Test logger:
    - Folder per date (YYYY-MM-DD)
    - File name: <test_name>_HH-MM-SS.log
    - Logs to file and console
    """

    def __init__(self, test_name: str, level=logging.DEBUG):
        self.test_name = self._sanitize_name(test_name)
        self.logger = self._create_logger(level)

    @staticmethod
    def _sanitize_name(name: str) -> str:
        """Allow only safe filename characters."""
        return re.sub(r"[^A-Za-z0-9_.-]", "_", name)

    def _create_logger(self, level: int) -> logging.Logger:
        now = datetime.now()
        today = now.strftime("%Y-%m-%d")
        current_time = now.strftime("%H-%M-%S")

        # Create directory per date
        log_dir = os.path.join("results", "logs", today)
        os.makedirs(log_dir, exist_ok=True)

        # File name includes test name and time
        log_file = os.path.join(
            log_dir,
            f"{self.test_name}_{current_time}.log"
        )

        logger = logging.getLogger(f"test_{self.test_name}")
        logger.setLevel(level)
        logger.handlers.clear()

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)

        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)

        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

        return logger

    # Convenience methods
    def info(self, message: str):
        self.logger.info(message)

    def debug(self, message: str):
        self.logger.debug(message)

    def warning(self, message: str):
        self.logger.warning(message)

    def error(self, message: str):
        self.logger.error(message)