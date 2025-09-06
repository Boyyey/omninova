from typing import List, Tuple, Dict
import cv2
import numpy as np


def identify_objects(frame: np.ndarray, bboxes: List[Tuple[int, int, int, int]]) -> List[str]:
	"""Identify objects based on visual characteristics"""
	objects = []
	
	for i, (x, y, w, h) in enumerate(bboxes):
		# Extract region of interest
		roi = frame[y:y+h, x:x+w]
		if roi.size == 0:
			objects.append(f"region-{i+1}")
			continue
		
		# Analyze color distribution
		mean_color = np.mean(roi, axis=(0, 1))
		b, g, r = mean_color
		
		# Check for green/grass-like regions (sports fields)
		if g > r + 15 and g > b + 15:
			objects.append("field")
		# Check for blue/water-like regions
		elif b > g + 20 and b > r + 20:
			objects.append("water")
		# Check for white/ice-like regions
		elif r > 200 and g > 200 and b > 200:
			objects.append("ice")
		# Check for sky-like regions
		elif b > 150 and g > 150 and r < 200:
			objects.append("sky")
		# Check for dark regions (shadows, objects)
		elif r < 100 and g < 100 and b < 100:
			objects.append("shadow")
		# Check for text-like regions (high contrast)
		else:
			gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
			contrast = np.std(gray)
			if contrast > 50:
				objects.append("text")
			else:
				objects.append(f"region-{i+1}")
	
	return objects


def analyze_scene_content(frame: np.ndarray, bboxes: List[Tuple[int, int, int, int]]) -> Dict:
	"""General scene analysis for any video content"""
	objects = identify_objects(frame, bboxes)
	
	# Count different object types
	field_count = objects.count("field")
	water_count = objects.count("water")
	ice_count = objects.count("ice")
	sky_count = objects.count("sky")
	shadow_count = objects.count("shadow")
	text_count = objects.count("text")
	other_count = len([o for o in objects if o.startswith("region-")])
	
	# Determine scene type based on dominant elements
	scene_type = "general"
	if field_count > 0 and (shadow_count > 0 or other_count > 0):
		scene_type = "sports"
	elif ice_count > 0 and water_count > 0:
		scene_type = "iceberg_visualization"
	elif water_count > 0 and sky_count > 0:
		scene_type = "water_scene"
	elif text_count > 0:
		scene_type = "text_overlay"
	elif field_count > 0:
		scene_type = "outdoor"
	
	return {
		"objects": objects,
		"scene_type": scene_type,
		"field_regions": field_count,
		"water_regions": water_count,
		"ice_regions": ice_count,
		"sky_regions": sky_count,
		"shadow_regions": shadow_count,
		"text_regions": text_count,
		"other_regions": other_count
	}
