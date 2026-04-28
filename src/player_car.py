import pygame
from src.car import Car
from src.config import GAME_CONFIG

class PlayerCar(Car):
    """Player-controlled car"""
    
    def __init__(self, x=None, y=None, angle=None):
        """
        Initialize player car
        
        Args:
            x (float, optional): X position, uses config default if None
            y (float, optional): Y position, uses config default if None
            angle (float, optional): Angle, uses config default if None
        """
        # Use config defaults if not provided
        if x is None:
            x = GAME_CONFIG['start_position'][0]
        if y is None:
            y = GAME_CONFIG['start_position'][1]
        if angle is None:
            angle = GAME_CONFIG['start_angle']
        
        # Call parent constructor
        super().__init__(x, y, angle, 'assets/cars/player_car.png', is_ai=False)
        
    def handle_input(self, keys):
        """
        Handle keyboard input for player control
        
        Args:
            keys (pygame.key.get_pressed()): Current keyboard state
        """
        # Reset all controls first
        self.is_accelerating = False
        self.is_braking = False
        self.turning_direction = 0
        
        # Acceleration (W or UP arrow)
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            self.is_accelerating = True
        
        # Braking/Reverse (S or DOWN arrow)
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            self.is_braking = True
        
        # Turning left (A or LEFT arrow)
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.turning_direction = -1
        
        # Turning right (D or RIGHT arrow)
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.turning_direction = 1
    
    def update(self, delta_time=1/60, keys=None):
        """
        Update player car state with input handling
        
        Args:
            delta_time (float): Time since last frame
            keys (pygame.key.get_pressed(), optional): Keyboard state
        """
        # Handle input if provided
        if keys is not None:
            self.handle_input(keys)
        
        # Call parent update
        super().update(delta_time)
    
    def reset(self):
        """Reset player car to starting position"""
        x = GAME_CONFIG['start_position'][0]
        y = GAME_CONFIG['start_position'][1]
        angle = GAME_CONFIG['start_angle']
        super().reset(x, y, angle)
