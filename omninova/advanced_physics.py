from typing import List, Dict, Tuple
import numpy as np
import math


class PhysicsEngine:
	def __init__(self):
		self.gravity = 9.81  # m/s^2
		self.air_resistance = 0.1
		
	def calculate_trajectory(self, initial_pos: Tuple[float, float], 
						   initial_vel: Tuple[float, float], 
						   time_steps: int = 10, 
						   dt: float = 0.1) -> List[Tuple[float, float]]:
		"""Calculate realistic trajectory with physics"""
		positions = [initial_pos]
		x, y = initial_pos
		vx, vy = initial_vel
		
		for _ in range(time_steps):
			# Apply gravity
			vy += self.gravity * dt
			
			# Apply air resistance
			vx *= (1 - self.air_resistance * dt)
			vy *= (1 - self.air_resistance * dt)
			
			# Update position
			x += vx * dt
			y += vy * dt
			
			positions.append((x, y))
		
		return positions
	
	def detect_collision(self, pos1: Tuple[float, float], pos2: Tuple[float, float], 
						radius1: float = 10.0, radius2: float = 10.0) -> bool:
		"""Detect collision between two circular objects"""
		distance = math.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)
		return distance < (radius1 + radius2)
	
	def calculate_impact_force(self, mass: float, velocity: Tuple[float, float]) -> float:
		"""Calculate impact force based on mass and velocity"""
		speed = math.sqrt(velocity[0]**2 + velocity[1]**2)
		return mass * speed
	
	def simulate_elastic_collision(self, pos1: Tuple[float, float], vel1: Tuple[float, float],
								  pos2: Tuple[float, float], vel2: Tuple[float, float],
								  mass1: float = 1.0, mass2: float = 1.0) -> Tuple[Tuple[float, float], Tuple[float, float]]:
		"""Simulate elastic collision between two objects"""
		# Calculate relative velocity
		rel_vel_x = vel1[0] - vel2[0]
		rel_vel_y = vel1[1] - vel2[1]
		
		# Calculate collision normal
		dx = pos2[0] - pos1[0]
		dy = pos2[1] - pos1[1]
		distance = math.sqrt(dx**2 + dy**2)
		
		if distance == 0:
			return vel1, vel2
		
		nx = dx / distance
		ny = dy / distance
		
		# Calculate relative velocity along collision normal
		rel_vel_norm = rel_vel_x * nx + rel_vel_y * ny
		
		# Calculate impulse
		impulse = 2 * rel_vel_norm / (mass1 + mass2)
		
		# Calculate new velocities
		new_vel1 = (vel1[0] - impulse * mass2 * nx, vel1[1] - impulse * mass2 * ny)
		new_vel2 = (vel2[0] + impulse * mass1 * nx, vel2[1] + impulse * mass1 * ny)
		
		return new_vel1, new_vel2
	
	def analyze_physics_events(self, tracks: Dict[int, Dict], 
							  collision_threshold: float = 20.0) -> List[Dict]:
		"""Analyze physics events in the scene"""
		events = []
		track_ids = list(tracks.keys())
		
		for i in range(len(track_ids)):
			for j in range(i + 1, len(track_ids)):
				id1, id2 = track_ids[i], track_ids[j]
				track1, track2 = tracks[id1], tracks[id2]
				
				# Get latest positions
				pos1 = track1["centroids"][-1]
				pos2 = track2["centroids"][-1]
				
				# Check for collision
				if self.detect_collision(pos1, pos2, collision_threshold, collision_threshold):
					# Calculate velocities
					vel1 = track1.get("velocity", (0, 0))
					vel2 = track2.get("velocity", (0, 0))
					
					# Calculate impact force
					force = self.calculate_impact_force(1.0, vel1)
					
					events.append({
						"type": "collision",
						"objects": [id1, id2],
						"position": pos1,
						"force": force,
						"velocity1": vel1,
						"velocity2": vel2
					})
		
		return events
	
	def predict_physics_outcome(self, tracks: Dict[int, Dict], 
							  prediction_steps: int = 5) -> Dict:
		"""Predict physics-based outcomes"""
		predictions = {}
		
		for track_id, track in tracks.items():
			# Get current state
			pos = track["centroids"][-1]
			vel = track.get("velocity", (0, 0))
			
			# Predict trajectory
			trajectory = self.calculate_trajectory(pos, vel, prediction_steps)
			
			# Calculate kinetic energy
			speed = math.sqrt(vel[0]**2 + vel[1]**2)
			kinetic_energy = 0.5 * 1.0 * speed**2  # Assuming unit mass
			
			predictions[track_id] = {
				"predicted_trajectory": trajectory,
				"kinetic_energy": kinetic_energy,
				"final_position": trajectory[-1],
				"speed": speed
			}
		
		return predictions
