from typing import List, Tuple, Dict, Optional
import cv2
import numpy as np

from .models import OptionalMiDaS, OptionalSAM


class PerceptionOutputs:
	def __init__(self, masks: List[np.ndarray], bboxes: List[Tuple[int, int, int, int]], depth: np.ndarray):
		self.masks = masks
		self.bboxes = bboxes
		self.depth = depth


_midas: Optional[OptionalMiDaS] = None
_sam: Optional[OptionalSAM] = None

def _get_midas() -> OptionalMiDaS:
	global _midas
	if _midas is None:
		_midas = OptionalMiDaS()
	return _midas


def _get_sam() -> OptionalSAM:
	global _sam
	if _sam is None:
		_sam = OptionalSAM()
	return _sam


def read_video_frames(video_path: str, max_frames: int = 64) -> List[np.ndarray]:
	cap = cv2.VideoCapture(video_path)
	frames: List[np.ndarray] = []
	count = 0
	while cap.isOpened() and count < max_frames:
		ret, frame = cap.read()
		if not ret:
			break
		frames.append(frame)
		count += 1
	cap.release()
	return frames


def get_video_info(video_path: str) -> Dict:
	"""Get video metadata including FPS and total frame count"""
	cap = cv2.VideoCapture(video_path)
	fps = cap.get(cv2.CAP_PROP_FPS)
	frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
	duration = frame_count / fps if fps > 0 else 0
	cap.release()
	return {
		"fps": fps,
		"frame_count": frame_count,
		"duration": duration
	}


def naive_segmentation(frame: np.ndarray, k: int = 3) -> Tuple[List[np.ndarray], List[Tuple[int, int, int, int]]]:
	# K-means on color for quick pseudo-instance masks
	img = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
	Z = img.reshape((-1, 3)).astype(np.float32)
	criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
	_, labels, centers = cv2.kmeans(Z, k, None, criteria, 3, cv2.KMEANS_PP_CENTERS)
	labels = labels.flatten().reshape(img.shape[:2])
	masks: List[np.ndarray] = []
	bboxes: List[Tuple[int, int, int, int]] = []
	for i in range(k):
		mask = (labels == i).astype(np.uint8) * 255
		if mask.sum() < 500:  # skip tiny segments
			continue
		masks.append(mask)
		# bbox
		ys, xs = np.where(mask > 0)
		if len(xs) > 0:
			xmin, xmax = xs.min(), xs.max()
			ymin, ymax = ys.min(), ys.max()
			bboxes.append((int(xmin), int(ymin), int(xmax - xmin), int(ymax - ymin)))
	return masks, bboxes


def pseudo_monocular_depth(frame: np.ndarray) -> np.ndarray:
	# Edge magnitude as a proxy, normalized to [0,1]
	gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
	edges = cv2.Canny(gray, 50, 150)
	distance = cv2.GaussianBlur(edges.astype(np.float32), (0, 0), 3)
	norm = cv2.normalize(distance, None, 0.0, 1.0, cv2.NORM_MINMAX)
	depth = 1.0 - norm  # invert to simulate closer edges as farther
	return depth


def run_perception(frames: List[np.ndarray]) -> List[PerceptionOutputs]:
	outputs: List[PerceptionOutputs] = []
	midas = _get_midas()
	sam = _get_sam()
	for f in frames:
		masks: Optional[List[np.ndarray]] = None
		if sam.available:
			masks = sam.segment(f)
		if masks is None:
			masks, bboxes = naive_segmentation(f)
		else:
			# derive bboxes from masks
			bboxes: List[Tuple[int, int, int, int]] = []
			for mask in masks:
				ys, xs = np.where(mask > 0)
				if len(xs) == 0:
					continue
				xmin, xmax = xs.min(), xs.max()
				ymin, ymax = ys.min(), ys.max()
				bboxes.append((int(xmin), int(ymin), int(xmax - xmin), int(ymax - ymin)))

		depth = midas.infer(f) if midas.available else None
		if depth is None:
			depth = pseudo_monocular_depth(f)
		outputs.append(PerceptionOutputs(masks=masks if masks is not None else [], bboxes=bboxes, depth=depth))
	return outputs
