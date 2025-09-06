from typing import List, Dict, Tuple
import cv2
import numpy as np


class ActionRecognizer:
	def __init__(self):
		self.action_history = []
		self.pose_keypoints = []
		
	def detect_pose_keypoints(self, frame: np.ndarray) -> List[Tuple[int, int]]:
		"""Detect human pose keypoints using OpenPose-style detection"""
		# Simplified pose detection - in real implementation, use OpenPose or MediaPipe
		gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
		
		# Detect faces as proxy for head
		face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
		faces = face_cascade.detectMultiScale(gray, 1.1, 4)
		
		keypoints = []
		for (x, y, w, h) in faces:
			# Head center
			keypoints.append((x + w//2, y + h//2))
			# Shoulder estimates
			keypoints.append((x + w//2, y + h))
			keypoints.append((x + w//2, y + h + 30))
		
		return keypoints
	
	def analyze_motion_pattern(self, keypoints_history: List[List[Tuple[int, int]]]) -> str:
		"""Analyze motion patterns to determine actions"""
		if len(keypoints_history) < 3:
			return "static"
		
		# Calculate movement vectors
		movements = []
		for i in range(1, len(keypoints_history)):
			if len(keypoints_history[i]) > 0 and len(keypoints_history[i-1]) > 0:
				dx = keypoints_history[i][0][0] - keypoints_history[i-1][0][0]
				dy = keypoints_history[i][0][1] - keypoints_history[i-1][0][1]
				movements.append((dx, dy))
		
		if not movements:
			return "static"
		
		# Analyze movement patterns
		avg_dx = np.mean([m[0] for m in movements])
		avg_dy = np.mean([m[1] for m in movements])
		speed = np.sqrt(avg_dx**2 + avg_dy**2)
		
		if speed < 5:
			return "static"
		elif speed < 15:
			return "walking"
		elif speed < 30:
			return "running"
		else:
			return "fast_movement"
	
	def detect_sports_actions(self, frame: np.ndarray, bboxes: List[Tuple[int, int, int, int]]) -> List[str]:
		"""Detect specific sports actions based on visual cues"""
		actions = []
		
		for (x, y, w, h) in bboxes:
			roi = frame[y:y+h, x:x+w]
			if roi.size == 0:
				continue
			
			# Analyze motion blur (indicates fast movement)
			gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
			laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
			
			if laplacian_var < 100:  # High blur
				actions.append("fast_action")
			elif laplacian_var > 500:  # Sharp image
				actions.append("precise_action")
			
			# Detect circular motion patterns (kicking, throwing)
			edges = cv2.Canny(gray, 50, 150)
			circles = cv2.HoughCircles(edges, cv2.HOUGH_GRADIENT, 1, 20, param1=50, param2=30, minRadius=10, maxRadius=50)
			if circles is not None:
				actions.append("circular_motion")
		
		return actions
	
	def recognize_actions(self, frames: List[np.ndarray], bboxes_list: List[List[Tuple[int, int, int, int]]]) -> Dict:
		"""Main action recognition pipeline"""
		keypoints_history = []
		all_actions = []
		
		for i, frame in enumerate(frames):
			# Get keypoints for this frame
			keypoints = self.detect_pose_keypoints(frame)
			keypoints_history.append(keypoints)
			
			# Detect sports actions
			bboxes = bboxes_list[i] if i < len(bboxes_list) else []
			frame_actions = self.detect_sports_actions(frame, bboxes)
			all_actions.extend(frame_actions)
		
		# Analyze overall motion pattern
		motion_pattern = self.analyze_motion_pattern(keypoints_history)
		
		# Count action types
		action_counts = {}
		for action in all_actions:
			action_counts[action] = action_counts.get(action, 0) + 1
		
		return {
			"motion_pattern": motion_pattern,
			"detected_actions": action_counts,
			"keypoints_history": keypoints_history,
			"total_actions": len(all_actions)
		}
