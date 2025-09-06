from typing import Optional, Callable
import os
import hashlib
import json


def _hash_key(s: str) -> str:
	h = hashlib.sha256(s.encode('utf-8')).hexdigest()
	return h


def ensure_dir(p: str) -> None:
	if not os.path.exists(p):
		os.makedirs(p, exist_ok=True)


def cache_get(cache_dir: str, key: str) -> Optional[dict]:
	ensure_dir(cache_dir)
	path = os.path.join(cache_dir, _hash_key(key) + ".json")
	if os.path.exists(path):
		with open(path, 'r', encoding='utf-8') as f:
			return json.load(f)
	return None


def cache_set(cache_dir: str, key: str, value: dict) -> None:
	ensure_dir(cache_dir)
	path = os.path.join(cache_dir, _hash_key(key) + ".json")
	with open(path, 'w', encoding='utf-8') as f:
		json.dump(value, f)
