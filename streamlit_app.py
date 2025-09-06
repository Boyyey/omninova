import streamlit as st
import requests
import tempfile
import os
import time

st.set_page_config(page_title="OmniNova", layout="wide")
st.title("OmniNova: Real-World Scene Understander (Prototype)")

uploaded = st.file_uploader("Upload a short video", type=["mp4", "mov", "avi", "mkv"]) 

api_base = os.getenv("OMNINOVA_API_BASE", "http://localhost:8000")

with st.sidebar:
	st.header("Controls")
	show_metrics = st.checkbox("Show Metrics", value=False)
	metrics_url = f"{api_base}/metrics"

col1, col2 = st.columns([1, 1])

if uploaded:
	with tempfile.TemporaryDirectory() as tmpd:
		path = os.path.join(tmpd, uploaded.name)
		with open(path, "wb") as out:
			out.write(uploaded.getbuffer())
		with col1:
			st.video(path)

		submit_url = f"{api_base}/submit"
		with st.spinner("Submitting job..."):
			with open(path, "rb") as fh:
				files = {"file": (uploaded.name, fh, "application/octet-stream")}
				resp = requests.post(submit_url, files=files, timeout=180)
				jid = resp.json().get("job_id")
				if not jid:
					st.error("Job submission failed")
					st.stop()

		status_url = f"{api_base}/status/{jid}"
		result_url = f"{api_base}/result/{jid}"
		download_url = f"{api_base}/download/{jid}"

		with st.spinner("Processing... This can take a bit."):
			for _ in range(600):
				r = requests.get(status_url, timeout=10).json()
				if r.get("status") == "completed":
					break
				if r.get("status") == "failed":
					st.error(f"Job failed: {r.get('error')}")
					st.stop()
				time.sleep(0.5)

		resj = requests.get(result_url, timeout=60).json()

		with col2:
			if "error" in resj:
				st.error(resj["error"])
				st.stop()
			if resj.get("overlay_frame"):
				st.image(resj["overlay_frame"], caption="Overlay (first frame)")
			if resj.get("saliency_frame"):
				st.image(resj["saliency_frame"], caption="Saliency (first frame)")
			st.subheader("Language Output")
			st.write(resj.get("language", ""))
			st.subheader("Scene Graph (text)")
			st.code(resj.get("scene_graph_text", ""))
			st.subheader("High-level Events")
			st.json(resj.get("events", []))
			st.subheader("Predicted Trajectories")
			st.json(resj.get("future_trajs", {}))
			st.subheader("Collision Risks")
			st.json(resj.get("collision_risks", []))
			st.subheader("Timeline")
			st.json(resj.get("timeline", []))
			st.download_button("Download annotated video", data=requests.get(download_url).content, file_name="annotated.mp4")

if show_metrics:
	try:
		m = requests.get(metrics_url, timeout=5).json()
		st.sidebar.subheader("Metrics")
		st.sidebar.json(m)
	except Exception as e:
		st.sidebar.error(f"Metrics error: {e}")
