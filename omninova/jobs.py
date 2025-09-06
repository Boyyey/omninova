from typing import Callable, Any, Dict, Optional
import threading
import queue
import uuid


class Job:
	def __init__(self, func: Callable[..., Any], args: tuple, kwargs: dict):
		self.id = str(uuid.uuid4())
		self.func = func
		self.args = args
		self.kwargs = kwargs
		self.status = "queued"
		self.result: Optional[Dict[str, Any]] = None
		self.error: Optional[str] = None


class JobQueue:
	def __init__(self, num_workers: int = 1):
		self.q: "queue.Queue[Job]" = queue.Queue()
		self.jobs: Dict[str, Job] = {}
		self.lock = threading.Lock()
		self.workers = [threading.Thread(target=self._worker, daemon=True) for _ in range(num_workers)]
		for w in self.workers:
			w.start()

	def submit(self, func: Callable[..., Any], *args, **kwargs) -> str:
		job = Job(func, args, kwargs)
		with self.lock:
			self.jobs[job.id] = job
		self.q.put(job)
		return job.id

	def get(self, job_id: str) -> Optional[Job]:
		with self.lock:
			return self.jobs.get(job_id)

	def _worker(self) -> None:
		while True:
			job: Job = self.q.get()
			try:
				job.status = "running"
				res = job.func(*job.args, **job.kwargs)
				job.result = res
				job.status = "completed"
			except Exception as e:
				job.error = str(e)
				job.status = "failed"
			finally:
				self.q.task_done()
