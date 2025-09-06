from typing import Dict, List, Tuple
import math


def predict_positions(tracks: Dict[int, Dict], steps: int = 5, dt: float = 1.0) -> Dict[int, List[Tuple[float, float]]]:
	future: Dict[int, List[Tuple[float, float]]] = {}
	for tid, t in tracks.items():
		cx, cy = t["centroids"][-1]
		vx, vy = t["velocity"]
		traj = []
		for k in range(1, steps + 1):
			tx = cx + vx * (k * dt)
			ty = cy + vy * (k * dt)
			traj.append((float(tx), float(ty)))
		future[tid] = traj
	return future


def forecast_collisions(future: Dict[int, List[Tuple[float, float]]], thresh: float = 40.0) -> List[Tuple[int, int, int]]:
	# returns list of (timestep, id1, id2) with potential collision
	events: List[Tuple[int, int, int]] = []
	ids = list(future.keys())
	for i in range(len(ids)):
		for j in range(i + 1, len(ids)):
			id1, id2 = ids[i], ids[j]
			traj1, traj2 = future[id1], future[id2]
			for t in range(min(len(traj1), len(traj2))):
				dx = traj1[t][0] - traj2[t][0]
				dy = traj1[t][1] - traj2[t][1]
				d = math.hypot(dx, dy)
				if d < thresh:
					events.append((t + 1, id1, id2))
	return events
