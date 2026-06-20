"""
Structured logging configuration using structlog.
"""
import sys
import structlog
from structlog.stdlib import Processor, BoundLogger
from structlog.stdlib import FilteredValuesLogger
from app.config import settings


class TimestampProcessor(Processor):
    """Add timestamp to log events."""
    
    def __call__(self, logger: BoundLogger, method: str, event: dict) -> dict:
        event["timestamp"] = __import__("datetime").datetime.utcnow().isoformat()
        return event


class LevelProcessor(Processor):
    """Add log level to events."""
    
    def __call__(self, logger: BoundLogger, method: str, event: dict) -> dict:
        event["level"] = event.get("level", "info")
        return event


class LoggerNameProcessor(Processor):
    """Add logger name to events."""
    
    def __call__(self, logger: BoundLogger, method: str, event: dict) -> dict:
        event["logger"] = event.get("logger", "unknown")
        return event


class LineNumberProcessor(Processor):
    """Add line number to log events."""
    
    def __call__(self, logger: BoundLogger, method: str, event: dict) -> dict:
        event["line"] = event.get("line", 0)
        return event


# Configure structlog
structlog.configure(
    processors=[
        TimestampProcessor(),
        LevelProcessor(),
        LoggerNameProcessor(),
        LineNumberProcessor(),
        structlog.processors.add_log_level,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.JSONRenderer()
    ],
    wrapper_class=FilteredValuesLogger,
    context_class=dict,
    logger_factory=structlog.PrintLoggerFactory(),
    cache_logger_on_first_use=True,
)


def get_logger(name: str = "app") -> BoundLogger:
    """
    Get a structured logger instance.
    
    Args:
        name: Logger name (default: "app")
    
    Returns:
        BoundLogger instance
    """
    return structlog.get_logger(name)


# Console handler for development
def setup_console_logging():
    """Setup console logging for development."""
    logger = get_logger()
    logger.info("Structured logging configured")


# File handler for production
def setup_file_logging(log_file: str = "logs/app.log"):
    """
    Setup file logging for production.
    
    Args:
        log_file: Path to log file
    """
    import os
    import logging
    
    # Create logs directory if needed
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    
    # Configure file handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(logging.Formatter(
        settings.log_format
    ))
    
    # Get root logger and add handler
    root_logger = logging.getLogger()
    root_logger.addHandler(file_handler)
    root_logger.setLevel(getattr(logging, settings.log_level.upper()))


# Initialize logging
if settings.app_env == "development":
    setup_console_logging()
else:
    setup_file_logging()
