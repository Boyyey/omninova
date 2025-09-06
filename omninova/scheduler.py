from typing import Dict
import threading
from .jobs import JobQueue


class FairScheduler:
	def __init__(self, workers: int = 2):
		self.queues: Dict[str, JobQueue] = {}
		self.workers = workers
		self.lock = threading.Lock()

	def _get_queue(self, namespace: str) -> JobQueue:
		with self.lock:
			if namespace not in self.queues:
				self.queues[namespace] = JobQueue(num_workers=self.workers)
			return self.queues[namespace]

	def submit(self, namespace: str, func, *args, **kwargs) -> str:
		q = self._get_queue(namespace)
		return q.submit(func, *args, **kwargs)

	def get(self, namespace: str, job_id: str):
		q = self._get_queue(namespace)
		return q.get(job_id)
