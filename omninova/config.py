from typing import Optional
import os
from pydantic import BaseModel


class AppConfig(BaseModel):
	api_host: str = "0.0.0.0"
	api_port: int = 8000
	debug: bool = True
	max_frames: int = 120
	use_midas: bool = True
	use_sam: bool = False
	jobs_workers: int = 2
	telemetry_enabled: bool = False
	metrics_enabled: bool = True
	cache_dir: str = os.path.join(os.path.expanduser("~"), ".omninova_cache")

	@classmethod
	def from_env(cls) -> "AppConfig":
		return cls(
			api_host=os.getenv("OMNINOVA_API_HOST", "0.0.0.0"),
			api_port=int(os.getenv("OMNINOVA_API_PORT", "8000")),
			debug=os.getenv("OMNINOVA_DEBUG", "true").lower() in ("1", "true", "yes"),
			max_frames=int(os.getenv("OMNINOVA_MAX_FRAMES", "120")),
			use_midas=os.getenv("OMNINOVA_USE_MIDAS", "true").lower() in ("1", "true", "yes"),
			use_sam=os.getenv("OMNINOVA_USE_SAM", "false").lower() in ("1", "true", "yes"),
			jobs_workers=int(os.getenv("OMNINOVA_JOBS_WORKERS", "2")),
			telemetry_enabled=os.getenv("OMNINOVA_TELEMETRY", "false").lower() in ("1", "true", "yes"),
			metrics_enabled=os.getenv("OMNINOVA_METRICS", "true").lower() in ("1", "true", "yes"),
			cache_dir=os.getenv("OMNINOVA_CACHE_DIR", os.path.join(os.path.expanduser("~"), ".omninova_cache")),
		)


def get_config() -> AppConfig:
	# Singleton-style lazy load
	global _APP_CONFIG
	try:
		return _APP_CONFIG
	except NameError:
		_APP_CONFIG = AppConfig.from_env()
		return _APP_CONFIG
