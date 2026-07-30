"""
Centralized logging configuration.

Uses loguru for structured, rotating, leveled logs. Every module imports
`logger` from here rather than calling `logging.getLogger` directly, so log
format/sinks stay consistent across the whole codebase.
"""
import os
import sys

from loguru import logger

from app.core.config import settings

os.makedirs(settings.LOG_DIR, exist_ok=True)

logger.remove()  # remove default handler

# Console sink - human readable, colorized
logger.add(
    sys.stdout,
    level=settings.LOG_LEVEL,
    format=(
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
        "<level>{message}</level>"
    ),
)

# File sink - rotated daily, retained 14 days, JSON for log aggregation tools
logger.add(
    os.path.join(settings.LOG_DIR, "app.log"),
    level=settings.LOG_LEVEL,
    rotation="00:00",
    retention="14 days",
    compression="zip",
    serialize=True,
    backtrace=False,
    diagnose=False,
)

# Dedicated sink for errors, useful for alerting pipelines
logger.add(
    os.path.join(settings.LOG_DIR, "errors.log"),
    level="ERROR",
    rotation="10 MB",
    retention="30 days",
)

__all__ = ["logger"]
