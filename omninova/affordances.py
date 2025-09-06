from typing import List, Tuple, Dict
import numpy as np


def estimate_material(frame_bgr: np.ndarray, bbox: Tuple[int, int, int, int]) -> str:
	x, y, w, h = bbox
	crop = frame_bgr[max(0, y):y + h, max(0, x):x + w]
	if crop.size == 0:
		return "unknown"
	mean = crop.mean(axis=(0, 1))  # BGR
	# Simple heuristics: green-ish -> grass, gray/dark -> asphalt, blue-ish -> water
	b, g, r = mean
	if g > r + 20 and g > b + 10:
		return "grass"
	if b > r + 20 and b > g + 10:
		return "water"
	return "asphalt"


def affordances_for_bbox(material: str) -> List[str]:
	if material == "grass":
		return ["soft_surface", "walkable", "slippery_when_wet"]
	if material == "water":
		return ["non_walkable", "swimmable", "reflective"]
	return ["rigid_surface", "walkable", "high_friction"]


def analyze_affordances(frame_bgr: np.ndarray, bboxes: List[Tuple[int, int, int, int]]) -> List[Dict]:
	res = []
	for i, b in enumerate(bboxes):
		mat = estimate_material(frame_bgr, b)
		res.append({
			"object": f"object-{i+1}",
			"bbox": b,
			"material": mat,
			"affordances": affordances_for_bbox(mat),
		})
	return res
