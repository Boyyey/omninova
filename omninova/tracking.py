from typing import List, Tuple, Dict
import numpy as np
from .kalman import KalmanCV


class Track:
	def __init__(self, track_id: int, centroid: Tuple[float, float]):
		self.track_id = track_id
		self.filter = KalmanCV(centroid[0], centroid[1])
		self.centroids: List[Tuple[float, float]] = [centroid]
		self.missed = 0

	def predict(self):
		self.filter.predict()

	def update(self, centroid: Tuple[float, float]):
		self.filter.update(centroid)
		self.centroids.append(centroid)
		self.missed = 0

	@property
	def velocity(self) -> Tuple[float, float]:
		return self.filter.velocity()

	def position(self) -> Tuple[float, float]:
		return self.filter.position()


def bbox_centroid(b: Tuple[int, int, int, int]) -> Tuple[float, float]:
	x, y, w, h = b
	return (x + w / 2.0, y + h / 2.0)


def associate_tracks(tracks: Dict[int, Track], bboxes: List[Tuple[int, int, int, int]], next_id: int) -> int:
	# Predict
	for t in tracks.values():
		t.predict()
	used = set()
	for b in bboxes:
		c = np.array(bbox_centroid(b))
		best_id = None
		best_dist = 1e9
		for tid, t in tracks.items():
			if tid in used:
				continue
			px, py = t.position()
			pred = np.array([px, py])
			d = float(np.linalg.norm(c - pred))
			if d < best_dist:
				best_dist = d
				best_id = tid
		if best_id is not None and best_dist < 100.0:
			tracks[best_id].update((float(c[0]), float(c[1])))
			used.add(best_id)
		else:
			tracks[next_id] = Track(next_id, (float(c[0]), float(c[1])))
			used.add(next_id)
			next_id += 1
	# Increase miss count for unmatched tracks
	for tid, t in list(tracks.items()):
		if tid not in used:
			t.missed += 1
			if t.missed > 10:
				tracks.pop(tid, None)
	return next_id


def run_tracking(per_frame_bboxes: List[List[Tuple[int, int, int, int]]]) -> Dict[int, Track]:
	tracks: Dict[int, Track] = {}
	next_id = 1
	for bboxes in per_frame_bboxes:
		next_id = associate_tracks(tracks, bboxes, next_id)
	return tracks
