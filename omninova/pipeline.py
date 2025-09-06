from typing import Dict, List
import cv2

from .perception import read_video_frames, run_perception, get_video_info
from .tracking import run_tracking
from .scene_graph import build_scene_graph, graph_to_text
from .reasoning import describe_and_predict
from .overlays import draw_overlays, encode_image_base64
from .saliency import spectral_residual_saliency, overlay_heatmap
from .rules import infer_events
from .prediction import predict_positions, forecast_collisions
from .affordances import analyze_affordances
from .temporal import detect_scene_changes, extract_video_narrative
from .object_recognition import analyze_scene_content
from .action_recognition import ActionRecognizer
from .emotion_detection import EmotionDetector
from .audio_analysis import AudioAnalyzer
from .advanced_physics import PhysicsEngine
from .advanced_3d import Advanced3DReconstructor
from .multilang import MultiLanguageSupport


def analyze_video(video_path: str, max_frames: int = 48) -> Dict:
	# Get actual video metadata
	video_info = get_video_info(video_path)
	
	frames = read_video_frames(video_path, max_frames=max_frames)
	if not frames:
		return {"error": "Could not read frames"}

	perception = run_perception(frames)

	# Tracking across frames using bboxes
	per_frame_bboxes: List[List[tuple]] = [p.bboxes for p in perception]
	tracks_map = run_tracking(per_frame_bboxes)
	tracks_view = {
		k: {
			"centroids": v.centroids,
			"velocity": v.velocity,
		}
		for k, v in tracks_map.items()
	}

	# Scene graph from first frame only (demo)
	first = perception[0]
	
	# Use object recognition instead of generic names
	scene_analysis = analyze_scene_content(frames[0], first.bboxes)
	objects = scene_analysis["objects"]
	
	G = build_scene_graph(objects, first.bboxes)
	graph_text = graph_to_text(G)

	# Affordances from first frame
	aff = analyze_affordances(frames[0], first.bboxes)

	# Trajectory prediction and collision risks
	future = predict_positions(tracks_view, steps=5, dt=1.0)
	collisions = forecast_collisions(future)

	# Temporal analysis for video understanding
	scene_changes = detect_scene_changes(frames)
	video_narrative = extract_video_narrative(frames, tracks_view, scene_changes, video_info)

	# Advanced analysis modules
	action_recognizer = ActionRecognizer()
	emotion_detector = EmotionDetector()
	audio_analyzer = AudioAnalyzer()
	physics_engine = PhysicsEngine()
	multilang = MultiLanguageSupport()
	
	# Action recognition
	action_analysis = action_recognizer.recognize_actions(frames, per_frame_bboxes)
	
	# Emotion detection
	emotion_analysis = emotion_detector.detect_emotions(frames)
	
	# Audio analysis
	audio_analysis = audio_analyzer.analyze_video_audio(video_path)
	
	# Advanced physics analysis
	physics_events = physics_engine.analyze_physics_events(tracks_view)
	physics_predictions = physics_engine.predict_physics_outcome(tracks_view)
	
	# 3D reconstruction (if depth available)
	depths = [p.depth for p in perception]
	reconstructor = Advanced3DReconstructor()
	scene_3d = reconstructor.reconstruct_scene_3d(frames, depths)

	context = {
		"objects": [{"name": o, "bbox": b} for o, b in zip(objects, first.bboxes)],
		"relations_text": graph_text.splitlines(),
		"tracks": tracks_view,
		"affordances": aff,
		"future_trajs": future,
		"collision_risks": collisions,
		"video_narrative": video_narrative,
		"scene_analysis": scene_analysis,
		"action_analysis": action_analysis,
		"emotion_analysis": emotion_analysis,
		"audio_analysis": audio_analysis,
		"physics_events": physics_events,
		"physics_predictions": physics_predictions,
		"scene_3d": scene_3d,
	}

	events = infer_events(context)
	language = describe_and_predict(context)

	# Overlays
	overlay = draw_overlays(frames[0], first.bboxes, language)
	sal = spectral_residual_saliency(frames[0])
	sal_overlay = overlay_heatmap(frames[0], sal)
	overlay_b64 = encode_image_base64(overlay)
	sal_b64 = encode_image_base64(sal_overlay)

	return {
		"frames_analyzed": len(frames),
		"num_objects": len(objects),
		"scene_graph_text": graph_text,
		"tracks": tracks_view,
		"language": language,
		"overlay_frame": overlay_b64,
		"saliency_frame": sal_b64,
		"events": events,
		"affordances": aff,
		"future_trajs": future,
		"collision_risks": collisions,
		"video_narrative": video_narrative,
		"scene_changes": scene_changes,
		"scene_analysis": scene_analysis,
		"video_info": video_info,
		"action_analysis": action_analysis,
		"emotion_analysis": emotion_analysis,
		"audio_analysis": audio_analysis,
		"physics_events": physics_events,
		"physics_predictions": physics_predictions,
		"scene_3d": scene_3d,
	}
