from flask import Flask, request, jsonify, send_file
import tempfile
import os

from omninova.pipeline import analyze_video
from omninova.jobs import JobQueue
from omninova.video import write_annotated_video
from omninova.perception import read_video_frames, run_perception
from omninova.prediction import predict_positions, forecast_collisions
from omninova.timeline import build_timeline, export_timeline_json
from omninova.metrics import METRICS

app = Flask(__name__)

job_queue = JobQueue(num_workers=2)


@app.route("/health", methods=["GET"])
def health():
	return jsonify({"status": "ok"})


@app.route("/metrics", methods=["GET"])
def metrics():
	return jsonify(METRICS.snapshot())


@app.route("/analyze", methods=["POST"])
def analyze():
	if "file" not in request.files:
		return jsonify({"error": "No file uploaded"}), 400
	f = request.files["file"]
	if f.filename == "":
		return jsonify({"error": "Empty filename"}), 400

	with tempfile.TemporaryDirectory() as tmpd:
		path = os.path.join(tmpd, f.filename)
		f.save(path)
		result = analyze_video(path)
		METRICS.inc("requests.analyze")
		return jsonify(result)


# Async pipeline: submit -> poll status -> fetch result -> download video


def _run_full_pipeline(video_path: str) -> dict:
	# Read frames
	frames = read_video_frames(video_path, max_frames=120)
	perception = run_perception(frames)
	per_frame_bboxes = [p.bboxes for p in perception]
	# Lightweight analysis
	from omninova.pipeline import analyze_video as base_analyze
	base = base_analyze(video_path, max_frames=120)
	# Predictions and timeline
	tracks = base.get("tracks", {})
	future = predict_positions(tracks, steps=5, dt=1.0)
	collisions = forecast_collisions(future)
	timeline = build_timeline(collisions, base.get("language", ""))
	# Annotated video
	out_dir = tempfile.mkdtemp()
	out_path = os.path.join(out_dir, "annotated.mp4")
	video_path_out = write_annotated_video(frames, per_frame_bboxes, base.get("language", ""), out_path)
	# Package
	base["future_trajs"] = future
	base["collision_risks"] = collisions
	base["timeline"] = timeline
	base["video_path"] = video_path_out
	METRICS.inc("jobs.completed")
	return base


@app.route("/submit", methods=["POST"])
def submit():
	if "file" not in request.files:
		return jsonify({"error": "No file uploaded"}), 400
	f = request.files["file"]
	if f.filename == "":
		return jsonify({"error": "Empty filename"}), 400

	tmpd = tempfile.mkdtemp()
	path = os.path.join(tmpd, f.filename)
	f.save(path)
	job_id = job_queue.submit(_run_full_pipeline, path)
	METRICS.inc("jobs.submitted")
	return jsonify({"job_id": job_id})


@app.route("/status/<job_id>", methods=["GET"])
def status(job_id: str):
	job = job_queue.get(job_id)
	if job is None:
		return jsonify({"error": "not_found"}), 404
	return jsonify({"job_id": job.id, "status": job.status, "error": job.error})


@app.route("/result/<job_id>", methods=["GET"])
def result(job_id: str):
	job = job_queue.get(job_id)
	if job is None:
		return jsonify({"error": "not_found"}), 404
	if job.status != "completed":
		return jsonify({"error": "not_ready", "status": job.status}), 400
	return jsonify(job.result)


@app.route("/download/<job_id>", methods=["GET"])
def download(job_id: str):
	job = job_queue.get(job_id)
	if job is None:
		return jsonify({"error": "not_found"}), 404
	if job.status != "completed":
		return jsonify({"error": "not_ready", "status": job.status}), 400
	video_path = job.result.get("video_path") if job.result else None
	if not video_path or not os.path.exists(video_path):
		return jsonify({"error": "missing_video"}), 404
	return send_file(video_path, mimetype="video/mp4", as_attachment=True, download_name="annotated.mp4")


if __name__ == "__main__":
	app.run(host="0.0.0.0", port=8000, debug=True)
