from typing import Callable
import time
from .metrics import METRICS


def timeit(metric_key: str) -> Callable:
	def deco(fn: Callable) -> Callable:
		def wrapper(*args, **kwargs):
			start = time.time()
			try:
				return fn(*args, **kwargs)
			finally:
				METRICS.record_time(metric_key, time.time() - start)
		return wrapper
	return deco
