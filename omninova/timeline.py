from typing import Dict, List, Tuple
import json


def build_timeline(pred_collisions: List[Tuple[int, int, int]], language_summary: str) -> List[Dict]:
	items: List[Dict] = []
	if language_summary:
		items.append({"t": 0, "type": "summary", "text": language_summary})
	for (t, a, b) in pred_collisions:
		items.append({"t": t, "type": "collision_risk", "actors": [a, b]})
	return items


def export_timeline_json(timeline: List[Dict]) -> str:
	return json.dumps({"timeline": timeline}, indent=2)
