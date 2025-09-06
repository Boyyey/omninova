from typing import Optional
import os


def generate_response(prompt: str) -> Optional[str]:
	api_key = os.getenv('OPENAI_API_KEY')
	base_url = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
	model = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')
	if not api_key:
		return None
	try:
		import requests
		headers = {
			"Authorization": f"Bearer {api_key}",
			"Content-Type": "application/json",
		}
		payload = {
			"model": model,
			"messages": [
				{"role": "system", "content": "You are a helpful assistant for scene understanding."},
				{"role": "user", "content": prompt},
			],
			"temperature": 0.4,
		}
		resp = requests.post(f"{base_url}/chat/completions", json=payload, headers=headers, timeout=60)
		data = resp.json()
		return data["choices"][0]["message"]["content"].strip()
	except Exception:
		return None
