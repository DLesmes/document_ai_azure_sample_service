"""Performance monitoring utilities."""

import logging
import time
from functools import wraps
from typing import Any, Callable, TypeVar

logger = logging.getLogger(__name__)

F = TypeVar('F', bound=Callable[..., Any])


def timing_decorator(func: F) -> F:
    """
    Decorator that logs the execution time of a function.

    Logs function name and elapsed time in milliseconds at INFO level.

    Example:
        @timing_decorator
        def process_document():
            # ... processing logic
            pass

        # Logs: "Function 'process_document' completed in 1234.56ms"
    """
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start_time = time.perf_counter()
        try:
            result = func(*args, **kwargs)
            return result
        finally:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            logger.info(f"Function '{func.__name__}' completed in {elapsed_ms:.2f}ms")

    return wrapper  # type: ignore
