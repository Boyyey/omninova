import streamlit as st
import requests
import tempfile
import os
import time
import json
from omninova.advanced_dashboard import AdvancedDashboard


def main():
	dashboard = AdvancedDashboard()
	
	st.title("🚀 OmniNova - Revolutionary Scene Understanding")
	st.markdown("**The most advanced AI-powered video analysis system ever built**")
	
	# Sidebar
	with st.sidebar:
		st.header("🎛️ Control Panel")
		
		# Analysis type selection
		analysis_type = st.selectbox(
			"Analysis Type",
			["Basic Analysis", "Advanced Analysis", "Real-time Analysis", "3D Reconstruction"]
		)
		
		# Language selection
		language = st.selectbox(
			"Output Language",
			["English", "Spanish", "French", "German", "Japanese", "Chinese"]
		)
		
		# Advanced options
		st.subheader("Advanced Options")
		enable_3d = st.checkbox("Enable 3D Reconstruction", value=True)
		enable_emotion = st.checkbox("Enable Emotion Detection", value=True)
		enable_audio = st.checkbox("Enable Audio Analysis", value=True)
		enable_physics = st.checkbox("Enable Physics Simulation", value=True)
		
		# Model selection
		st.subheader("AI Models")
		use_llm = st.checkbox("Use Large Language Model", value=False)
		use_advanced_vision = st.checkbox("Use Advanced Vision Models", value=False)
	
	# Main content area
	col1, col2 = st.columns([1, 1])
	
	with col1:
		st.header("📹 Video Upload")
		uploaded_file = st.file_uploader(
			"Upload your video for analysis",
			type=["mp4", "mov", "avi", "mkv", "webm"],
			help="Upload any video file for comprehensive AI analysis"
		)
		
		if uploaded_file:
			st.video(uploaded_file)
			
			# Analysis options
			st.subheader("Analysis Configuration")
			max_frames = st.slider("Max Frames to Process", 10, 200, 48)
			quality = st.selectbox("Analysis Quality", ["Fast", "Balanced", "High Quality"])
			
			if st.button("🚀 Start Advanced Analysis", type="primary"):
				with st.spinner("Processing video with advanced AI models..."):
					# Save uploaded file
					with tempfile.TemporaryDirectory() as tmpd:
						video_path = os.path.join(tmpd, uploaded_file.name)
						with open(video_path, "wb") as f:
							f.write(uploaded_file.getbuffer())
						
						# Call analysis API
						api_url = os.getenv("OMNINOVA_API_BASE", "http://localhost:8000")
						
						try:
							with open(video_path, "rb") as f:
								files = {"file": (uploaded_file.name, f, "video/mp4")}
								data = {
									"max_frames": max_frames,
									"quality": quality,
									"enable_3d": enable_3d,
									"enable_emotion": enable_emotion,
									"enable_audio": enable_audio,
									"enable_physics": enable_physics,
									"language": language
								}
								
								response = requests.post(
									f"{api_url}/analyze",
									files=files,
									data=data,
									timeout=300
								)
								
								if response.status_code == 200:
									analysis_result = response.json()
									st.session_state['analysis_result'] = analysis_result
									st.success("✅ Analysis completed successfully!")
								else:
									st.error(f"❌ Analysis failed: {response.text}")
						
						except Exception as e:
							st.error(f"❌ Error during analysis: {str(e)}")
	
	with col2:
		st.header("📊 Analysis Results")
		
		if 'analysis_result' in st.session_state:
			result = st.session_state['analysis_result']
			
			# Basic metrics
			st.subheader("📈 Quick Stats")
			col_a, col_b, col_c = st.columns(3)
			
			with col_a:
				st.metric("Frames Analyzed", result.get("frames_analyzed", 0))
			with col_b:
				st.metric("Objects Detected", result.get("num_objects", 0))
			with col_c:
				duration = result.get("video_info", {}).get("duration", 0)
				st.metric("Duration", f"{duration:.1f}s")
			
			# Language output
			st.subheader("🧠 AI Analysis")
			st.write(result.get("language", "No analysis available"))
			
			# Show overlays
			if result.get("overlay_frame"):
				st.subheader("🎯 Visual Analysis")
				st.image(result["overlay_frame"], caption="Object Detection & Tracking")
			
			if result.get("saliency_frame"):
				st.subheader("👁️ Attention Map")
				st.image(result["saliency_frame"], caption="Saliency Heatmap")
			
			# Advanced dashboard
			if analysis_type == "Advanced Analysis":
				st.markdown("---")
				dashboard.render_main_dashboard(result)
			
			# Export options
			st.subheader("📤 Export Results")
			col_x, col_y, col_z = st.columns(3)
			
			with col_x:
				if st.button("📄 Export JSON"):
					json_str = json.dumps(result, indent=2)
					st.download_button(
						"Download JSON",
						json_str,
						file_name="analysis_result.json",
						mime="application/json"
					)
			
			with col_y:
				if st.button("📊 Export CSV"):
					# Convert to CSV format
					csv_data = "Metric,Value\n"
					csv_data += f"Frames Analyzed,{result.get('frames_analyzed', 0)}\n"
					csv_data += f"Objects Detected,{result.get('num_objects', 0)}\n"
					csv_data += f"Duration,{duration:.1f}\n"
					
					st.download_button(
						"Download CSV",
						csv_data,
						file_name="analysis_result.csv",
						mime="text/csv"
					)
			
			with col_z:
				if st.button("🎬 Download Video"):
					# This would download the annotated video
					st.info("Video download feature coming soon!")
		
		else:
			st.info("👆 Upload a video to see analysis results")
	
	# Footer
	st.markdown("---")
	st.markdown(
		"**OmniNova** - Revolutionary AI-powered scene understanding | "
		"Built with cutting-edge computer vision, machine learning, and 3D reconstruction"
	)


if __name__ == "__main__":
	main()
