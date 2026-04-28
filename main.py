# -*- coding: utf-8 -*-
import pygame
import math
import sys

# Import game modules
from src.config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE, COLORS, GAME_CONFIG
from src.player_car import PlayerCar
from src.ai_car import AICar
from src.collision import CollisionManager
from src.game_manager import GameManager
from src.ui_manager import UIManager

class RacingGame:
    """Main game class that orchestrates all game components"""
    
    def __init__(self):
        """Initialize the racing game"""
        # Initialize pygame
        pygame.init()
        
        # Set up display
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        
        # Clock for controlling FPS
        self.clock = pygame.time.Clock()
        
        # Load track image
        self.track_image = pygame.image.load('assets/track/track.png').convert()
        
        # Load obstacle images
        self.rock_image = pygame.image.load('assets/obstacles/rock.png').convert_alpha()
        self.cone_image = pygame.image.load('assets/obstacles/cone.png').convert_alpha()
        
        # Initialize game components
        self._initialize_components()
        
    def _initialize_components(self):
        """Initialize all game components"""
        # Create player car
        self.player_car = PlayerCar()
        
        # Create AI cars with staggered start positions
        # Player is at (600, 700)
        # AI cars should be behind player in a staggered formation
        self.ai_cars = []
        
        # Staggered start positions: each row has 2 cars, spaced vertically
        # This creates a proper grid formation
        ai_start_positions = [
            # Row 1 (closest to player) - left and right
            (560, 700),   # Left of player, same y
            (640, 700),   # Right of player, same y
            # Row 2 - further back
            (600, 760),   # Middle, behind
        ]
        
        for i in range(GAME_CONFIG['num_ai_cars']):
            car_id = i + 1
            x, y = ai_start_positions[i] if i < len(ai_start_positions) else (500 + i * 50, 700 + i * 60)
            ai_car = AICar(
                car_id=car_id,
                x=x,
                y=y,
                angle=GAME_CONFIG['start_angle'],
                image_path=f'assets/cars/ai{car_id}_car.png'
            )
            self.ai_cars.append(ai_car)
        
        # Create collision manager
        self.collision_manager = CollisionManager()
        self.collision_manager.load_track_boundaries('assets/track/boundaries.txt')
        
        # Set track boundaries for AI cars
        for ai_car in self.ai_cars:
            ai_car.set_track_boundaries(
                center_x=self.collision_manager.track_center_x,
                center_y=self.collision_manager.track_center_y,
                outer_radius_x=self.collision_manager.track_outer_radius_x,
                outer_radius_y=self.collision_manager.track_outer_radius_y,
                inner_radius_x=self.collision_manager.track_inner_radius_x,
                inner_radius_y=self.collision_manager.track_inner_radius_y
            )
        
        # Set other cars reference for collision avoidance
        self._update_ai_car_references()
        
        # Add some obstacles
        self._add_obstacles()
        
        # Create game manager
        self.game_manager = GameManager()
        
        # Create UI manager
        self.ui_manager = UIManager()
    
    def _update_ai_car_references(self):
        """Update AI cars with references to all other cars for collision avoidance"""
        all_cars = [self.player_car] + self.ai_cars
        for ai_car in self.ai_cars:
            ai_car.set_other_cars(all_cars)
        
    def _add_obstacles(self):
        """Add obstacles to the track"""
        track_center_x = SCREEN_WIDTH / 2
        track_center_y = SCREEN_HEIGHT / 2
        outer_radius_x = (SCREEN_WIDTH - 200) / 2
        outer_radius_y = (SCREEN_HEIGHT - 200) / 2
        track_width = 160
        inner_radius_x = outer_radius_x - track_width
        inner_radius_y = outer_radius_y - track_width
        
        # Add obstacles at various positions around the track
        obstacle_angles = [45, 135, 225, 315]  # Angles in degrees
        
        for angle_deg in obstacle_angles:
            angle_rad = math.radians(angle_deg)
            
            # Place obstacles in different positions on the track
            for offset in [0.3, 0.7]:  # Offset from inner edge
                mid_radius_x = inner_radius_x + track_width * offset
                mid_radius_y = inner_radius_y + track_width * offset
                
                x = track_center_x + mid_radius_x * math.cos(angle_rad)
                y = track_center_y - mid_radius_y * math.sin(angle_rad)
                
                # Randomly choose obstacle type
                import random
                if random.random() > 0.5:
                    image = self.rock_image
                    radius = 20
                else:
                    image = self.cone_image
                    radius = 15
                
                self.collision_manager.add_obstacle(x, y, radius, image)
    
    def _reset_game(self):
        """Reset the game to initial state"""
        # Reset player car
        self.player_car.reset()
        
        # Reset AI cars with staggered start positions
        ai_start_positions = [
            (560, 700),   # Left of player, same y
            (640, 700),   # Right of player, same y
            (600, 760),   # Middle, behind
        ]
        
        for i, ai_car in enumerate(self.ai_cars):
            x, y = ai_start_positions[i] if i < len(ai_start_positions) else (500 + i * 50, 700 + i * 60)
            ai_car.reset(x, y, GAME_CONFIG['start_angle'])
        
        # Update AI car references after reset
        self._update_ai_car_references()
        
        # Reset game manager
        self.game_manager = GameManager()
    
    def run(self):
        """Main game loop"""
        running = True
        
        while running:
            # Calculate delta time
            delta_time = self.clock.tick(FPS) / 1000.0
            
            # Get mouse position
            mouse_pos = pygame.mouse.get_pos()
            
            # Event handling
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        self._handle_click(mouse_pos)
                
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        # Toggle pause
                        if self.game_manager.game_state == 'playing':
                            self.game_manager.game_state = 'paused'
                        elif self.game_manager.game_state == 'paused':
                            self.game_manager.game_state = 'playing'
            
            # Get keyboard state
            keys = pygame.key.get_pressed()
            
            # Update game based on state
            self._update_game(delta_time, keys, mouse_pos)
            
            # Update display
            pygame.display.flip()
        
        # Quit pygame
        pygame.quit()
        sys.exit()
    
    def _update_game(self, delta_time, keys, mouse_pos):
        """
        Update game state and render
        
        Args:
            delta_time (float): Time since last frame
            keys (pygame.key.get_pressed()): Keyboard state
            mouse_pos (tuple): Mouse position
        """
        # Clear screen
        self.screen.fill(COLORS['grass'])
        
        if self.game_manager.game_state == 'menu':
            # Draw menu
            button_states = self.ui_manager.draw_menu_screen(self.screen, mouse_pos)
            
        elif self.game_manager.game_state == 'playing':
            # Update game
            self._update_playing(delta_time, keys)
            
            # Draw game
            self._draw_game()
            
            # Draw HUD
            all_cars = [self.player_car] + self.ai_cars
            self.ui_manager.draw_game_hud(self.screen, self.player_car, 
                                          self.game_manager, all_cars)
            
        elif self.game_manager.game_state == 'paused':
            # Draw game in background
            self._draw_game()
            
            # Draw pause screen
            button_states = self.ui_manager.draw_pause_screen(self.screen, mouse_pos)
            
        elif self.game_manager.game_state == 'finished':
            # Draw game in background
            self._draw_game()
            
            # Draw finish screen
            button_states = self.ui_manager.draw_finish_screen(self.screen, 
                                                                self.game_manager, 
                                                                mouse_pos)
    
    def _update_playing(self, delta_time, keys):
        """
        Update game when in playing state
        
        Args:
            delta_time (float): Time since last frame
            keys (pygame.key.get_pressed()): Keyboard state
        """
        # Update player car
        self.player_car.update(delta_time, keys)
        
        # Update AI cars
        for ai_car in self.ai_cars:
            ai_car.update(delta_time)
        
        # Check collisions
        self.collision_manager.check_all_collisions(self.player_car, self.ai_cars)
        
        # Update game manager (laps, timing, ranking)
        all_cars = [self.player_car] + self.ai_cars
        self.game_manager.update(delta_time, self.player_car, self.ai_cars)
    
    def _draw_game(self):
        """Draw the game world"""
        # Draw track
        self.screen.blit(self.track_image, (0, 0))
        
        # Draw obstacles
        self.collision_manager.draw_obstacles(self.screen)
        
        # Draw checkpoints (semi-transparent for debugging)
        # self.game_manager.draw_checkpoints(self.screen)
        
        # Draw AI cars
        for ai_car in self.ai_cars:
            ai_car.draw(self.screen)
        
        # Draw player car (on top of AI cars)
        self.player_car.draw(self.screen)
    
    def _handle_click(self, mouse_pos):
        """
        Handle mouse clicks
        
        Args:
            mouse_pos (tuple): Mouse position (x, y)
        """
        if self.game_manager.game_state == 'menu':
            # Check if clicking start button
            button_rect = pygame.Rect(0, 0, self.ui_manager.button_width, 
                                      self.ui_manager.button_height)
            button_rect.center = (SCREEN_WIDTH // 2, 400)
            
            if button_rect.collidepoint(mouse_pos):
                # Start game
                self._reset_game()
                self.game_manager.start_race()
            
            # Check quit button
            quit_rect = pygame.Rect(0, 0, self.ui_manager.button_width, 
                                    self.ui_manager.button_height)
            quit_rect.center = (SCREEN_WIDTH // 2, 500)
            
            if quit_rect.collidepoint(mouse_pos):
                pygame.event.post(pygame.event.Event(pygame.QUIT))
        
        elif self.game_manager.game_state == 'paused':
            # Check resume button
            resume_rect = pygame.Rect(0, 0, self.ui_manager.button_width, 
                                      self.ui_manager.button_height)
            resume_rect.center = (SCREEN_WIDTH // 2, 350)
            
            if resume_rect.collidepoint(mouse_pos):
                self.game_manager.game_state = 'playing'
            
            # Check menu button
            menu_rect = pygame.Rect(0, 0, self.ui_manager.button_width, 
                                    self.ui_manager.button_height)
            menu_rect.center = (SCREEN_WIDTH // 2, 450)
            
            if menu_rect.collidepoint(mouse_pos):
                self._reset_game()
                self.game_manager.game_state = 'menu'
        
        elif self.game_manager.game_state == 'finished':
            # Check race again button
            restart_rect = pygame.Rect(0, 0, self.ui_manager.button_width, 
                                       self.ui_manager.button_height)
            restart_rect.center = (SCREEN_WIDTH // 2 - 120, 300)
            
            # Calculate actual position based on results
            results = self.game_manager.get_race_results()
            button_y = 305 + len(results) * 55
            
            restart_rect.center = (SCREEN_WIDTH // 2 - 120, button_y)
            
            if restart_rect.collidepoint(mouse_pos):
                self._reset_game()
                self.game_manager.start_race()
            
            # Check menu button
            menu_rect = pygame.Rect(0, 0, self.ui_manager.button_width, 
                                    self.ui_manager.button_height)
            menu_rect.center = (SCREEN_WIDTH // 2 + 120, button_y)
            
            if menu_rect.collidepoint(mouse_pos):
                self._reset_game()
                self.game_manager.game_state = 'menu'

if __name__ == "__main__":
    # Create and run the game
    game = RacingGame()
    game.run()
