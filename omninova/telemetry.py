from typing import Dict, Any

class Telemetry:
	def __init__(self, enabled: bool = False) -> None:
		self.enabled = enabled

	def emit(self, event: str, fields: Dict[str, Any]) -> None:
		if not self.enabled:
			return
		# Placeholder: send to remote collector
		pass


TELEMETRY = Telemetry(enabled=False)
