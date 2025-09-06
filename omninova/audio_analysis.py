from typing import List, Dict, Optional
import numpy as np
import cv2


class AudioAnalyzer:
	def __init__(self):
		self.audio_features = []
		
	def extract_audio_from_video(self, video_path: str) -> Optional[np.ndarray]:
		"""Extract audio from video file"""
		try:
			import librosa
			audio, sr = librosa.load(video_path, sr=None)
			return audio, sr
		except ImportError:
			# Fallback: return None if librosa not available
			return None, None
	
	def analyze_audio_features(self, audio: np.ndarray, sr: int) -> Dict:
		"""Analyze audio features for scene understanding"""
		if audio is None or len(audio) == 0:
			return {"error": "No audio data available"}
		
		# Basic audio features
		rms_energy = np.sqrt(np.mean(audio**2))
		spectral_centroid = np.mean(np.abs(np.fft.fft(audio)))
		zero_crossing_rate = np.mean(librosa.feature.zero_crossing_rate(audio)[0])
		
		# Detect audio events
		audio_events = []
		
		# Silence detection
		if rms_energy < 0.01:
			audio_events.append("silence")
		# Music detection (high spectral centroid)
		elif spectral_centroid > 1000:
			audio_events.append("music")
		# Speech detection (moderate energy, some zero crossings)
		elif 0.01 < rms_energy < 0.1 and zero_crossing_rate > 0.01:
			audio_events.append("speech")
		# Noise detection
		else:
			audio_events.append("noise")
		
		# Detect audio intensity changes
		chunk_size = len(audio) // 10
		energy_chunks = []
		for i in range(0, len(audio), chunk_size):
			chunk = audio[i:i+chunk_size]
			if len(chunk) > 0:
				energy_chunks.append(np.sqrt(np.mean(chunk**2)))
		
		# Detect crescendo/decrescendo
		if len(energy_chunks) > 1:
			energy_trend = np.polyfit(range(len(energy_chunks)), energy_chunks, 1)[0]
			if energy_trend > 0.001:
				audio_events.append("crescendo")
			elif energy_trend < -0.001:
				audio_events.append("decrescendo")
		
		return {
			"rms_energy": float(rms_energy),
			"spectral_centroid": float(spectral_centroid),
			"zero_crossing_rate": float(zero_crossing_rate),
			"audio_events": audio_events,
			"duration": len(audio) / sr,
			"sample_rate": sr
		}
	
	def detect_speech_content(self, audio: np.ndarray, sr: int) -> Dict:
		"""Detect speech content and characteristics"""
		if audio is None:
			return {"error": "No audio data"}
		
		# Simple speech detection based on energy patterns
		chunk_size = int(sr * 0.1)  # 100ms chunks
		energy_chunks = []
		
		for i in range(0, len(audio), chunk_size):
			chunk = audio[i:i+chunk_size]
			if len(chunk) > 0:
				energy_chunks.append(np.sqrt(np.mean(chunk**2)))
		
		# Detect speech segments
		speech_threshold = np.mean(energy_chunks) * 0.5
		speech_segments = [i for i, energy in enumerate(energy_chunks) if energy > speech_threshold]
		
		# Calculate speech statistics
		speech_ratio = len(speech_segments) / len(energy_chunks) if energy_chunks else 0
		
		# Detect speech patterns
		speech_patterns = []
		if speech_ratio > 0.7:
			speech_patterns.append("continuous_speech")
		elif speech_ratio > 0.3:
			speech_patterns.append("intermittent_speech")
		else:
			speech_patterns.append("minimal_speech")
		
		return {
			"speech_ratio": speech_ratio,
			"speech_segments": len(speech_segments),
			"speech_patterns": speech_patterns,
			"total_chunks": len(energy_chunks)
		}
	
	def analyze_video_audio(self, video_path: str) -> Dict:
		"""Complete audio analysis for video"""
		audio, sr = self.extract_audio_from_video(video_path)
		
		if audio is None:
			return {"error": "Audio extraction failed"}
		
		audio_features = self.analyze_audio_features(audio, sr)
		speech_analysis = self.detect_speech_content(audio, sr)
		
		return {
			"audio_features": audio_features,
			"speech_analysis": speech_analysis,
			"has_audio": True
		}
