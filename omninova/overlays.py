from typing import List, Tuple, Dict
import cv2
import numpy as np
import base64


def draw_overlays(frame: np.ndarray, bboxes: List[Tuple[int, int, int, int]], language: str) -> np.ndarray:
	vis = frame.copy()
	for (x, y, w, h) in bboxes:
		cv2.rectangle(vis, (x, y), (x + w, y + h), (0, 255, 0), 2)
		cx = int(x + w / 2)
		cy = int(y + h / 2)
		cv2.circle(vis, (cx, cy), 3, (0, 0, 255), -1)
	# Put first 2 lines of language at top-left
	lines = language.split('.')
	text = '.'.join(lines[:2]).strip()
	if text:
		cv2.rectangle(vis, (5, 5), (5 + 400, 60), (0, 0, 0), -1)
		cv2.putText(vis, text[:80], (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
	return vis


def encode_image_base64(img_bgr: np.ndarray) -> str:
	ok, buf = cv2.imencode('.jpg', img_bgr, [int(cv2.IMWRITE_JPEG_QUALITY), 85])
	if not ok:
		return ''
	b = base64.b64encode(buf.tobytes()).decode('ascii')
	return f"data:image/jpeg;base64,{b}"
