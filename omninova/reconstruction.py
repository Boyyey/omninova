from typing import List, Tuple
import numpy as np


def depth_to_point_cloud(depth: np.ndarray, fx: float = 500.0, fy: float = 500.0) -> np.ndarray:
	# Creates a rough point cloud from pseudo-depth assuming pinhole camera
	h, w = depth.shape
	y, x = np.mgrid[0:h, 0:w]
	z = depth.astype(np.float32) + 1e-3
	x3 = (x - w / 2.0) * z / fx
	y3 = (y - h / 2.0) * z / fy
	pc = np.stack([x3, y3, z], axis=-1).reshape(-1, 3)
	return pc


def fuse_objects_point_cloud(depths: List[np.ndarray]) -> np.ndarray:
	# Concatenate clouds across frames (subsample to keep light)
	pcs = []
	for d in depths:
		pc = depth_to_point_cloud(d)
		if pc.shape[0] > 5000:
			pc = pc[:: pc.shape[0] // 5000]
		pcs.append(pc)
	if len(pcs) == 0:
		return np.zeros((0, 3), dtype=np.float32)
	return np.concatenate(pcs, axis=0)
