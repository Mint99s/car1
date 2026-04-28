import pygame
import math
import random
from src.car import Car
from src.physics import Physics
from src.config import GAME_CONFIG, SCREEN_WIDTH, SCREEN_HEIGHT

class AICar(Car):
    """AI-controlled car that follows the track with advanced behaviors"""
    
    # Racing line preferences
    RACING_LINE_INNER = 0.25    # Close to inner edge (for corners)
    RACING_LINE_MIDDLE = 0.5    # Middle of track
    RACING_LINE_OUTER = 0.75    # Close to outer edge
    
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
        self.look_ahead_distance = 150  # How far ahead to look
        self.skill_level = random.uniform(0.75, 0.98)  # Skill level 0-1
        self.reaction_time = random.uniform(0.05, 0.2)  # Reaction time in seconds
        self.time_since_last_decision = 0.0
        
        # Racing line preference - each AI has a different preference
        self.racing_line_preference = random.choice([
            self.RACING_LINE_INNER,
            self.RACING_LINE_MIDDLE,
            self.RACING_LINE_OUTER
        ])
        
        # Add some variation to preferred line
        self.line_variation = random.uniform(-0.1, 0.1)
        
        # Random variation to make AI cars different
        self.max_speed = self.max_speed * self.skill_level
        self.turn_speed = self.turn_speed * self.skill_level
        
        # References to other cars (for collision avoidance)
        self.other_cars = []
        
        # Stuck detection and recovery
        self.stuck_timer = 0.0
        self.stuck_position = (x, y)
        self.stuck_threshold = 1.5  # Seconds before considering stuck
        self.recovery_mode = False
        self.recovery_timer = 0.0
        self.recovery_duration = 1.0  # How long to stay in recovery
        
        # Overtaking behavior
        self.is_overtaking = False
        self.overtake_timer = 0.0
        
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
    
    def set_other_cars(self, cars):
        """
        Set references to other cars for collision avoidance
        
        Args:
            cars (list): List of other Car objects
        """
        self.other_cars = cars
    
    def update(self, delta_time=1/60):
        """
        Update AI car state with AI logic
        
        Args:
            delta_time (float): Time since last frame
        """
        # Update decision timer
        self.time_since_last_decision += delta_time
        
        # Check if stuck
        self._check_stuck(delta_time)
        
        # Handle recovery mode
        if self.recovery_mode:
            self._handle_recovery(delta_time)
        else:
            # Make AI decisions based on reaction time
            if self.time_since_last_decision >= self.reaction_time:
                self._make_decision()
                self.time_since_last_decision = 0.0
        
        # Call parent update
        super().update(delta_time)
    
    def _check_stuck(self, delta_time):
        """
        Check if the car is stuck
        
        Args:
            delta_time (float): Time since last frame
        """
        # If we're already in recovery, skip this check
        if self.recovery_mode:
            return
        
        # Check if we've moved significantly
        current_pos = (self.x, self.y)
        distance_moved = math.sqrt(
            (current_pos[0] - self.stuck_position[0]) ** 2 +
            (current_pos[1] - self.stuck_position[1]) ** 2
        )
        
        if distance_moved < 5.0:  # Less than 5 pixels
            self.stuck_timer += delta_time
            
            if self.stuck_timer >= self.stuck_threshold:
                # Car is stuck, enter recovery mode
                self.recovery_mode = True
                self.recovery_timer = 0.0
                self.stuck_timer = 0.0
        else:
            # Car is moving, reset stuck timer
            self.stuck_timer = 0.0
            self.stuck_position = current_pos
    
    def _handle_recovery(self, delta_time):
        """
        Handle recovery mode - try to get unstuck
        
        Args:
            delta_time (float): Time since last frame
        """
        self.recovery_timer += delta_time
        
        if self.recovery_timer < self.recovery_duration:
            # Recovery strategy: reverse and turn
            self.is_braking = False
            self.is_accelerating = False
            
            # Reverse
            if self.speed > -0.5:
                self.speed -= 0.3
            
            # Turn randomly to one side
            if self.recovery_timer < self.recovery_duration * 0.3:
                self.turning_direction = random.choice([-1, 1])
        else:
            # Try to go forward again
            self.recovery_mode = False
            self.stuck_position = (self.x, self.y)
            self.stuck_timer = 0.0
    
    def _make_decision(self):
        """Make AI driving decisions with collision avoidance"""
        # Calculate current position on track
        track_angle = Physics.get_angle_on_track(self.x, self.y, 
                                                 self.track_center_x, 
                                                 self.track_center_y)
        
        # Calculate look ahead angle
        look_ahead_angle = track_angle + self.look_ahead_distance / self.track_outer_radius_x * (180/math.pi)
        look_ahead_angle = look_ahead_angle % 360
        
        # Calculate track width
        track_width_x = self.track_outer_radius_x - self.track_inner_radius_x
        track_width_y = self.track_outer_radius_y - self.track_inner_radius_y
        
        # Base target radius on preferred racing line
        base_target_factor = self.racing_line_preference + self.line_variation
        
        # Check for cars ahead and adjust
        target_factor = self._adjust_for_other_cars(base_target_factor, track_angle)
        
        # Clamp to stay within track
        target_factor = max(0.15, min(0.85, target_factor))
        
        # Calculate target radius
        target_radius_x = self.track_inner_radius_x + track_width_x * target_factor
        target_radius_y = self.track_inner_radius_y + track_width_y * target_factor
        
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
        
        # Handle wrap-around
        if angle_difference > 180:
            angle_difference -= 360
        elif angle_difference < -180:
            angle_difference += 360
        
        # Set turning direction with some smoothing
        if abs(angle_difference) > 3:
            if angle_difference > 0:
                self.turning_direction = 1
            else:
                self.turning_direction = -1
        else:
            self.turning_direction = 0
        
        # Acceleration logic with collision avoidance
        self._decide_acceleration(angle_difference)
    
    def _adjust_for_other_cars(self, base_factor, current_track_angle):
        """
        Adjust target position based on other cars
        
        Args:
            base_factor (float): Base target radius factor
            current_track_angle (float): Current angle on track
            
        Returns:
            float: Adjusted target radius factor
        """
        adjusted_factor = base_factor
        need_to_avoid = False
        avoid_direction = 0  # -1 = move inward, 1 = move outward
        
        for other_car in self.other_cars:
            # Skip self
            if other_car is self:
                continue
            
            # Calculate distance to other car
            dx = other_car.x - self.x
            dy = other_car.y - self.y
            distance = math.sqrt(dx * dx + dy * dy)
            
            # If other car is close
            if distance < 100:
                # Calculate angle to other car relative to our heading
                angle_to_other = math.degrees(math.atan2(dy, dx))
                angle_diff = angle_to_other - self.angle
                
                # Normalize
                if angle_diff > 180:
                    angle_diff -= 360
                elif angle_diff < -180:
                    angle_diff += 360
                
                # Check if other car is ahead (within 90 degrees of our heading)
                if abs(angle_diff) < 90:
                    need_to_avoid = True
                    
                    # Decide which way to go based on relative positions
                    # Calculate both cars' positions on track
                    other_track_angle = Physics.get_angle_on_track(
                        other_car.x, other_car.y,
                        self.track_center_x, self.track_center_y
                    )
                    
                    other_distance_from_center = Physics.get_distance_from_track_center(
                        other_car.x, other_car.y,
                        self.track_center_x, self.track_center_y,
                        self.track_outer_radius_x, self.track_outer_radius_y
                    )
                    
                    self_distance_from_center = Physics.get_distance_from_track_center(
                        self.x, self.y,
                        self.track_center_x, self.track_center_y,
                        self.track_outer_radius_x, self.track_outer_radius_y
                    )
                    
                    # If other car is on our preferred line, choose a different line
                    if distance < 60:
                        # Very close - urgent avoidance
                        if other_distance_from_center < self_distance_from_center:
                            # Other car is inside, go outside
                            avoid_direction = 1
                        else:
                            # Other car is outside, go inside
                            avoid_direction = -1
        
        # Apply avoidance
        if need_to_avoid:
            # Adjust factor significantly
            if avoid_direction == 1:
                # Move outward
                adjusted_factor = min(0.85, base_factor + 0.3)
            elif avoid_direction == -1:
                # Move inward
                adjusted_factor = max(0.15, base_factor - 0.3)
            else:
                # No specific direction - just move away from base factor
                if base_factor < 0.5:
                    adjusted_factor = min(0.85, base_factor + 0.25)
                else:
                    adjusted_factor = max(0.15, base_factor - 0.25)
        
        return adjusted_factor
    
    def _decide_acceleration(self, angle_difference):
        """
        Decide whether to accelerate or brake
        
        Args:
            angle_difference (float): Difference between current angle and target angle
        """
        # Check for cars ahead that might make us slow down
        should_slow_down = False
        for other_car in self.other_cars:
            if other_car is self:
                continue
            
            dx = other_car.x - self.x
            dy = other_car.y - self.y
            distance = math.sqrt(dx * dx + dy * dy)
            
            # If car is ahead and close
            if distance < 80:
                angle_to_other = math.degrees(math.atan2(dy, dx))
                angle_diff = angle_to_other - self.angle
                
                if angle_diff > 180:
                    angle_diff -= 360
                elif angle_diff < -180:
                    angle_diff += 360
                
                # If car is directly ahead
                if abs(angle_diff) < 60:
                    should_slow_down = True
                    break
        
        # Base acceleration on turn angle and distance to other cars
        if should_slow_down:
            # Car ahead - slow down
            if self.speed > self.max_speed * 0.4:
                self.is_braking = True
                self.is_accelerating = False
            else:
                self.is_braking = False
                self.is_accelerating = True
        else:
            # Normal driving
            # Brake if we're going too fast or need to slow down for a turn
            if abs(angle_difference) > 25 and self.speed > self.max_speed * 0.5:
                self.is_braking = True
                self.is_accelerating = False
            else:
                self.is_braking = False
                # Accelerate if we're going slower than max speed
                if self.speed < self.max_speed * 0.85:
                    self.is_accelerating = True
                else:
                    self.is_accelerating = False
    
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
        self.stuck_timer = 0.0
        self.stuck_position = (x, y)
        self.recovery_mode = False
        self.recovery_timer = 0.0
        self.is_overtaking = False
