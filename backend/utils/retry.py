"""
Retry utilities for external API calls with exponential backoff
"""

import asyncio
import logging
from typing import TypeVar, Callable, Optional, Tuple, Type
from functools import wraps

logger = logging.getLogger(__name__)

T = TypeVar('T')


def retry_with_backoff(
    max_retries: int = 3,
    initial_delay: float = 1.0,
    backoff_factor: float = 2.0,
    max_delay: float = 60.0,
    exceptions: Tuple[Type[Exception], ...] = (Exception,)
):
    """
    Decorator for retrying functions with exponential backoff

    Args:
        max_retries: Maximum number of retry attempts
        initial_delay: Initial delay in seconds before first retry
        backoff_factor: Multiplier for delay after each retry
        max_delay: Maximum delay between retries
        exceptions: Tuple of exception types to catch and retry

    Example:
        @retry_with_backoff(max_retries=3, exceptions=(ConnectionError, TimeoutError))
        def api_call():
            # Your API call here
            pass
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            delay = initial_delay
            last_exception = None

            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e

                    if attempt == max_retries:
                        logger.error(
                            f"{func.__name__} failed after {max_retries} retries: {e}",
                            exc_info=True
                        )
                        raise

                    logger.warning(
                        f"{func.__name__} failed (attempt {attempt + 1}/{max_retries}): {e}. "
                        f"Retrying in {delay}s..."
                    )

                    import time
                    time.sleep(delay)
                    delay = min(delay * backoff_factor, max_delay)

            # Should not reach here, but just in case
            raise last_exception

        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            delay = initial_delay
            last_exception = None

            for attempt in range(max_retries + 1):
                try:
                    return await func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e

                    if attempt == max_retries:
                        logger.error(
                            f"{func.__name__} failed after {max_retries} retries: {e}",
                            exc_info=True
                        )
                        raise

                    logger.warning(
                        f"{func.__name__} failed (attempt {attempt + 1}/{max_retries}): {e}. "
                        f"Retrying in {delay}s..."
                    )

                    await asyncio.sleep(delay)
                    delay = min(delay * backoff_factor, max_delay)

            # Should not reach here, but just in case
            raise last_exception

        # Return appropriate wrapper based on whether function is async
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper

    return decorator


class CircuitBreakerError(Exception):
    """Raised when circuit breaker is open"""
    pass


class CircuitBreaker:
    """
    Circuit breaker pattern implementation to prevent cascading failures

    States:
    - CLOSED: Normal operation, requests pass through
    - OPEN: Too many failures, requests fail immediately
    - HALF_OPEN: Testing if service recovered, limited requests allowed

    Example:
        circuit_breaker = CircuitBreaker(failure_threshold=5, timeout=60)

        @circuit_breaker
        def api_call():
            # Your API call here
            pass
    """

    def __init__(
        self,
        failure_threshold: int = 5,
        timeout: float = 60.0,
        success_threshold: int = 2
    ):
        """
        Args:
            failure_threshold: Number of failures before opening circuit
            timeout: Time in seconds before attempting to close circuit
            success_threshold: Number of successes to close circuit from half-open
        """
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.success_threshold = success_threshold

        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time: Optional[float] = None
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN

    def __call__(self, func: Callable) -> Callable:
        """Decorator to apply circuit breaker to a function"""

        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            if self.state == "OPEN":
                # Check if timeout has passed
                import time
                if self.last_failure_time and time.time() - self.last_failure_time >= self.timeout:
                    logger.info(f"Circuit breaker for {func.__name__} entering HALF_OPEN state")
                    self.state = "HALF_OPEN"
                    self.success_count = 0
                else:
                    logger.warning(f"Circuit breaker for {func.__name__} is OPEN")
                    raise CircuitBreakerError(
                        f"Circuit breaker is open for {func.__name__}. "
                        f"Service temporarily unavailable."
                    )

            try:
                result = await func(*args, **kwargs)

                # Success - update state
                if self.state == "HALF_OPEN":
                    self.success_count += 1
                    if self.success_count >= self.success_threshold:
                        logger.info(f"Circuit breaker for {func.__name__} is now CLOSED")
                        self.state = "CLOSED"
                        self.failure_count = 0

                return result

            except Exception as e:
                # Failure - update state
                self.failure_count += 1
                import time
                self.last_failure_time = time.time()

                if self.state == "HALF_OPEN":
                    logger.warning(f"Circuit breaker for {func.__name__} reopening")
                    self.state = "OPEN"
                elif self.failure_count >= self.failure_threshold:
                    logger.error(
                        f"Circuit breaker for {func.__name__} opening after "
                        f"{self.failure_count} failures"
                    )
                    self.state = "OPEN"

                raise

        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            if self.state == "OPEN":
                # Check if timeout has passed
                import time
                if self.last_failure_time and time.time() - self.last_failure_time >= self.timeout:
                    logger.info(f"Circuit breaker for {func.__name__} entering HALF_OPEN state")
                    self.state = "HALF_OPEN"
                    self.success_count = 0
                else:
                    logger.warning(f"Circuit breaker for {func.__name__} is OPEN")
                    raise CircuitBreakerError(
                        f"Circuit breaker is open for {func.__name__}. "
                        f"Service temporarily unavailable."
                    )

            try:
                result = func(*args, **kwargs)

                # Success - update state
                if self.state == "HALF_OPEN":
                    self.success_count += 1
                    if self.success_count >= self.success_threshold:
                        logger.info(f"Circuit breaker for {func.__name__} is now CLOSED")
                        self.state = "CLOSED"
                        self.failure_count = 0

                return result

            except Exception as e:
                # Failure - update state
                self.failure_count += 1
                import time
                self.last_failure_time = time.time()

                if self.state == "HALF_OPEN":
                    logger.warning(f"Circuit breaker for {func.__name__} reopening")
                    self.state = "OPEN"
                elif self.failure_count >= self.failure_threshold:
                    logger.error(
                        f"Circuit breaker for {func.__name__} opening after "
                        f"{self.failure_count} failures"
                    )
                    self.state = "OPEN"

                raise

        # Return appropriate wrapper
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
