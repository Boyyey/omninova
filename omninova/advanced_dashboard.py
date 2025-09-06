import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from typing import Dict, List


class AdvancedDashboard:
	def __init__(self):
		self.setup_page_config()
	
	def setup_page_config(self):
		st.set_page_config(
			page_title="OmniNova Advanced Dashboard",
			page_icon="🧠",
			layout="wide",
			initial_sidebar_state="expanded"
		)
	
	def render_3d_scene(self, scene_3d: Dict):
		"""Render 3D scene visualization"""
		if not scene_3d or "point_cloud" not in scene_3d:
			st.warning("No 3D scene data available")
			return
		
		points = scene_3d["point_cloud"]
		if not points:
			st.warning("No 3D points to display")
			return
		
		# Extract positions and colors
		positions = np.array([p["position"] for p in points])
		colors = np.array([p["color"] for p in points])
		
		# Create 3D scatter plot
		fig = go.Figure(data=[go.Scatter3d(
			x=positions[:, 0],
			y=positions[:, 1],
			z=positions[:, 2],
			mode='markers',
			marker=dict(
				size=2,
				color=colors,
				opacity=0.8
			),
			text=[f"Point {i}" for i in range(len(points))],
			hovertemplate="<b>Point %{text}</b><br>" +
						  "X: %{x:.2f}<br>" +
						  "Y: %{y:.2f}<br>" +
						  "Z: %{z:.2f}<extra></extra>"
		)])
		
		fig.update_layout(
			title="3D Scene Reconstruction",
			scene=dict(
				xaxis_title="X",
				yaxis_title="Y",
				zaxis_title="Z",
				aspectmode="data"
			),
			width=800,
			height=600
		)
		
		st.plotly_chart(fig, use_container_width=True)
	
	def render_emotion_timeline(self, emotion_analysis: Dict):
		"""Render emotion analysis timeline"""
		if not emotion_analysis or "frame_emotions" not in emotion_analysis:
			return
		
		frame_emotions = emotion_analysis["frame_emotions"]
		if not frame_emotions:
			return
		
		# Extract emotion data
		frames = []
		emotions = []
		confidences = []
		
		for i, frame_data in enumerate(frame_emotions):
			for emotion_data in frame_data["emotions"]:
				frames.append(i)
				emotions.append(emotion_data["emotion"])
				confidences.append(emotion_data["confidence"])
		
		if not frames:
			return
		
		# Create DataFrame
		df = pd.DataFrame({
			"frame": frames,
			"emotion": emotions,
			"confidence": confidences
		})
		
		# Create emotion distribution pie chart
		emotion_counts = df["emotion"].value_counts()
		fig_pie = px.pie(
			values=emotion_counts.values,
			names=emotion_counts.index,
			title="Emotion Distribution"
		)
		
		# Create confidence timeline
		fig_line = px.line(
			df, x="frame", y="confidence",
			color="emotion",
			title="Emotion Confidence Over Time"
		)
		
		col1, col2 = st.columns(2)
		with col1:
			st.plotly_chart(fig_pie, use_container_width=True)
		with col2:
			st.plotly_chart(fig_line, use_container_width=True)
	
	def render_action_analysis(self, action_analysis: Dict):
		"""Render action recognition analysis"""
		if not action_analysis:
			return
		
		# Action distribution
		detected_actions = action_analysis.get("detected_actions", {})
		if detected_actions:
			actions = list(detected_actions.keys())
			counts = list(detected_actions.values())
			
			fig = px.bar(
				x=actions, y=counts,
				title="Detected Actions",
				labels={"x": "Action Type", "y": "Count"}
			)
			st.plotly_chart(fig, use_container_width=True)
		
		# Motion pattern
		motion_pattern = action_analysis.get("motion_pattern", "unknown")
		st.metric("Motion Pattern", motion_pattern)
		
		total_actions = action_analysis.get("total_actions", 0)
		st.metric("Total Actions Detected", total_actions)
	
	def render_physics_analysis(self, physics_events: List[Dict], physics_predictions: Dict):
		"""Render physics analysis"""
		if physics_events:
			st.subheader("Physics Events")
			for event in physics_events:
				col1, col2, col3 = st.columns(3)
				with col1:
					st.metric("Event Type", event["type"])
				with col2:
					st.metric("Force", f"{event['force']:.2f}")
				with col3:
					st.metric("Objects", f"{event['objects'][0]} & {event['objects'][1]}")
		
		if physics_predictions:
			st.subheader("Physics Predictions")
			for track_id, prediction in physics_predictions.items():
				with st.expander(f"Track {track_id}"):
					st.metric("Speed", f"{prediction['speed']:.2f}")
					st.metric("Kinetic Energy", f"{prediction['kinetic_energy']:.2f}")
					st.write("Final Position:", prediction['final_position'])
	
	def render_audio_analysis(self, audio_analysis: Dict):
		"""Render audio analysis"""
		if not audio_analysis or "error" in audio_analysis:
			st.warning("No audio analysis available")
			return
		
		audio_features = audio_analysis.get("audio_features", {})
		speech_analysis = audio_analysis.get("speech_analysis", {})
		
		col1, col2, col3, col4 = st.columns(4)
		
		with col1:
			st.metric("RMS Energy", f"{audio_features.get('rms_energy', 0):.4f}")
		with col2:
			st.metric("Spectral Centroid", f"{audio_features.get('spectral_centroid', 0):.2f}")
		with col3:
			st.metric("Speech Ratio", f"{speech_analysis.get('speech_ratio', 0):.2f}")
		with col4:
			st.metric("Duration", f"{audio_features.get('duration', 0):.2f}s")
		
		# Audio events
		audio_events = audio_features.get("audio_events", [])
		if audio_events:
			st.write("**Audio Events:**", ", ".join(audio_events))
	
	def render_main_dashboard(self, analysis_result: Dict):
		"""Render the main advanced dashboard"""
		st.title("🧠 OmniNova Advanced Analysis Dashboard")
		
		# Sidebar controls
		with st.sidebar:
			st.header("Analysis Controls")
			show_3d = st.checkbox("Show 3D Scene", value=True)
			show_emotions = st.checkbox("Show Emotion Analysis", value=True)
			show_actions = st.checkbox("Show Action Recognition", value=True)
			show_physics = st.checkbox("Show Physics Analysis", value=True)
			show_audio = st.checkbox("Show Audio Analysis", value=True)
		
		# Main content
		if show_3d and "scene_3d" in analysis_result:
			st.header("3D Scene Reconstruction")
			self.render_3d_scene(analysis_result["scene_3d"])
		
		if show_emotions and "emotion_analysis" in analysis_result:
			st.header("Emotion Analysis")
			self.render_emotion_timeline(analysis_result["emotion_analysis"])
		
		if show_actions and "action_analysis" in analysis_result:
			st.header("Action Recognition")
			self.render_action_analysis(analysis_result["action_analysis"])
		
		if show_physics and ("physics_events" in analysis_result or "physics_predictions" in analysis_result):
			st.header("Physics Analysis")
			self.render_physics_analysis(
				analysis_result.get("physics_events", []),
				analysis_result.get("physics_predictions", {})
			)
		
		if show_audio and "audio_analysis" in analysis_result:
			st.header("Audio Analysis")
			self.render_audio_analysis(analysis_result["audio_analysis"])
