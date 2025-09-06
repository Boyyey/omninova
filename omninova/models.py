from typing import Optional, Tuple, List
import numpy as np

# Optional torch-based models
try:
	import torch
	export_torch = True
except Exception:
	export_torch = False
	torch = None  # type: ignore


class OptionalMiDaS:
	def __init__(self) -> None:
		self.available = False
		self.model = None
		self.transform = None
		if export_torch:
			try:
				self.model = torch.hub.load('intel-isl/MiDaS', 'DPT_Small')
				self.model.eval()
				self.transform = torch.hub.load('intel-isl/MiDaS', 'transforms').small_transform
				self.available = True
			except Exception:
				self.available = False

	def infer(self, frame_bgr: np.ndarray) -> Optional[np.ndarray]:
		if not self.available or self.model is None or self.transform is None:
			return None
		with torch.no_grad():
			import cv2
			img = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
			inp = self.transform(img).unsqueeze(0)
			pred = self.model(inp)
			pred = torch.nn.functional.interpolate(
				pred.unsqueeze(1), size=img.shape[:2], mode='bicubic', align_corners=False
			).squeeze().cpu().numpy()
			# Normalize to [0,1]
			pred = (pred - pred.min()) / (pred.max() - pred.min() + 1e-8)
			return pred.astype(np.float32)


class OptionalSAM:
	def __init__(self) -> None:
		self.available = False
		self.predictor = None
		# Placeholder: real SAM integration would load a checkpoint and run prompt-based masks
		try:
			import segment_anything  # type: ignore
			self.available = True
		except Exception:
			self.available = False

	def segment(self, frame_bgr: np.ndarray) -> Optional[List[np.ndarray]]:
		# Return None to use fallback segmentation
		return None
