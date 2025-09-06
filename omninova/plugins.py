from typing import Callable, Dict


class PluginRegistry:
	def __init__(self) -> None:
		self.perception: Dict[str, Callable] = {}
		self.reasoning: Dict[str, Callable] = {}
		self.scene_graph: Dict[str, Callable] = {}

	def register_perception(self, name: str, fn: Callable) -> None:
		self.perception[name] = fn

	def register_reasoning(self, name: str, fn: Callable) -> None:
		self.reasoning[name] = fn

	def register_scene_graph(self, name: str, fn: Callable) -> None:
		self.scene_graph[name] = fn

	def get(self) -> Dict:
		return {
			"perception": self.perception,
			"reasoning": self.reasoning,
			"scene_graph": self.scene_graph,
		}


PLUGINS = PluginRegistry()
