from typing import List, Dict, Tuple
import numpy as np
import cv2


def detect_scene_changes(frames: List[np.ndarray], threshold: float = 0.3) -> List[int]:
	"""Detect significant scene changes between frames"""
	changes = [0]  # First frame is always a change
	if len(frames) < 2:
		return changes
	
	for i in range(1, len(frames)):
		# Convert to grayscale and resize for comparison
		prev = cv2.resize(cv2.cvtColor(frames[i-1], cv2.COLOR_BGR2GRAY), (64, 64))
		curr = cv2.resize(cv2.cvtColor(frames[i], cv2.COLOR_BGR2GRAY), (64, 64))
		
		# Calculate structural similarity
		diff = cv2.absdiff(prev, curr)
		change_ratio = np.mean(diff) / 255.0
		
		if change_ratio > threshold:
			changes.append(i)
	
	return changes


def analyze_motion_patterns(tracks: Dict[int, Dict]) -> Dict[str, any]:
	"""Analyze overall motion patterns across the video"""
	motion_stats = {
		"total_motion": 0.0,
		"motion_peaks": [],
		"dominant_direction": "static",
		"activity_level": "low"
	}
	
	if not tracks:
		return motion_stats
	
	all_velocities = []
	for tid, track in tracks.items():
		vx, vy = track.get("velocity", (0.0, 0.0))
		speed = np.sqrt(vx*vx + vy*vy)
		all_velocities.append(speed)
		motion_stats["total_motion"] += speed
	
	if all_velocities:
		avg_speed = np.mean(all_velocities)
		max_speed = np.max(all_velocities)
		
		# Determine activity level
		if max_speed > 10:
			motion_stats["activity_level"] = "high"
		elif max_speed > 3:
			motion_stats["activity_level"] = "medium"
		
		# Find motion peaks (simplified)
		if max_speed > avg_speed * 2:
			motion_stats["motion_peaks"].append(max_speed)
	
	return motion_stats


def extract_video_narrative(frames: List[np.ndarray], tracks: Dict[int, Dict], scene_changes: List[int], video_info: Dict) -> Dict:
	"""Extract narrative elements from the video sequence"""
	actual_duration = video_info.get("duration", 0)
	fps = video_info.get("fps", 24.0)
	
	narrative = {
		"scene_count": len(scene_changes),
		"duration_estimate": actual_duration,  # Use actual video duration
		"fps": fps,
		"has_transitions": len(scene_changes) > 1,
		"motion_analysis": analyze_motion_patterns(tracks),
		"content_type": "unknown"
	}
	
	# Determine content type based on patterns
	if narrative["motion_analysis"]["activity_level"] == "high":
		narrative["content_type"] = "dynamic"
	elif narrative["has_transitions"]:
		narrative["content_type"] = "narrative"
	else:
		narrative["content_type"] = "static"
	
	return narrative
