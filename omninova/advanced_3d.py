from typing import List, Dict, Tuple, Optional
import numpy as np
import cv2


class Advanced3DReconstructor:
	def __init__(self):
		self.camera_matrix = None
		self.distortion_coeffs = None
		self.point_cloud = []
		
	def calibrate_camera(self, calibration_images: List[np.ndarray]) -> bool:
		"""Calibrate camera using chessboard pattern"""
		# Chessboard pattern parameters
		pattern_size = (9, 6)
		criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
		
		# Prepare object points
		objp = np.zeros((pattern_size[0] * pattern_size[1], 3), np.float32)
		objp[:, :2] = np.mgrid[0:pattern_size[0], 0:pattern_size[1]].T.reshape(-1, 2)
		
		objpoints = []  # 3D points in real world space
		imgpoints = []  # 2D points in image plane
		
		for img in calibration_images:
			gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
			ret, corners = cv2.findChessboardCorners(gray, pattern_size, None)
			
			if ret:
				objpoints.append(objp)
				corners2 = cv2.cornerSubPix(gray, corners, (11, 11), (-1, -1), criteria)
				imgpoints.append(corners2)
		
		if len(objpoints) > 0:
			ret, self.camera_matrix, self.distortion_coeffs, rvecs, tvecs = cv2.calibrateCamera(
				objpoints, imgpoints, gray.shape[::-1], None, None
			)
			return ret
		return False
	
	def triangulate_points(self, points1: List[Tuple[float, float]], 
						 points2: List[Tuple[float, float]], 
						 P1: np.ndarray, P2: np.ndarray) -> np.ndarray:
		"""Triangulate 3D points from stereo correspondences"""
		points1 = np.array(points1).T
		points2 = np.array(points2).T
		
		points_3d = cv2.triangulatePoints(P1, P2, points1, points2)
		points_3d = points_3d / points_3d[3]  # Convert to homogeneous coordinates
		
		return points_3d[:3].T
	
	def create_point_cloud(self, depth_map: np.ndarray, 
						  color_image: np.ndarray) -> List[Dict]:
		"""Create colored point cloud from depth and color images"""
		height, width = depth_map.shape
		points = []
		
		# Sample every 10th pixel to reduce density
		step = 10
		for y in range(0, height, step):
			for x in range(0, width, step):
				depth = depth_map[y, x]
				if depth > 0 and depth < 1000:  # Valid depth range
					# Convert to 3D coordinates
					if self.camera_matrix is not None:
						fx = self.camera_matrix[0, 0]
						fy = self.camera_matrix[1, 1]
						cx = self.camera_matrix[0, 2]
						cy = self.camera_matrix[1, 2]
						
						z = depth
						x_3d = (x - cx) * z / fx
						y_3d = (y - cy) * z / fy
					else:
						# Fallback to simple projection
						x_3d = (x - width/2) * depth / 500
						y_3d = (y - height/2) * depth / 500
						z = depth
					
					# Get color
					color = color_image[y, x]
					
					points.append({
						"position": [float(x_3d), float(y_3d), float(z)],
						"color": [int(color[2]), int(color[1]), int(color[0])],  # BGR to RGB
						"original_2d": [int(x), int(y)]
					})
		
		return points
	
	def estimate_3d_pose(self, keypoints_2d: List[Tuple[float, float]], 
						object_points_3d: np.ndarray) -> Optional[Dict]:
		"""Estimate 3D pose from 2D keypoints"""
		if self.camera_matrix is None or len(keypoints_2d) < 4:
			return None
		
		keypoints_2d = np.array(keypoints_2d, dtype=np.float32)
		
		# Solve PnP problem
		success, rvec, tvec = cv2.solvePnP(
			object_points_3d, keypoints_2d, 
			self.camera_matrix, self.distortion_coeffs
		)
		
		if success:
			# Convert rotation vector to rotation matrix
			rotation_matrix, _ = cv2.Rodrigues(rvec)
			
			return {
				"rotation_matrix": rotation_matrix.tolist(),
				"translation_vector": tvec.flatten().tolist(),
				"success": True
			}
		
		return None
	
	def reconstruct_scene_3d(self, frames: List[np.ndarray], 
						   depth_maps: List[np.ndarray]) -> Dict:
		"""Complete 3D scene reconstruction"""
		all_points = []
		scene_bounds = {"min": [float('inf')] * 3, "max": [-float('inf')] * 3}
		
		for i, (frame, depth) in enumerate(zip(frames, depth_maps)):
			points = self.create_point_cloud(depth, frame)
			all_points.extend(points)
			
			# Update scene bounds
			for point in points:
				pos = point["position"]
				for j in range(3):
					scene_bounds["min"][j] = min(scene_bounds["min"][j], pos[j])
					scene_bounds["max"][j] = max(scene_bounds["max"][j], pos[j])
		
		# Calculate scene statistics
		scene_center = [
			(scene_bounds["min"][i] + scene_bounds["max"][i]) / 2 
			for i in range(3)
		]
		scene_size = [
			scene_bounds["max"][i] - scene_bounds["min"][i] 
			for i in range(3)
		]
		
		return {
			"point_cloud": all_points,
			"scene_bounds": scene_bounds,
			"scene_center": scene_center,
			"scene_size": scene_size,
			"total_points": len(all_points),
			"frames_processed": len(frames)
		}
	
	def export_point_cloud(self, points: List[Dict], filename: str) -> bool:
		"""Export point cloud to PLY format"""
		try:
			with open(filename, 'w') as f:
				f.write("ply\n")
				f.write("format ascii 1.0\n")
				f.write(f"element vertex {len(points)}\n")
				f.write("property float x\n")
				f.write("property float y\n")
				f.write("property float z\n")
				f.write("property uchar red\n")
				f.write("property uchar green\n")
				f.write("property uchar blue\n")
				f.write("end_header\n")
				
				for point in points:
					pos = point["position"]
					color = point["color"]
					f.write(f"{pos[0]} {pos[1]} {pos[2]} {color[0]} {color[1]} {color[2]}\n")
			
			return True
		except Exception:
			return False
