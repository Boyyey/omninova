from typing import Dict
import threading
import time


class Metrics:
	def __init__(self) -> None:
		self.counters: Dict[str, int] = {}
		self.gauges: Dict[str, float] = {}
		self.timings: Dict[str, float] = {}
		self.lock = threading.Lock()

	def inc(self, key: str, val: int = 1) -> None:
		with self.lock:
			self.counters[key] = self.counters.get(key, 0) + val

	def set_gauge(self, key: str, val: float) -> None:
		with self.lock:
			self.gauges[key] = val

	def record_time(self, key: str, seconds: float) -> None:
		with self.lock:
			self.timings[key] = self.timings.get(key, 0.0) + seconds

	def snapshot(self) -> Dict:
		with self.lock:
			return {
				"counters": dict(self.counters),
				"gauges": dict(self.gauges),
				"timings": dict(self.timings),
			}


METRICS = Metrics()
