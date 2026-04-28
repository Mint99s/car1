import pygame
import math
from src.physics import Physics
from src.config import GAME_CONFIG, SCREEN_WIDTH, SCREEN_HEIGHT

class GameManager:
    """Manages game state, laps, timing, and ranking"""
    
    def __init__(self, laps_to_win=GAME_CONFIG['laps_to_win']):
        """
        Initialize game manager
        
        Args:
            laps_to_win (int): Number of laps needed to win
        """
        self.laps_to_win = laps_to_win
        self.game_state = 'menu'  # 'menu', 'playing', 'paused', 'finished'
        self.total_time = 0.0
        
        # Start/Finish line position
        self.start_line_x = 580
        self.start_line_y = 100
        self.start_line_width = 40
        self.start_line_height = 160  # Track width
        
        # Checkpoints (positions around the track)
        self.checkpoints = []
        self._setup_checkpoints()
        
        # Race results
        self.race_results = []
        self.finish_count = 0
        
    def _setup_checkpoints(self):
        """Setup checkpoints around the track"""
        # For an elliptical track, place checkpoints at key angles
        # Angles in degrees (0 = right, 90 = up)
        track_center_x = SCREEN_WIDTH / 2
        track_center_y = SCREEN_HEIGHT / 2
        outer_radius_x = (SCREEN_WIDTH - 200) / 2
        outer_radius_y = (SCREEN_HEIGHT - 200) / 2
        track_width = 160
        inner_radius_x = outer_radius_x - track_width
        inner_radius_y = outer_radius_y - track_width
        
        # Checkpoint angles (around the track)
        checkpoint_angles = [0, 90, 180, 270]  # Four checkpoints
        
        for angle_deg in checkpoint_angles:
            angle_rad = math.radians(angle_deg)
            
            # Calculate middle of track for checkpoint
            mid_radius_x = inner_radius_x + track_width / 2
            mid_radius_y = inner_radius_y + track_width / 2
            
            x = track_center_x + mid_radius_x * math.cos(angle_rad)
            y = track_center_y - mid_radius_y * math.sin(angle_rad)
            
            self.checkpoints.append({
                'x': x,
                'y': y,
                'radius': 40,
                'angle': angle_deg,
                'index': len(self.checkpoints)
            })
    
    def start_race(self):
        """Start the race"""
        self.game_state = 'playing'
        self.total_time = 0.0
        self.race_results = []
        self.finish_count = 0
    
    def update(self, delta_time, player_car, ai_cars):
        """
        Update game state
        
        Args:
            delta_time (float): Time since last frame
            player_car (PlayerCar): The player's car
            ai_cars (list): List of AI cars
        """
        if self.game_state != 'playing':
            return
        
        self.total_time += delta_time
        
        # Check all cars for laps and checkpoints
        all_cars = [player_car] + ai_cars
        
        for car in all_cars:
            self._check_lap_completion(car)
            self._check_checkpoints(car)
        
        # Update rankings
        self._update_rankings(player_car, ai_cars)
        
        # Check if race is finished
        self._check_race_finish(player_car, ai_cars)
    
    def _check_lap_completion(self, car):
        """
        Check if a car has completed a lap
        
        Args:
            car (Car): The car to check
        """
        # Get car position and angle
        x, y = car.get_position()
        
        # Check if car is crossing start/finish line
        # Start line is vertical at the top of the track
        if (self.start_line_x <= x <= self.start_line_x + self.start_line_width and
            self.start_line_y <= y <= self.start_line_y + self.start_line_height):
            
            # Check if car is moving in the correct direction (downward)
            # Get track angle at car position
            track_center_x = SCREEN_WIDTH / 2
            track_center_y = SCREEN_HEIGHT / 2
            
            track_angle = Physics.get_angle_on_track(x, y, track_center_x, track_center_y)
            
            # Check if car has passed all checkpoints since last lap
            if len(car.checkpoints_passed) >= len(self.checkpoints):
                # Car has passed all checkpoints, count the lap
                car.lap += 1
                
                # Update best lap time
                if car.lap_time < car.best_lap_time:
                    car.best_lap_time = car.lap_time
                
                # Reset lap time
                car.lap_time = 0.0
                
                # Clear checkpoints
                car.checkpoints_passed = []
                
                # Check if this car finished the race
                if car.lap >= self.laps_to_win and car not in [r['car'] for r in self.race_results]:
                    self.finish_count += 1
                    self.race_results.append({
                        'car': car,
                        'position': self.finish_count,
                        'total_time': car.total_time,
                        'is_player': not car.is_ai
                    })
    
    def _check_checkpoints(self, car):
        """
        Check if a car has passed a checkpoint
        
        Args:
            car (Car): The car to check
        """
        x, y = car.get_position()
        
        for checkpoint in self.checkpoints:
            # Check if car is close enough to checkpoint
            dx = x - checkpoint['x']
            dy = y - checkpoint['y']
            distance = math.sqrt(dx * dx + dy * dy)
            
            if distance < checkpoint['radius']:
                # Check if this checkpoint hasn't been passed in this lap
                if checkpoint['index'] not in car.checkpoints_passed:
                    # Check if it's the next logical checkpoint
                    # (allow some flexibility, but prevent cheating)
                    expected_checkpoint = len(car.checkpoints_passed) % len(self.checkpoints)
                    
                    # Allow checkpoint if it's the next one or if car has 0 checkpoints
                    if checkpoint['index'] == expected_checkpoint or len(car.checkpoints_passed) == 0:
                        car.checkpoints_passed.append(checkpoint['index'])
    
    def _update_rankings(self, player_car, ai_cars):
        """
        Update race rankings based on current position
        
        Args:
            player_car (PlayerCar): The player's car
            ai_cars (list): List of AI cars
        """
        all_cars = [player_car] + ai_cars
        
        # Sort cars by lap, then by checkpoint progress, then by distance
        def get_rank_key(car):
            # Calculate progress: lap * 1000 + checkpoints_passed
            lap_progress = car.lap * len(self.checkpoints) + len(car.checkpoints_passed)
            
            # Add distance to next checkpoint for more accuracy
            x, y = car.get_position()
            next_checkpoint_idx = len(car.checkpoints_passed) % len(self.checkpoints)
            next_checkpoint = self.checkpoints[next_checkpoint_idx]
            
            dx = x - next_checkpoint['x']
            dy = y - next_checkpoint['y']
            distance_to_next = -math.sqrt(dx * dx + dy * dy)  # Negative for descending sort
            
            return (lap_progress, distance_to_next)
        
        # Sort cars
        sorted_cars = sorted(all_cars, key=get_rank_key, reverse=True)
        
        # Assign positions
        for position, car in enumerate(sorted_cars, 1):
            car.position = position
    
    def _check_race_finish(self, player_car, ai_cars):
        """
        Check if the race is finished
        
        Args:
            player_car (PlayerCar): The player's car
            ai_cars (list): List of AI cars
        """
        all_cars = [player_car] + ai_cars
        finished_cars = [c for c in all_cars if c.lap >= self.laps_to_win]
        
        # If player has finished, end the game
        if player_car.lap >= self.laps_to_win:
            self.game_state = 'finished'
    
    def get_race_results(self):
        """
        Get formatted race results
        
        Returns:
            list: Sorted list of race results
        """
        # Sort results by position
        return sorted(self.race_results, key=lambda r: r['position'])
    
    def format_time(self, seconds):
        """
        Format time in seconds to minutes:seconds.milliseconds
        
        Args:
            seconds (float): Time in seconds
            
        Returns:
            str: Formatted time string
        """
        import math
        if seconds == float('inf') or math.isnan(seconds):
            return "--:--.---"
        
        minutes = int(seconds // 60)
        seconds_remaining = seconds % 60
        return f"{minutes:02d}:{seconds_remaining:06.3f}"
    
    def draw_checkpoints(self, screen):
        """
        Draw checkpoints on screen (for debugging)
        
        Args:
            screen (pygame.Surface): The screen to draw on
        """
        # Draw start/finish line
        pygame.draw.rect(screen, (0, 0, 0), 
                        (self.start_line_x, self.start_line_y, 
                         self.start_line_width, self.start_line_height), 2)
        
        # Draw checkpoints (semi-transparent green circles)
        checkpoint_surface = pygame.Surface((80, 80), pygame.SRCALPHA)
        pygame.draw.circle(checkpoint_surface, (0, 255, 0, 50), (40, 40), 40)
        
        for checkpoint in self.checkpoints:
            rect = checkpoint_surface.get_rect(center=(checkpoint['x'], checkpoint['y']))
            screen.blit(checkpoint_surface, rect)
