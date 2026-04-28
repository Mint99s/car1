import pygame
import math
from src.config import PLAYER_SPEED, AI_SPEED
from src.physics import Physics

class Car:
    """Base class for all cars (player and AI)"""
    
    def __init__(self, x, y, angle, image_path, is_ai=False):
        """
        Initialize a car
        
        Args:
            x (float): Initial x position
            y (float): Initial y position
            angle (float): Initial angle in degrees (0 = right, 90 = up)
            image_path (str): Path to car image
            is_ai (bool): Whether this is an AI car
        """
        # Position and angle
        self.x = x
        self.y = y
        self.angle = angle  # In degrees, 0 = right, 90 = up
        
        # Speed and movement
        self.speed = 0.0
        self.max_speed = AI_SPEED['max_speed'] if is_ai else PLAYER_SPEED['max_speed']
        self.acceleration = AI_SPEED['acceleration'] if is_ai else PLAYER_SPEED['acceleration']
        self.deceleration = AI_SPEED['deceleration'] if is_ai else PLAYER_SPEED['deceleration']
        self.turn_speed = AI_SPEED['turn_speed'] if is_ai else PLAYER_SPEED['turn_speed']
        self.friction = AI_SPEED['friction'] if is_ai else PLAYER_SPEED['friction']
        
        # Movement controls
        self.is_accelerating = False
        self.is_braking = False
        self.turning_direction = 0  # -1 = left, 0 = straight, 1 = right
        
        # Image and rendering
        self.original_image = pygame.image.load(image_path).convert_alpha()
        self.image = self.original_image.copy()
        self.rect = self.image.get_rect(center=(self.x, self.y))
        
        # Collision
        self.collision_radius = min(self.rect.width, self.rect.height) / 2 - 5
        
        # Game stats
        self.lap = 0
        self.lap_time = 0.0
        self.best_lap_time = float('inf')
        self.total_time = 0.0
        self.checkpoints_passed = []
        self.position = 0  # Race position
        self.is_ai = is_ai
        
        # Collision state
        self.is_colliding = False
        
    def update(self, delta_time=1/60):
        """
        Update car position and state
        
        Args:
            delta_time (float): Time since last frame (in seconds)
        """
        # Update lap time
        self.lap_time += delta_time
        self.total_time += delta_time
        
        # Handle acceleration
        if self.is_accelerating:
            self.speed = Physics.accelerate(self.speed, self.acceleration, self.max_speed, True)
        elif self.is_braking:
            self.speed = Physics.decelerate(self.speed, self.deceleration, -self.max_speed * 0.5)
        else:
            self.speed = Physics.apply_friction(self.speed, self.friction)
        
        # Handle turning (only when moving)
        if abs(self.speed) > 0.1:
            # Improved turn curve: better low-speed control
            # Use a smoother curve that allows good turning even at moderate speeds
            speed_ratio = abs(self.speed) / self.max_speed
            
            # Non-linear turn factor: good at low speed, slightly reduced at high speed
            # This makes the car feel more responsive and controllable
            if speed_ratio < 0.15:
                # Very low speed: good turning for parking/maneuvering
                turn_factor = 0.7
            elif speed_ratio < 0.5:
                # Low to medium speed: maximum turning
                turn_factor = 1.0
            else:
                # High speed: slightly reduced turning for stability
                turn_factor = max(0.5, 1.0 - (speed_ratio - 0.5) * 0.8)
            
            effective_turn_speed = self.turn_speed * turn_factor
            
            # If reversing, reverse the steering
            if self.speed < 0:
                effective_turn_speed *= -1
            
            self.angle = Physics.calculate_new_angle(self.angle, effective_turn_speed, self.turning_direction)
        
        # Update position
        self.x, self.y = Physics.calculate_new_position(self.x, self.y, self.speed, self.angle)
        
        # Update image rotation
        self._rotate_image()
        
        # Reset collision state
        self.is_colliding = False
    
    def _rotate_image(self):
        """Rotate the car image based on current angle"""
        # Pygame's rotation is counter-clockwise, so we need to adjust
        rotated_image = pygame.transform.rotate(self.original_image, self.angle - 90)
        self.image = rotated_image
        self.rect = self.image.get_rect(center=(self.x, self.y))
    
    def get_rect(self):
        """Get the car's collision rect"""
        return self.rect
    
    def get_position(self):
        """Get car position"""
        return (self.x, self.y)
    
    def set_position(self, x, y):
        """Set car position"""
        self.x = x
        self.y = y
        self.rect.center = (x, y)
    
    def stop(self):
        """Stop the car completely"""
        self.speed = 0.0
        self.is_accelerating = False
        self.is_braking = False
        self.turning_direction = 0
    
    def reset(self, x, y, angle):
        """
        Reset car to initial state
        
        Args:
            x (float): Reset x position
            y (float): Reset y position
            angle (float): Reset angle
        """
        self.x = x
        self.y = y
        self.angle = angle
        self.speed = 0.0
        self.is_accelerating = False
        self.is_braking = False
        self.turning_direction = 0
        self.lap = 0
        self.lap_time = 0.0
        self.total_time = 0.0
        self.checkpoints_passed = []
        self._rotate_image()
    
    def draw(self, screen):
        """
        Draw the car on the screen
        
        Args:
            screen (pygame.Surface): The screen to draw on
        """
        screen.blit(self.image, self.rect)
