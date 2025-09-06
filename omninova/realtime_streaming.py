from typing import Callable, Optional
import cv2
import threading
import time
import base64
import json
from flask import Flask, Response, request
from flask_socketio import SocketIO, emit


class RealtimeProcessor:
	def __init__(self, processing_callback: Optional[Callable] = None):
		self.processing_callback = processing_callback
		self.is_streaming = False
		self.frame_buffer = []
		self.max_buffer_size = 30  # 1 second at 30fps
		
	def process_frame(self, frame: np.ndarray) -> Dict:
		"""Process a single frame in real-time"""
		# Basic frame processing
		height, width = frame.shape[:2]
		
		# Detect motion
		if len(self.frame_buffer) > 0:
			prev_frame = self.frame_buffer[-1]
			diff = cv2.absdiff(frame, prev_frame)
			motion_score = np.mean(diff)
		else:
			motion_score = 0.0
		
		# Add to buffer
		self.frame_buffer.append(frame.copy())
		if len(self.frame_buffer) > self.max_buffer_size:
			self.frame_buffer.pop(0)
		
		# Basic analysis
		analysis = {
			"timestamp": time.time(),
			"frame_size": (width, height),
			"motion_score": float(motion_score),
			"buffer_size": len(self.frame_buffer)
		}
		
		# Call custom processing if available
		if self.processing_callback:
			custom_analysis = self.processing_callback(frame)
			analysis.update(custom_analysis)
		
		return analysis
	
	def start_streaming(self, video_source: int = 0):
		"""Start real-time video streaming"""
		self.is_streaming = True
		cap = cv2.VideoCapture(video_source)
		
		while self.is_streaming:
			ret, frame = cap.read()
			if not ret:
				break
			
			# Process frame
			analysis = self.process_frame(frame)
			
			# Emit to clients (if using WebSocket)
			# This would be implemented with SocketIO
			
			time.sleep(1/30)  # 30 FPS
		
		cap.release()
	
	def stop_streaming(self):
		"""Stop real-time streaming"""
		self.is_streaming = False


class StreamingAPI:
	def __init__(self):
		self.app = Flask(__name__)
		self.socketio = SocketIO(self.app, cors_allowed_origins="*")
		self.processor = RealtimeProcessor()
		self.setup_routes()
	
	def setup_routes(self):
		@self.app.route('/stream')
		def stream():
			"""Video streaming route"""
			def generate():
				cap = cv2.VideoCapture(0)
				while True:
					ret, frame = cap.read()
					if not ret:
						break
					
					# Process frame
					analysis = self.processor.process_frame(frame)
					
					# Encode frame
					_, buffer = cv2.imencode('.jpg', frame)
					frame_bytes = buffer.tobytes()
					
					# Create response with frame and analysis
					response = {
						"frame": base64.b64encode(frame_bytes).decode('utf-8'),
						"analysis": analysis
					}
					
					yield f"data: {json.dumps(response)}\n\n"
					time.sleep(1/30)
				
				cap.release()
			
			return Response(generate(), mimetype='text/plain')
		
		@self.socketio.on('connect')
		def handle_connect():
			emit('status', {'message': 'Connected to real-time stream'})
		
		@self.socketio.on('disconnect')
		def handle_disconnect():
			emit('status', {'message': 'Disconnected from stream'})
	
	def run(self, host='0.0.0.0', port=5000, debug=False):
		"""Run the streaming API"""
		self.socketio.run(self.app, host=host, port=port, debug=debug)
