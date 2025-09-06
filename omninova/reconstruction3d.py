from typing import Optional
import numpy as np

try:
	import open3d as o3d  # type: ignore
	has_open3d = True
except Exception:
	has_open3d = False
	o3d = None  # type: ignore


def to_open3d_point_cloud(points: np.ndarray) -> Optional["o3d.geometry.PointCloud"]:
	if not has_open3d:
		return None
	pcd = o3d.geometry.PointCloud()
	pcd.points = o3d.utility.Vector3dVector(points.astype(np.float64))
	return pcd


def voxel_downsample(points: np.ndarray, voxel_size: float = 0.05) -> np.ndarray:
	if not has_open3d:
		return points
	pcd = to_open3d_point_cloud(points)
	if pcd is None:
		return points
	pcd_ds = pcd.voxel_down_sample(voxel_size=voxel_size)
	return np.asarray(pcd_ds.points)
