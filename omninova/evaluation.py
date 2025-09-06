from typing import List, Dict
import os

from .pipeline import analyze_video
from .exporters import export_jsonl


def evaluate_folder(folder: str, output_jsonl: str, limit: int = 20) -> str:
	videos = [os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith((".mp4", ".mov", ".avi", ".mkv"))]
	rows: List[Dict] = []
	for i, v in enumerate(videos[:limit]):
		res = analyze_video(v, max_frames=120)
		rows.append({
			"video": v,
			"frames": res.get("frames_analyzed", 0),
			"num_objects": res.get("num_objects", 0),
			"language": res.get("language", ""),
		})
	export_jsonl(rows, output_jsonl)
	return output_jsonl
