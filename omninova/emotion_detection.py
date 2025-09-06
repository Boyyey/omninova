from typing import List, Dict, Tuple
import cv2
import numpy as np


class EmotionDetector:
	def __init__(self):
		self.emotion_history = []
		
	def detect_faces(self, frame: np.ndarray) -> List[Tuple[int, int, int, int]]:
		"""Detect faces in the frame"""
		gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
		face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
		faces = face_cascade.detectMultiScale(gray, 1.1, 4)
		return faces
	
	def analyze_facial_features(self, face_roi: np.ndarray) -> Dict:
		"""Analyze facial features to determine emotion"""
		gray = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
		
		# Detect eyes
		eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
		eyes = eye_cascade.detectMultiScale(gray, 1.1, 4)
		
		# Detect mouth
		mouth_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_smile.xml')
		mouths = mouth_cascade.detectMultiScale(gray, 1.1, 4)
		
		# Analyze brightness and contrast
		brightness = np.mean(gray)
		contrast = np.std(gray)
		
		# Simple emotion detection based on facial features
		emotion = "neutral"
		confidence = 0.5
		
		if len(eyes) >= 2:
			# Calculate eye distance and position
			eye_centers = [(x + w//2, y + h//2) for (x, y, w, h) in eyes]
			if len(eye_centers) >= 2:
				eye_distance = np.sqrt((eye_centers[0][0] - eye_centers[1][0])**2 + 
									  (eye_centers[0][1] - eye_centers[1][1])**2)
				
				# Wide eyes (surprise, fear)
				if eye_distance > face_roi.shape[1] * 0.3:
					emotion = "surprised"
					confidence = 0.7
		
		if len(mouths) > 0:
			# Smile detection
			mouth_roi = gray[mouths[0][1]:mouths[0][1]+mouths[0][3], 
							mouths[0][0]:mouths[0][0]+mouths[0][2]]
			if mouth_roi.size > 0:
				mouth_brightness = np.mean(mouth_roi)
				if mouth_brightness > brightness * 1.1:  # Brighter mouth area
					emotion = "happy"
					confidence = 0.8
		
		# Analyze overall facial expression
		if brightness < 80:  # Dark face
			emotion = "sad"
			confidence = 0.6
		elif contrast > 60:  # High contrast
			emotion = "excited"
			confidence = 0.7
		
		return {
			"emotion": emotion,
			"confidence": confidence,
			"eyes_detected": len(eyes),
			"mouths_detected": len(mouths),
			"brightness": brightness,
			"contrast": contrast
		}
	
	def detect_emotions(self, frames: List[np.ndarray]) -> Dict:
		"""Main emotion detection pipeline"""
		all_emotions = []
		face_detections = []
		
		for frame in frames:
			faces = self.detect_faces(frame)
			frame_emotions = []
			
			for (x, y, w, h) in faces:
				face_roi = frame[y:y+h, x:x+w]
				emotion_data = self.analyze_facial_features(face_roi)
				frame_emotions.append(emotion_data)
				all_emotions.append(emotion_data)
			
			face_detections.append({
				"faces_count": len(faces),
				"emotions": frame_emotions
			})
		
		# Analyze emotion trends
		emotion_counts = {}
		confidence_scores = []
		
		for emotion_data in all_emotions:
			emotion = emotion_data["emotion"]
			emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
			confidence_scores.append(emotion_data["confidence"])
		
		# Determine dominant emotion
		dominant_emotion = max(emotion_counts.items(), key=lambda x: x[1])[0] if emotion_counts else "neutral"
		avg_confidence = np.mean(confidence_scores) if confidence_scores else 0.0
		
		return {
			"dominant_emotion": dominant_emotion,
			"emotion_distribution": emotion_counts,
			"average_confidence": avg_confidence,
			"total_faces_detected": sum(fd["faces_count"] for fd in face_detections),
			"frame_emotions": face_detections
		}
