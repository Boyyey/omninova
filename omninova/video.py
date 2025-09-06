from typing import List, Tuple
import cv2
import os

from .overlays import draw_overlays


def write_annotated_video(frames: List, per_frame_bboxes: List[List[Tuple[int, int, int, int]]], language: str, out_path: str, fps: int = 24) -> str:
	if not frames:
		return ""
	h, w = frames[0].shape[:2]
	fourcc = cv2.VideoWriter_fourcc(*"mp4v")
	out = cv2.VideoWriter(out_path, fourcc, fps, (w, h))
	for i, f in enumerate(frames):
		bboxes = per_frame_bboxes[i] if i < len(per_frame_bboxes) else []
		vis = draw_overlays(f, bboxes, language)
		out.write(vis)
	out.release()
	return out_path
