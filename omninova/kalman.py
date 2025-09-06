from typing import Tuple
import numpy as np


class KalmanCV:
	def __init__(self, x: float, y: float):
		# State: [x, y, vx, vy]
		self.state = np.array([x, y, 0.0, 0.0], dtype=float)
		self.P = np.eye(4) * 100.0
		self.F = np.eye(4)
		self.H = np.zeros((2, 4))
		self.H[0, 0] = 1.0
		self.H[1, 1] = 1.0
		self.Q = np.eye(4) * 0.1
		self.R = np.eye(2) * 5.0

	def predict(self, dt: float = 1.0) -> None:
		self.F[0, 2] = dt
		self.F[1, 3] = dt
		self.state = self.F @ self.state
		self.P = self.F @ self.P @ self.F.T + self.Q

	def update(self, z: Tuple[float, float]) -> None:
		zv = np.array(z, dtype=float)
		y = zv - (self.H @ self.state)
		S = self.H @ self.P @ self.H.T + self.R
		K = self.P @ self.H.T @ np.linalg.inv(S)
		self.state = self.state + K @ y
		I = np.eye(4)
		self.P = (I - K @ self.H) @ self.P

	def position(self) -> Tuple[float, float]:
		return float(self.state[0]), float(self.state[1])

	def velocity(self) -> Tuple[float, float]:
		return float(self.state[2]), float(self.state[3])
