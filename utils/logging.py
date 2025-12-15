import logging
import os

LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s - %(message)s"


def configure_logger(name: str = "voice_ai_core", level: str | int | None = None) -> logging.Logger:
    """Configure and return a console logger with a consistent format."""
    target_level = level or os.getenv("LOG_LEVEL", "INFO")
    numeric_level = logging.getLevelName(target_level) if isinstance(target_level, str) else target_level

    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter(LOG_FORMAT))
        logger.addHandler(handler)
        logger.propagate = False

    logger.setLevel(numeric_level)
    return logger

