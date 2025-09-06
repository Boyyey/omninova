from typing import Tuple
import cv2
import numpy as np


def spectral_residual_saliency(bgr: np.ndarray) -> np.ndarray:
	gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
	gray = cv2.GaussianBlur(gray, (3, 3), 0)
	# Fourier transform
	float32 = np.float32(gray)
	dft = cv2.dft(float32, flags=cv2.DFT_COMPLEX_OUTPUT)
	magnitude, angle = cv2.cartToPolar(dft[:, :, 0], dft[:, :, 1])
	log_mag = np.log(magnitude + 1e-8)
	avg = cv2.boxFilter(log_mag, ddepth=-1, ksize=(3, 3))
	residual = log_mag - avg
	new_mag = np.exp(residual)
	cos_a = np.cos(angle)
	sin_a = np.sin(angle)
	real = new_mag * cos_a
	imag = new_mag * sin_a
	idft = cv2.idft(np.dstack([real, imag]))
	sal = cv2.magnitude(idft[:, :, 0], idft[:, :, 1])
	sal = cv2.GaussianBlur(sal, (9, 9), 2.5)
	sal = cv2.normalize(sal, None, 0, 255, cv2.NORM_MINMAX)
	return sal.astype(np.uint8)


def overlay_heatmap(bgr: np.ndarray, saliency: np.ndarray, alpha: float = 0.5) -> np.ndarray:
	sal_color = cv2.applyColorMap(saliency, cv2.COLORMAP_JET)
	vis = cv2.addWeighted(bgr, 1.0, sal_color, alpha, 0)
	return vis
