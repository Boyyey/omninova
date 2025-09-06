from typing import Dict, List, Tuple
import cv2
import numpy as np


def draw_trajectories(img: np.ndarray, future: Dict[int, List[Tuple[float, float]]]) -> np.ndarray:
	vis = img.copy()
	colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0), (255, 0, 255)]
	for i, (tid, traj) in enumerate(future.items()):
		col = colors[i % len(colors)]
		for j in range(1, len(traj)):
			cv2.line(vis, (int(traj[j - 1][0]), int(traj[j - 1][1])), (int(traj[j][0]), int(traj[j][1])), col, 2)
	return vis
