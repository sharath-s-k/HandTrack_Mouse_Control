"""
Error Recovery and Retry Logic
Handles failures and retries across the system
"""

import asyncio
import logging
from typing import Callable, Optional, Dict, Any
from datetime import datetime, timedelta
import time

logger = logging.getLogger(__name__)

class RetryStrategy:
    """Retry strategy configuration"""
    
    def __init__(
        self,
        max_retries: int = 3,
        initial_delay: float = 0.1,
        max_delay: float = 2.0,
        exponential_base: float = 2.0,
        jitter: bool = True
    ):
        self.max_retries = max_retries
        self.initial_delay = initial_delay
        self.max_delay = max_delay
        self.exponential_base = exponential_base
        self.jitter = jitter
    
    def get_delay(self, attempt: int) -> float:
        """Calculate delay for retry attempt"""
        delay = self.initial_delay * (self.exponential_base ** attempt)
        delay = min(delay, self.max_delay)
        
        if self.jitter:
            import random
            delay = delay * (0.5 + random.random() * 0.5)
        
        return delay

class CircuitBreaker:
    """Circuit breaker pattern for service protection"""
    
    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout: float = 30.0,
        half_open_max_calls: int = 3
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.half_open_max_calls = half_open_max_calls
        
        self.failure_count = 0
        self.last_failure_time: Optional[datetime] = None
        self.state = "closed"  # closed, open, half_open
        self.half_open_calls = 0
    
    def record_success(self):
        """Record successful call"""
        if self.state == "half_open":
            self.half_open_calls += 1
            if self.half_open_calls >= self.half_open_max_calls:
                self.state = "closed"
                self.failure_count = 0
                self.half_open_calls = 0
                logger.info("Circuit breaker closed (recovered)")
        else:
            self.failure_count = 0
    
    def record_failure(self):
        """Record failed call"""
        self.failure_count += 1
        self.last_failure_time = datetime.utcnow()
        
        if self.state == "half_open":
            self.state = "open"
            self.half_open_calls = 0
            logger.warning("Circuit breaker opened (half-open failed)")
        elif self.failure_count >= self.failure_threshold:
            self.state = "open"
            logger.warning("Circuit breaker opened (threshold reached)")
    
    def can_attempt(self) -> bool:
        """Check if can attempt call"""
        if self.state == "closed":
            return True
        
        if self.state == "open":
            if self.last_failure_time:
                elapsed = (datetime.utcnow() - self.last_failure_time).total_seconds()
                if elapsed >= self.recovery_timeout:
                    self.state = "half_open"
                    self.half_open_calls = 0
                    logger.info("Circuit breaker half-open (recovery attempt)")
                    return True
            return False
        
        # half_open
        return True

async def retry_with_backoff(
    func: Callable,
    retry_strategy: Optional[RetryStrategy] = None,
    circuit_breaker: Optional[CircuitBreaker] = None,
    *args,
    **kwargs
) -> Any:
    """
    Retry function with exponential backoff and circuit breaker
    
    Args:
        func: Async function to retry
        retry_strategy: Retry configuration
        circuit_breaker: Circuit breaker instance
        *args, **kwargs: Arguments for func
    
    Returns:
        Function result
    
    Raises:
        Exception: If all retries fail
    """
    if retry_strategy is None:
        retry_strategy = RetryStrategy()
    
    last_exception = None
    
    for attempt in range(retry_strategy.max_retries):
        # Check circuit breaker
        if circuit_breaker and not circuit_breaker.can_attempt():
            raise Exception("Circuit breaker is open")
        
        try:
            result = await func(*args, **kwargs)
            
            # Record success
            if circuit_breaker:
                circuit_breaker.record_success()
            
            return result
            
        except Exception as e:
            last_exception = e
            logger.warning(f"Attempt {attempt + 1} failed: {e}")
            
            # Record failure
            if circuit_breaker:
                circuit_breaker.record_failure()
            
            # Don't retry on last attempt
            if attempt < retry_strategy.max_retries - 1:
                delay = retry_strategy.get_delay(attempt)
                await asyncio.sleep(delay)
    
    # All retries failed
    raise last_exception

class ErrorRecovery:
    """Error recovery manager"""
    
    def __init__(self):
        self.circuit_breakers: Dict[str, CircuitBreaker] = {}
        self.retry_strategies: Dict[str, RetryStrategy] = {}
    
    def get_circuit_breaker(self, service_name: str) -> CircuitBreaker:
        """Get or create circuit breaker for service"""
        if service_name not in self.circuit_breakers:
            self.circuit_breakers[service_name] = CircuitBreaker()
        return self.circuit_breakers[service_name]
    
    def get_retry_strategy(self, operation_name: str) -> RetryStrategy:
        """Get or create retry strategy for operation"""
        if operation_name not in self.retry_strategies:
            self.retry_strategies[operation_name] = RetryStrategy()
        return self.retry_strategies[operation_name]
    
    async def execute_with_recovery(
        self,
        func: Callable,
        service_name: str,
        operation_name: str,
        *args,
        **kwargs
    ) -> Any:
        """Execute function with error recovery"""
        circuit_breaker = self.get_circuit_breaker(service_name)
        retry_strategy = self.get_retry_strategy(operation_name)
        
        return await retry_with_backoff(
            func,
            retry_strategy,
            circuit_breaker,
            *args,
            **kwargs
        )

# Global error recovery instance
_error_recovery: Optional[ErrorRecovery] = None

def get_error_recovery() -> ErrorRecovery:
    """Get or create error recovery instance"""
    global _error_recovery
    if _error_recovery is None:
        _error_recovery = ErrorRecovery()
    return _error_recovery

