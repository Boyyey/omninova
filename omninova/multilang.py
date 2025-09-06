from typing import Dict, List, Optional
import json
import os


class MultiLanguageSupport:
	def __init__(self):
		self.supported_languages = {
			"en": "English",
			"es": "Spanish", 
			"fr": "French",
			"de": "German",
			"it": "Italian",
			"pt": "Portuguese",
			"ru": "Russian",
			"ja": "Japanese",
			"ko": "Korean",
			"zh": "Chinese"
		}
		self.current_language = "en"
		self.translations = self.load_translations()
	
	def load_translations(self) -> Dict:
		"""Load translation files"""
		translations = {}
		for lang_code in self.supported_languages.keys():
			try:
				with open(f"translations/{lang_code}.json", 'r', encoding='utf-8') as f:
					translations[lang_code] = json.load(f)
			except FileNotFoundError:
				# Create default translations if files don't exist
				translations[lang_code] = self.get_default_translations()
		return translations
	
	def get_default_translations(self) -> Dict:
		"""Get default English translations"""
		return {
			"scene_analysis": "Scene Analysis",
			"motion_detected": "Motion Detected",
			"objects_found": "Objects Found",
			"emotion_detected": "Emotion Detected",
			"action_recognized": "Action Recognized",
			"physics_events": "Physics Events",
			"video_duration": "Video Duration",
			"processing_status": "Processing Status",
			"analysis_complete": "Analysis Complete",
			"error_occurred": "Error Occurred"
		}
	
	def translate_text(self, text: str, target_lang: str = None) -> str:
		"""Translate text to target language"""
		if target_lang is None:
			target_lang = self.current_language
		
		if target_lang not in self.supported_languages:
			return text
		
		# Simple translation lookup
		translations = self.translations.get(target_lang, {})
		return translations.get(text, text)
	
	def translate_analysis_result(self, result: Dict, target_lang: str = None) -> Dict:
		"""Translate entire analysis result"""
		if target_lang is None:
			target_lang = self.current_language
		
		translated_result = result.copy()
		
		# Translate common fields
		translatable_fields = [
			"scene_type", "motion_pattern", "dominant_emotion", 
			"detected_actions", "language", "content_type"
		]
		
		for field in translatable_fields:
			if field in translated_result:
				translated_result[field] = self.translate_text(
					str(translated_result[field]), target_lang
				)
		
		return translated_result
	
	def detect_language(self, text: str) -> str:
		"""Simple language detection based on character patterns"""
		# Count different character types
		ascii_chars = sum(1 for c in text if ord(c) < 128)
		cyrillic_chars = sum(1 for c in text if '\u0400' <= c <= '\u04FF')
		chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
		hiragana_chars = sum(1 for c in text if '\u3040' <= c <= '\u309f')
		katakana_chars = sum(1 for c in text if '\u30a0' <= c <= '\u30ff')
		
		total_chars = len(text)
		if total_chars == 0:
			return "en"
		
		# Determine language based on character distribution
		if chinese_chars / total_chars > 0.3:
			return "zh"
		elif hiragana_chars / total_chars > 0.1 or katakana_chars / total_chars > 0.1:
			return "ja"
		elif cyrillic_chars / total_chars > 0.3:
			return "ru"
		elif ascii_chars / total_chars > 0.8:
			return "en"
		else:
			return "en"  # Default to English
	
	def set_language(self, lang_code: str):
		"""Set current language"""
		if lang_code in self.supported_languages:
			self.current_language = lang_code
	
	def get_supported_languages(self) -> Dict[str, str]:
		"""Get list of supported languages"""
		return self.supported_languages
	
	def create_translation_file(self, lang_code: str, translations: Dict):
		"""Create a new translation file"""
		os.makedirs("translations", exist_ok=True)
		with open(f"translations/{lang_code}.json", 'w', encoding='utf-8') as f:
			json.dump(translations, f, ensure_ascii=False, indent=2)
