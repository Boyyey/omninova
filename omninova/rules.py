from typing import Dict, List


def infer_events(context: Dict) -> List[Dict]:
	# Very simple rules over tracks and relations
	events: List[Dict] = []
	relations = context.get("relations_text", [])
	tracks = context.get("tracks", {})
	if any("left_of" in r for r in relations):
		events.append({"type": "spatial_layout", "detail": "objects arranged left-right"})
	moving = [tid for tid, t in tracks.items() if abs(t.get("velocity", (0.0, 0.0))[0]) + abs(t.get("velocity", (0.0, 0.0))[1]) > 2.0]
	if moving:
		events.append({"type": "motion", "detail": f"moving_ids={moving}"})
	return events
