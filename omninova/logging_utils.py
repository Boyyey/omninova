from typing import Optional, Dict
import logging
import sys


def setup_logging(level: int = logging.INFO) -> None:
	logger = logging.getLogger()
	logger.setLevel(level)
	if not logger.handlers:
		h = logging.StreamHandler(sys.stdout)
		fmt = logging.Formatter('[%(asctime)s] %(levelname)s %(name)s - %(message)s')
		h.setFormatter(fmt)
		logger.addHandler(h)


def get_logger(name: str) -> logging.Logger:
	return logging.getLogger(name)


def log_event(logger: logging.Logger, event: str, fields: Optional[Dict] = None, level: int = logging.INFO) -> None:
	msg = event
	if fields:
		msg += " | " + ", ".join(f"{k}={v}" for k, v in fields.items())
	logger.log(level, msg)
