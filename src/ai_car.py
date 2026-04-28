import pygame
import math
import random
from src.car import Car
from src.physics import Physics
from src.config import GAME_CONFIG, SCREEN_WIDTH, SCREEN_HEIGHT

class AICar(Car):
    """AI-controlled car that follows the track"""
    
    def __init__(self, car_id, x, y, angle, image_path):
        """
        Initialize AI car
        
        Args:
            car_id (int): Unique identifier for this AI car
            x (float): Initial x position
            y (float): Initial y position
            angle (float): Initial angle
            image_path (str): Path to car image
        """
        super().__init__(x, y, angle, image_path, is_ai=True)
        
        self.car_id = car_id
        
        # Track boundaries (will be set later)
        self.track_center_x = SCREEN_WIDTH / 2
        self.track_center_y = SCREEN_HEIGHT / 2
        self.track_outer_radius_x = (SCREEN_WIDTH - 200) / 2
        self.track_outer_radius_y = (SCREEN_HEIGHT - 200) / 2
        self.track_inner_radius_x = self.track_outer_radius_x - 160
        self.track_inner_radius_y = self.track_outer_radius_y - 160
        
        # AI behavior parameters
        self.target_angle = angle
        self.look_ahead_distance = 100  # How far ahead to look
        self.skill_level = random.uniform(0.7, 0.95)  # Skill level 0-1
        self.reaction_time = random.uniform(0.1, 0.3)  # Reaction time in seconds
        self.time_since_last_decision = 0.0
        
        # Random variation to make AI cars different
        self.max_speed = self.max_speed * self.skill_level
        self.turn_speed = self.turn_speed * self.skill_level
        
    def set_track_boundaries(self, center_x, center_y, outer_radius_x, outer_radius_y, 
                              inner_radius_x, inner_radius_y):
        """
        Set track boundaries for AI navigation
        
        Args:
            center_x (float): Track center x
            center_y (float): Track center y
            outer_radius_x (float): Outer radius x
            outer_radius_y (float): Outer radius y
            inner_radius_x (float): Inner radius x
            inner_radius_y (float): Inner radius y
        """
        self.track_center_x = center_x
        self.track_center_y = center_y
        self.track_outer_radius_x = outer_radius_x
        self.track_outer_radius_y = outer_radius_y
        self.track_inner_radius_x = inner_radius_x
        self.track_inner_radius_y = inner_radius_y
    
    def update(self, delta_time=1/60):
        """
        Update AI car state with AI logic
        
        Args:
            delta_time (float): Time since last frame
        """
        # Update decision timer
        self.time_since_last_decision += delta_time
        
        # Make AI decisions based on reaction time
        if self.time_since_last_decision >= self.reaction_time:
            self._make_decision()
            self.time_since_last_decision = 0.0
        
        # Call parent update
        super().update(delta_time)
    
    def _make_decision(self):
        """Make AI driving decisions"""
        # Calculate current position on track
        track_angle = Physics.get_angle_on_track(self.x, self.y, 
                                                 self.track_center_x, 
                                                 self.track_center_y)
        
        # Calculate distance from track center
        distance_from_center = Physics.get_distance_from_track_center(
            self.x, self.y, 
            self.track_center_x, self.track_center_y,
            self.track_outer_radius_x, self.track_outer_radius_y
        )
        
        # Calculate target position (look ahead on track)
        look_ahead_angle = track_angle + self.look_ahead_distance / self.track_outer_radius_x * (180/math.pi)
        
        # Normalize look ahead angle
        look_ahead_angle = look_ahead_angle % 360
        
        # Calculate target position coordinates
        target_radius_factor = 0.5  # Aim for middle of track
        # Add some randomness to make it more interesting
        target_radius_factor += random.uniform(-0.2, 0.2)
        
        # Clamp to stay within track
        target_radius_factor = max(0.3, min(0.7, target_radius_factor))
        
        # Calculate target radius based on track width
        track_width_x = self.track_outer_radius_x - self.track_inner_radius_x
        track_width_y = self.track_outer_radius_y - self.track_inner_radius_y
        
        target_radius_x = self.track_inner_radius_x + track_width_x * target_radius_factor
        target_radius_y = self.track_inner_radius_y + track_width_y * target_radius_factor
        
        # Calculate target position
        rad_angle = math.radians(look_ahead_angle)
        target_x = self.track_center_x + target_radius_x * math.cos(rad_angle)
        target_y = self.track_center_y - target_radius_y * math.sin(rad_angle)
        
        # Calculate angle to target
        dx = target_x - self.x
        dy = self.y - target_y  # Invert for pygame coordinate system
        
        target_angle_rad = math.atan2(dy, dx)
        target_angle_deg = math.degrees(target_angle_rad)
        
        # Normalize target angle
        if target_angle_deg < 0:
            target_angle_deg += 360
        
        self.target_angle = target_angle_deg
        
        # Calculate steering direction
        angle_difference = self.target_angle - self.angle
        
        # Handle wrap-around (e.g., 350 degrees to 10 degrees)
        if angle_difference > 180:
            angle_difference -= 360
        elif angle_difference < -180:
            angle_difference += 360
        
        # Set turning direction
        if abs(angle_difference) > 5:  # Dead zone
            if angle_difference > 0:
                self.turning_direction = 1  # Turn right
            else:
                self.turning_direction = -1  # Turn left
        else:
            self.turning_direction = 0  # Go straight
        
        # Acceleration logic
        # Accelerate if we're going slower than max speed
        if self.speed < self.max_speed * 0.9:
            self.is_accelerating = True
            self.is_braking = False
        else:
            self.is_accelerating = False
        
        # Brake if we're going too fast or need to slow down for a turn
        if abs(angle_difference) > 30 and self.speed > self.max_speed * 0.6:
            self.is_braking = True
            self.is_accelerating = False
        else:
            self.is_braking = False
    
    def reset(self, x, y, angle):
        """
        Reset AI car to starting position
        
        Args:
            x (float): Reset x position
            y (float): Reset y position
            angle (float): Reset angle
        """
        super().reset(x, y, angle)
        self.time_since_last_decision = 0.0
        self.target_angle = angle
