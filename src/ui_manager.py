import pygame
from src.config import SCREEN_WIDTH, SCREEN_HEIGHT, COLORS, GAME_CONFIG

class UIManager:
    """Manages all user interface elements"""
    
    def __init__(self):
        """Initialize UI manager"""
        # Fonts
        self.font_large = None
        self.font_medium = None
        self.font_small = None
        self._initialize_fonts()
        
        # Button dimensions
        self.button_width = 200
        self.button_height = 50
        
    def _initialize_fonts(self):
        """Initialize pygame fonts"""
        # Default system font
        pygame.font.init()
        self.font_large = pygame.font.SysFont('Arial', 48, bold=True)
        self.font_medium = pygame.font.SysFont('Arial', 32, bold=True)
        self.font_small = pygame.font.SysFont('Arial', 24)
        
    def draw_text(self, screen, text, x, y, font, color=COLORS['white'], center=True):
        """
        Draw text on screen
        
        Args:
            screen (pygame.Surface): The screen to draw on
            text (str): Text to draw
            x (int): X position
            y (int): Y position
            font (pygame.font.Font): Font to use
            color (tuple): RGB color tuple
            center (bool): Whether to center text on x,y
        """
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        
        if center:
            text_rect.center = (x, y)
        else:
            text_rect.topleft = (x, y)
            
        screen.blit(text_surface, text_rect)
        return text_rect
    
    def draw_button(self, screen, text, x, y, mouse_pos, font=None):
        """
        Draw a button and check if it's hovered
        
        Args:
            screen (pygame.Surface): The screen to draw on
            text (str): Button text
            x (int): Button center x
            y (int): Button center y
            mouse_pos (tuple): Current mouse position (x, y)
            font (pygame.font.Font, optional): Font to use
            
        Returns:
            bool: True if mouse is hovering over button
        """
        if font is None:
            font = self.font_medium
            
        # Calculate button rect
        button_rect = pygame.Rect(0, 0, self.button_width, self.button_height)
        button_rect.center = (x, y)
        
        # Check hover
        is_hovered = button_rect.collidepoint(mouse_pos)
        
        # Draw button
        if is_hovered:
            pygame.draw.rect(screen, COLORS['light_gray'], button_rect, border_radius=10)
            pygame.draw.rect(screen, COLORS['white'], button_rect, 3, border_radius=10)
        else:
            pygame.draw.rect(screen, COLORS['dark_gray'], button_rect, border_radius=10)
            pygame.draw.rect(screen, COLORS['light_gray'], button_rect, 2, border_radius=10)
        
        # Draw text
        self.draw_text(screen, text, x, y, font, 
                      COLORS['white'] if is_hovered else COLORS['light_gray'])
        
        return is_hovered
    
    def draw_menu_screen(self, screen, mouse_pos):
        """
        Draw the main menu screen
        
        Args:
            screen (pygame.Surface): The screen to draw on
            mouse_pos (tuple): Current mouse position
            
        Returns:
            dict: Dictionary with button hover states
        """
        # Draw background
        screen.fill(COLORS['dark_gray'])
        
        # Draw title
        self.draw_text(screen, "TOP-DOWN RACING", SCREEN_WIDTH // 2, 150, 
                      self.font_large, COLORS['yellow'])
        
        self.draw_text(screen, "GAME", SCREEN_WIDTH // 2, 210, 
                      self.font_large, COLORS['yellow'])
        
        # Draw subtitle
        self.draw_text(screen, f"Complete {GAME_CONFIG['laps_to_win']} Laps to Win!", 
                      SCREEN_WIDTH // 2, 300, self.font_small, COLORS['light_gray'])
        
        # Draw buttons
        start_hovered = self.draw_button(screen, "START RACE", 
                                         SCREEN_WIDTH // 2, 400, mouse_pos)
        
        quit_hovered = self.draw_button(screen, "QUIT", 
                                        SCREEN_WIDTH // 2, 500, mouse_pos)
        
        # Draw controls info
        controls_text = [
            "Controls:",
            "W / UP Arrow - Accelerate",
            "S / DOWN Arrow - Brake / Reverse",
            "A / LEFT Arrow - Turn Left",
            "D / RIGHT Arrow - Turn Right"
        ]
        
        for i, text in enumerate(controls_text):
            self.draw_text(screen, text, SCREEN_WIDTH // 2, 600 + i * 30, 
                          self.font_small, COLORS['light_gray'])
        
        return {
            'start': start_hovered,
            'quit': quit_hovered
        }
    
    def draw_game_hud(self, screen, player_car, game_manager, all_cars):
        """
        Draw the in-game HUD
        
        Args:
            screen (pygame.Surface): The screen to draw on
            player_car (PlayerCar): The player's car
            game_manager (GameManager): The game manager
            all_cars (list): List of all cars
        """
        # Draw semi-transparent background for HUD
        hud_surface = pygame.Surface((250, 200), pygame.SRCALPHA)
        pygame.draw.rect(hud_surface, (0, 0, 0, 180), (0, 0, 250, 200), border_radius=10)
        screen.blit(hud_surface, (10, 10))
        
        # Race info
        y_offset = 20
        
        # Lap info
        lap_text = f"Lap: {player_car.lap + 1} / {game_manager.laps_to_win}"
        self.draw_text(screen, lap_text, 135, y_offset, 
                      self.font_medium, COLORS['yellow'], center=True)
        y_offset += 40
        
        # Current lap time
        lap_time_text = f"Lap Time: {game_manager.format_time(player_car.lap_time)}"
        self.draw_text(screen, lap_time_text, 135, y_offset, 
                      self.font_small, COLORS['white'], center=True)
        y_offset += 30
        
        # Best lap time
        best_lap_text = f"Best Lap: {game_manager.format_time(player_car.best_lap_time)}"
        self.draw_text(screen, best_lap_text, 135, y_offset, 
                      self.font_small, COLORS['green'], center=True)
        y_offset += 30
        
        # Total time
        total_text = f"Total: {game_manager.format_time(game_manager.total_time)}"
        self.draw_text(screen, total_text, 135, y_offset, 
                      self.font_small, COLORS['light_gray'], center=True)
        y_offset += 30
        
        # Position
        position_text = f"Position: {player_car.position} / {len(all_cars)}"
        self.draw_text(screen, position_text, 135, y_offset, 
                      self.font_medium, COLORS['yellow'], center=True)
        
        # Draw mini leaderboard on right side
        leaderboard_width = 200
        leaderboard_height = 30 + len(all_cars) * 35
        leaderboard_surface = pygame.Surface((leaderboard_width, leaderboard_height), pygame.SRCALPHA)
        pygame.draw.rect(leaderboard_surface, (0, 0, 0, 180), 
                        (0, 0, leaderboard_width, leaderboard_height), border_radius=10)
        screen.blit(leaderboard_surface, (SCREEN_WIDTH - leaderboard_width - 10, 10))
        
        # Leaderboard title
        self.draw_text(screen, "LEADERBOARD", 
                      SCREEN_WIDTH - leaderboard_width // 2 - 10, 30,
                      self.font_medium, COLORS['yellow'], center=True)
        
        # Sort cars by position
        sorted_cars = sorted(all_cars, key=lambda c: c.position)
        
        # Draw each car's info
        for i, car in enumerate(sorted_cars):
            y_pos = 70 + i * 35
            
            # Position number
            pos_color = COLORS['yellow'] if car.position == 1 else COLORS['white']
            pos_text = f"{car.position}."
            self.draw_text(screen, pos_text,
                          SCREEN_WIDTH - leaderboard_width + 25, y_pos,
                          self.font_small, pos_color, center=False)
            
            # Car name and laps
            car_name = "PLAYER" if not car.is_ai else f"AI {car.car_id}"
            name_color = COLORS['green'] if not car.is_ai else COLORS['white']
            
            self.draw_text(screen, car_name,
                          SCREEN_WIDTH - leaderboard_width + 55, y_pos,
                          self.font_small, name_color, center=False)
    
    def draw_finish_screen(self, screen, game_manager, mouse_pos):
        """
        Draw the race finish screen
        
        Args:
            screen (pygame.Surface): The screen to draw on
            game_manager (GameManager): The game manager
            mouse_pos (tuple): Current mouse position
            
        Returns:
            dict: Dictionary with button hover states
        """
        # Dark overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 200), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        screen.blit(overlay, (0, 0))
        
        # Title
        self.draw_text(screen, "RACE FINISHED!", SCREEN_WIDTH // 2, 100, 
                      self.font_large, COLORS['yellow'])
        
        # Get results
        results = game_manager.get_race_results()
        
        # Draw results table
        table_width = 500
        row_height = 50
        header_y = 180
        
        # Table background
        table_surface = pygame.Surface((table_width, 100 + len(results) * row_height), pygame.SRCALPHA)
        pygame.draw.rect(table_surface, (50, 50, 50, 230), 
                        (0, 0, table_width, 100 + len(results) * row_height), border_radius=15)
        screen.blit(table_surface, (SCREEN_WIDTH // 2 - table_width // 2, header_y - 20))
        
        # Headers
        header_y_pos = header_y + 25
        self.draw_text(screen, "POS", SCREEN_WIDTH // 2 - 180, header_y_pos,
                      self.font_medium, COLORS['light_gray'], center=False)
        self.draw_text(screen, "DRIVER", SCREEN_WIDTH // 2 - 80, header_y_pos,
                      self.font_medium, COLORS['light_gray'], center=False)
        self.draw_text(screen, "TIME", SCREEN_WIDTH // 2 + 120, header_y_pos,
                      self.font_medium, COLORS['light_gray'], center=False)
        
        # Draw separator
        pygame.draw.line(screen, COLORS['light_gray'], 
                        (SCREEN_WIDTH // 2 - table_width // 2 + 20, header_y_pos + 30),
                        (SCREEN_WIDTH // 2 + table_width // 2 - 20, header_y_pos + 30), 2)
        
        # Draw each result
        for i, result in enumerate(results):
            car = result['car']
            y_pos = header_y + 75 + i * row_height
            
            # Position
            pos_color = COLORS['yellow'] if result['position'] == 1 else COLORS['white']
            self.draw_text(screen, str(result['position']), 
                          SCREEN_WIDTH // 2 - 170, y_pos,
                          self.font_medium, pos_color, center=False)
            
            # Driver name
            driver_name = "PLAYER" if result['is_player'] else f"AI {car.car_id}"
            name_color = COLORS['green'] if result['is_player'] else COLORS['white']
            self.draw_text(screen, driver_name,
                          SCREEN_WIDTH // 2 - 70, y_pos,
                          self.font_medium, name_color, center=False)
            
            # Time
            time_str = game_manager.format_time(result['total_time'])
            self.draw_text(screen, time_str,
                          SCREEN_WIDTH // 2 + 100, y_pos,
                          self.font_medium, COLORS['white'], center=False)
        
        # Draw buttons
        restart_hovered = self.draw_button(screen, "RACE AGAIN", 
                                           SCREEN_WIDTH // 2 - 120, 
                                           header_y + 120 + len(results) * row_height,
                                           mouse_pos)
        
        menu_hovered = self.draw_button(screen, "MAIN MENU", 
                                        SCREEN_WIDTH // 2 + 120, 
                                        header_y + 120 + len(results) * row_height,
                                        mouse_pos)
        
        return {
            'restart': restart_hovered,
            'menu': menu_hovered
        }
    
    def draw_pause_screen(self, screen, mouse_pos):
        """
        Draw the pause screen
        
        Args:
            screen (pygame.Surface): The screen to draw on
            mouse_pos (tuple): Current mouse position
            
        Returns:
            dict: Dictionary with button hover states
        """
        # Dark overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 180), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        screen.blit(overlay, (0, 0))
        
        # Title
        self.draw_text(screen, "PAUSED", SCREEN_WIDTH // 2, 200, 
                      self.font_large, COLORS['yellow'])
        
        # Draw buttons
        resume_hovered = self.draw_button(screen, "RESUME", 
                                          SCREEN_WIDTH // 2, 350, mouse_pos)
        
        menu_hovered = self.draw_button(screen, "MAIN MENU", 
                                        SCREEN_WIDTH // 2, 450, mouse_pos)
        
        return {
            'resume': resume_hovered,
            'menu': menu_hovered
        }
