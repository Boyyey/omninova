from typing import Iterable, Dict, List
import json
import csv


def export_jsonl(items: Iterable[Dict], path: str) -> str:
	with open(path, 'w', encoding='utf-8') as f:
		for it in items:
			f.write(json.dumps(it) + "\n")
	return path


def export_csv(rows: List[Dict], path: str) -> str:
	if not rows:
		with open(path, 'w', newline='', encoding='utf-8') as f:
			pass
		return path
	fields = list(rows[0].keys())
	with open(path, 'w', newline='', encoding='utf-8') as f:
		w = csv.DictWriter(f, fieldnames=fields)
		w.writeheader()
		for r in rows:
			w.writerow(r)
	return path
