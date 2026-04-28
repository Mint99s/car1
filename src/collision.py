import pygame
import math
from src.physics import Physics
from src.config import SCREEN_WIDTH, SCREEN_HEIGHT

class CollisionManager:
    """Manages collision detection and response for all game objects"""
    
    def __init__(self):
        """Initialize collision manager"""
        # Track boundaries
        self.track_center_x = SCREEN_WIDTH / 2
        self.track_center_y = SCREEN_HEIGHT / 2
        self.track_outer_radius_x = (SCREEN_WIDTH - 200) / 2
        self.track_outer_radius_y = (SCREEN_HEIGHT - 200) / 2
        self.track_inner_radius_x = self.track_outer_radius_x - 160
        self.track_inner_radius_y = self.track_outer_radius_y - 160
        
        # Track width for collision detection
        self.track_width = 160
        
        # Obstacles list
        self.obstacles = []
        
    def load_track_boundaries(self, filepath):
        """
        Load track boundaries from file
        
        Args:
            filepath (str): Path to boundaries file
        """
        try:
            with open(filepath, 'r') as f:
                for line in f:
                    line = line.strip()
                    if ':' in line:
                        key, value = line.split(':')
                        values = [float(v) for v in value.split(',')]
                        
                        if key == 'outer_center':
                            self.track_center_x, self.track_center_y = values
                        elif key == 'outer_radius':
                            self.track_outer_radius_x, self.track_outer_radius_y = values
                        elif key == 'inner_radius':
                            self.track_inner_radius_x, self.track_inner_radius_y = values
                        elif key == 'track_width':
                            self.track_width = values[0]
        except FileNotFoundError:
            print(f"Warning: Track boundaries file not found: {filepath}")
        except Exception as e:
            print(f"Error loading track boundaries: {e}")
    
    def add_obstacle(self, x, y, radius, image=None):
        """
        Add an obstacle to collision detection
        
        Args:
            x (float): Obstacle x position
            y (float): Obstacle y position
            radius (float): Collision radius
            image (pygame.Surface, optional): Obstacle image
        """
        self.obstacles.append({
            'x': x,
            'y': y,
            'radius': radius,
            'image': image
        })
    
    def check_track_collision(self, car):
        """
        Check if car is outside track boundaries
        
        Args:
            car (Car): The car to check
            
        Returns:
            bool: True if colliding with boundary
        """
        # Get car position
        x, y = car.get_position()
        
        # Calculate distance from track center (normalized)
        distance_from_center = Physics.get_distance_from_track_center(
            x, y, 
            self.track_center_x, self.track_center_y,
            self.track_outer_radius_x, self.track_outer_radius_y
        )
        
        # Calculate normalized track width
        track_normalized_width = (self.track_outer_radius_x - self.track_inner_radius_x) / self.track_outer_radius_x
        inner_normalized_radius = self.track_inner_radius_x / self.track_outer_radius_x
        
        # Check if outside track
        # distance_from_center should be between inner_normalized_radius and 1.0
        if distance_from_center > 1.0:
            # Outside outer boundary
            return True
        elif distance_from_center < inner_normalized_radius:
            # Inside inner boundary
            return True
        
        return False
    
    def check_obstacle_collision(self, car):
        """
        Check if car is colliding with any obstacle
        
        Args:
            car (Car): The car to check
            
        Returns:
            dict or None: Collision info if collision, None otherwise
        """
        car_x, car_y = car.get_position()
        car_radius = car.collision_radius
        
        for obstacle in self.obstacles:
            # Calculate distance between car and obstacle
            dx = car_x - obstacle['x']
            dy = car_y - obstacle['y']
            distance = math.sqrt(dx * dx + dy * dy)
            
            # Check for collision
            if distance < car_radius + obstacle['radius']:
                return obstacle
        
        return None
    
    def check_car_collision(self, car1, car2):
        """
        Check collision between two cars
        
        Args:
            car1 (Car): First car
            car2 (Car): Second car
            
        Returns:
            bool: True if colliding
        """
        x1, y1 = car1.get_position()
        x2, y2 = car2.get_position()
        
        dx = x1 - x2
        dy = y1 - y2
        distance = math.sqrt(dx * dx + dy * dy)
        
        # Use combined collision radii
        min_distance = car1.collision_radius + car2.collision_radius
        
        return distance < min_distance
    
    def handle_track_collision(self, car):
        """
        Handle track boundary collision response
        
        Args:
            car (Car): The car that collided
        """
        # Get car position
        x, y = car.get_position()
        
        # Calculate angle on track
        track_angle = Physics.get_angle_on_track(x, y, 
                                                 self.track_center_x, 
                                                 self.track_center_y)
        
        # Calculate normalized distance from center
        distance_from_center = Physics.get_distance_from_track_center(
            x, y, 
            self.track_center_x, self.track_center_y,
            self.track_outer_radius_x, self.track_outer_radius_y
        )
        
        # Calculate normalized track dimensions
        track_normalized_width = (self.track_outer_radius_x - self.track_inner_radius_x) / self.track_outer_radius_x
        inner_normalized_radius = self.track_inner_radius_x / self.track_outer_radius_x
        middle_normalized_radius = inner_normalized_radius + track_normalized_width / 2
        
        # Calculate target position (middle of track)
        rad_angle = math.radians(track_angle)
        
        # Calculate actual track width for this angle
        # Since it's an ellipse, track width varies, but we'll approximate
        target_radius_x = self.track_inner_radius_x + (self.track_outer_radius_x - self.track_inner_radius_x) / 2
        target_radius_y = self.track_inner_radius_y + (self.track_outer_radius_y - self.track_inner_radius_y) / 2
        
        target_x = self.track_center_x + target_radius_x * math.cos(rad_angle)
        target_y = self.track_center_y - target_radius_y * math.sin(rad_angle)
        
        # Move car back to track
        car.set_position(target_x, target_y)
        
        # Reduce speed significantly (like hitting a barrier)
        car.speed *= 0.3
        
        # Set collision state
        car.is_colliding = True
    
    def handle_obstacle_collision(self, car, obstacle):
        """
        Handle obstacle collision response
        
        Args:
            car (Car): The car that collided
            obstacle (dict): Obstacle info
        """
        car_x, car_y = car.get_position()
        obs_x = obstacle['x']
        obs_y = obstacle['y']
        
        # Calculate collision normal (from obstacle to car)
        dx = car_x - obs_x
        dy = car_y - obs_y
        distance = math.sqrt(dx * dx + dy * dy)
        
        if distance > 0:
            # Normalize
            nx = dx / distance
            ny = dy / distance
            
            # Move car away from obstacle
            push_distance = car.collision_radius + obstacle['radius'] - distance + 2
            new_x = car_x + nx * push_distance
            new_y = car_y + ny * push_distance
            
            car.set_position(new_x, new_y)
        
        # Reduce speed
        car.speed *= 0.5
        
        # Set collision state
        car.is_colliding = True
    
    def handle_car_collision(self, car1, car2):
        """
        Handle collision response between two cars
        
        Args:
            car1 (Car): First car
            car2 (Car): Second car
        """
        x1, y1 = car1.get_position()
        x2, y2 = car2.get_position()
        
        # Calculate collision normal
        dx = x1 - x2
        dy = y1 - y2
        distance = math.sqrt(dx * dx + dy * dy)
        
        if distance > 0:
            # Normalize
            nx = dx / distance
            ny = dy / distance
            
            # Separate cars
            push_distance = car1.collision_radius + car2.collision_radius - distance + 1
            half_push = push_distance / 2
            
            # Move both cars away from each other
            new_x1 = x1 + nx * half_push
            new_y1 = y1 + ny * half_push
            car1.set_position(new_x1, new_y1)
            
            new_x2 = x2 - nx * half_push
            new_y2 = y2 - ny * half_push
            car2.set_position(new_x2, new_y2)
        
        # Reduce speeds
        car1.speed *= 0.6
        car2.speed *= 0.6
        
        # Set collision states
        car1.is_colliding = True
        car2.is_colliding = True
    
    def check_all_collisions(self, player_car, ai_cars):
        """
        Check and handle all collisions for all cars
        
        Args:
            player_car (PlayerCar): The player's car
            ai_cars (list): List of AICar objects
        """
        all_cars = [player_car] + ai_cars
        
        # Check track and obstacle collisions for each car
        for car in all_cars:
            # Track collision
            if self.check_track_collision(car):
                self.handle_track_collision(car)
            
            # Obstacle collision
            obstacle = self.check_obstacle_collision(car)
            if obstacle:
                self.handle_obstacle_collision(car, obstacle)
        
        # Check car-to-car collisions
        for i in range(len(all_cars)):
            for j in range(i + 1, len(all_cars)):
                car1 = all_cars[i]
                car2 = all_cars[j]
                
                if self.check_car_collision(car1, car2):
                    self.handle_car_collision(car1, car2)
    
    def draw_obstacles(self, screen):
        """
        Draw all obstacles on screen
        
        Args:
            screen (pygame.Surface): The screen to draw on
        """
        for obstacle in self.obstacles:
            if obstacle['image']:
                # Draw image if available
                rect = obstacle['image'].get_rect(center=(obstacle['x'], obstacle['y']))
                screen.blit(obstacle['image'], rect)
            else:
                # Draw a circle as placeholder
                pygame.draw.circle(screen, (139, 137, 137), 
                                 (int(obstacle['x']), int(obstacle['y'])), 
                                 int(obstacle['radius']))
