from typing import Dict, List
import math
from .llm_client import generate_response


def build_prompt(context: Dict) -> str:
	objects: List[Dict] = context.get("objects", [])
	relations: List[str] = context.get("relations_text", [])
	tracks: Dict[int, Dict] = context.get("tracks", {})
	aff: List[Dict] = context.get("affordances", [])
	future = context.get("future_trajs", {})
	collisions = context.get("collision_risks", [])
	narrative = context.get("video_narrative", {})
	scene_analysis = context.get("scene_analysis", {})
	lines: List[str] = []
	lines.append("[VIDEO ANALYSIS]")
	if narrative:
		lines.append(f"Video type: {narrative.get('content_type', 'unknown')}")
		lines.append(f"Duration: {narrative.get('duration_estimate', 0):.1f} seconds")
		lines.append(f"Scene changes: {narrative.get('scene_count', 1)}")
		lines.append(f"Activity level: {narrative.get('motion_analysis', {}).get('activity_level', 'low')}")
	if scene_analysis:
		lines.append(f"Scene type: {scene_analysis.get('scene_type', 'unknown')}")
		lines.append(f"Water regions: {scene_analysis.get('water_regions', 0)}")
		lines.append(f"Iceberg regions: {scene_analysis.get('iceberg_regions', 0)}")
		lines.append(f"Text regions: {scene_analysis.get('text_regions', 0)}")
	lines.append("[SCENE STATE]")
	if objects:
		obj_str = ", ".join(f"[{o['name']}] bbox={o['bbox']}" for o in objects)
		lines.append(f"Objects {obj_str}")
	if relations:
		lines.append("Relationships")
		for r in relations:
			lines.append(r)
	if aff:
		lines.append("Affordances")
		for a in aff:
			lines.append(f"{a['object']}: material={a['material']} affordances={a['affordances']}")
	if tracks:
		lines.append("Tracks")
		for tid, t in tracks.items():
			lines.append(f"id={tid} last={t['centroids'][-1]} v={t['velocity']}")
	if future:
		lines.append("Predicted Trajectories")
		for tid, traj in future.items():
			lines.append(f"id={tid} -> {traj}")
	if collisions:
		lines.append("Collision Risks")
		for c in collisions:
			lines.append(f"t+{c[0]}: {c[1]} with {c[2]}")
	lines.append("[TASK]")
	lines.append("Analyze this video content and write a comprehensive description that explains what the video is about. Describe the visual elements, their relationships, motion patterns, and what story or concept this video conveys. Be specific about what you observe and what it might represent based on the scene type and visual elements detected.")
	return "\n".join(lines)


def heuristic_response(context: Dict) -> str:
	objects: List[Dict] = context.get("objects", [])
	relations: List[str] = context.get("relations_text", [])
	tracks: Dict[int, Dict] = context.get("tracks", {})
	aff: List[Dict] = context.get("affordances", [])
	future = context.get("future_trajs", {})
	collisions = context.get("collision_risks", [])
	narrative = context.get("video_narrative", {})
	scene_analysis = context.get("scene_analysis", {})

	parts: List[str] = []
	
	# Video-level analysis
	if narrative:
		content_type = narrative.get("content_type", "unknown")
		duration = narrative.get("duration_estimate", 0)
		activity = narrative.get("motion_analysis", {}).get("activity_level", "low")
		scene_count = narrative.get("scene_count", 1)
		
		parts.append(f"This is a {content_type} educational video lasting {duration:.1f} seconds.")
		
		if scene_count > 1:
			parts.append(f"The video contains {scene_count} distinct scenes or transitions.")
		
		if activity == "high":
			parts.append("The content shows high activity with significant motion throughout.")
		elif activity == "medium":
			parts.append("The video displays moderate activity with some movement.")
		else:
			parts.append("This appears to be a relatively static or slow-moving sequence.")
	
	# Scene-specific analysis based on detected content
	if scene_analysis:
		scene_type = scene_analysis.get("scene_type", "unknown")
		field_count = scene_analysis.get("field_regions", 0)
		water_count = scene_analysis.get("water_regions", 0)
		ice_count = scene_analysis.get("ice_regions", 0)
		sky_count = scene_analysis.get("sky_regions", 0)
		shadow_count = scene_analysis.get("shadow_regions", 0)
		text_count = scene_analysis.get("text_regions", 0)
		other_count = scene_analysis.get("other_regions", 0)
		
		if scene_type == "sports":
			parts.append("This appears to be a sports video, likely showing athletic action on a field.")
			if field_count > 0:
				parts.append(f"The scene contains {field_count} field region(s), indicating an outdoor sports environment.")
			if shadow_count > 0:
				parts.append(f"Shadow regions ({shadow_count}) suggest players or objects moving on the field.")
		elif scene_type == "iceberg_visualization":
			parts.append("This video uses the iceberg metaphor to illustrate concepts.")
			if ice_count > 0:
				parts.append(f"The visual includes {ice_count} ice region(s).")
			if water_count > 0:
				parts.append(f"The water regions ({water_count}) complement the ice elements.")
		elif scene_type == "water_scene":
			parts.append("This appears to be a water-based scene.")
			if water_count > 0:
				parts.append(f"The scene features {water_count} water region(s).")
			if sky_count > 0:
				parts.append(f"Sky regions ({sky_count}) suggest an outdoor water environment.")
		elif scene_type == "text_overlay":
			parts.append("This video contains text overlays, suggesting educational or informational content.")
			if text_count > 0:
				parts.append(f"Text regions ({text_count}) provide labels or explanations.")
		elif scene_type == "outdoor":
			parts.append("This appears to be an outdoor scene.")
			if field_count > 0:
				parts.append(f"Field regions ({field_count}) indicate natural or grassy areas.")
	
	# Object analysis with proper names
	if objects:
		names = [o["name"] for o in objects]
		fields = [n for n in names if "field" in n]
		waters = [n for n in names if "water" in n]
		ices = [n for n in names if "ice" in n]
		skies = [n for n in names if "sky" in n]
		shadows = [n for n in names if "shadow" in n]
		texts = [n for n in names if "text" in n]
		others = [n for n in names if "region-" in n]
		
		if fields:
			parts.append(f"The scene features {len(fields)} field element(s).")
		if waters:
			parts.append(f"Water elements ({len(waters)}) are present.")
		if ices:
			parts.append(f"Ice elements ({len(ices)}) are visible.")
		if skies:
			parts.append(f"Sky regions ({len(skies)}) indicate outdoor setting.")
		if shadows:
			parts.append(f"Shadow elements ({len(shadows)}) suggest depth and objects.")
		if texts:
			parts.append(f"Text elements ({len(texts)}) provide information.")
		if others:
			parts.append(f"Additional regions ({len(others)}) contain various visual elements.")
	
	# Motion analysis
	moving: List[str] = []
	for tid, t in tracks.items():
		vx, vy = t.get("velocity", (0.0, 0.0))
		speed = math.hypot(vx, vy)
		if speed > 1.5:
			moving.append(f"element {tid} moving at {speed:.1f} pixels/second")
	
	if moving:
		parts.append("Motion analysis reveals: " + ", ".join(moving) + ".")
	else:
		parts.append("The sequence shows minimal movement, suggesting a stable educational presentation.")
	
	# Overall interpretation based on detected content
	if scene_analysis:
		scene_type = scene_analysis.get("scene_type", "unknown")
		if scene_type == "sports":
			parts.append("This appears to be a sports video showcasing athletic action, likely featuring dramatic moments or highlights from a game.")
		elif scene_type == "iceberg_visualization":
			parts.append("This appears to be an educational video using the iceberg metaphor to illustrate concepts, possibly related to cultural theory or hidden vs visible elements.")
		elif scene_type == "water_scene":
			parts.append("This appears to be a water-based scene, possibly showing aquatic activities or natural water environments.")
		elif scene_type == "text_overlay":
			parts.append("This appears to be an educational or informational video with text overlays providing explanations or labels.")
		elif scene_type == "outdoor":
			parts.append("This appears to be an outdoor scene, possibly showing natural environments or outdoor activities.")
		else:
			parts.append("This appears to be a video showcasing various visual elements and content.")
	else:
		parts.append("This appears to be a video with diverse visual content and elements.")

	return " ".join(parts)


def describe_and_predict(context: Dict) -> str:
	prompt = build_prompt(context)
	res = generate_response(prompt)
	if res is None:
		return heuristic_response(context)
	return res
