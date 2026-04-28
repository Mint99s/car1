import pygame
import math
import os

# Initialize pygame
pygame.init()

# Create assets directories if they don't exist
os.makedirs('assets/cars', exist_ok=True)
os.makedirs('assets/track', exist_ok=True)
os.makedirs('assets/obstacles', exist_ok=True)

def draw_car(surface, color, width=50, height=30):
    """Draw a top-down view car"""
    # Car body
    pygame.draw.rect(surface, color, (5, 5, width-10, height-10), border_radius=5)
    
    # Windows
    window_color = (173, 216, 230)  # Light blue
    pygame.draw.rect(surface, window_color, (15, 8, 10, 14))
    pygame.draw.rect(surface, window_color, (25, 8, 10, 14))
    
    # Headlights (front)
    pygame.draw.rect(surface, (255, 255, 200), (width-8, 10, 5, 4))
    pygame.draw.rect(surface, (255, 255, 200), (width-8, height-14, 5, 4))
    
    # Taillights (back)
    pygame.draw.rect(surface, (255, 0, 0), (3, 10, 5, 4))
    pygame.draw.rect(surface, (255, 0, 0), (3, height-14, 5, 4))
    
    return surface

def generate_car_images():
    """Generate car images for player and AI"""
    car_colors = [
        ('player', (255, 0, 0)),       # Red for player
        ('ai1', (0, 100, 255)),         # Blue for AI 1
        ('ai2', (0, 200, 0)),           # Green for AI 2
        ('ai3', (255, 200, 0)),         # Yellow for AI 3
    ]
    
    for name, color in car_colors:
        # Create surface with transparent background
        car_surface = pygame.Surface((50, 30), pygame.SRCALPHA)
        car_surface = draw_car(car_surface, color)
        
        # Save the image
        pygame.image.save(car_surface, f'assets/cars/{name}_car.png')
        print(f"Generated: assets/cars/{name}_car.png")

def generate_track():
    """Generate a circular race track"""
    track_width = 160
    screen_width = 1200
    screen_height = 800
    
    # Create track surface
    track_surface = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
    
    # Fill with grass color
    track_surface.fill((34, 139, 34))  # Green grass
    
    # Draw track (dark gray)
    pygame.draw.ellipse(track_surface, (105, 105, 105), 
                        (100, 100, screen_width-200, screen_height-200), width=track_width)
    
    # Draw track borders
    pygame.draw.ellipse(track_surface, (255, 255, 255), 
                        (100, 100, screen_width-200, screen_height-200), width=3)
    pygame.draw.ellipse(track_surface, (255, 255, 255), 
                        (100+track_width-3, 100+track_width-3, 
                         screen_width-200-2*track_width+6, 
                         screen_height-200-2*track_width+6), width=3)
    
    # Draw start/finish line
    pygame.draw.rect(track_surface, (0, 0, 0), (580, 100, 40, track_width))
    # Checkered pattern
    for i in range(10):
        for j in range(5):
            if (i + j) % 2 == 0:
                pygame.draw.rect(track_surface, (255, 255, 255), 
                               (580 + i*4, 100 + j*32, 4, 32))
    
    # Save track image
    pygame.image.save(track_surface, 'assets/track/track.png')
    print("Generated: assets/track/track.png")
    
    # Generate track boundaries for collision detection
    # We'll create a separate file with boundary information
    with open('assets/track/boundaries.txt', 'w') as f:
        # Outer boundary (ellipse)
        outer_center_x = screen_width / 2
        outer_center_y = screen_height / 2
        outer_radius_x = (screen_width - 200) / 2
        outer_radius_y = (screen_height - 200) / 2
        
        # Inner boundary
        inner_radius_x = outer_radius_x - track_width
        inner_radius_y = outer_radius_y - track_width
        
        f.write(f"outer_center:{outer_center_x},{outer_center_y}\n")
        f.write(f"outer_radius:{outer_radius_x},{outer_radius_y}\n")
        f.write(f"inner_center:{outer_center_x},{outer_center_y}\n")
        f.write(f"inner_radius:{inner_radius_x},{inner_radius_y}\n")
        f.write(f"track_width:{track_width}\n")
    print("Generated: assets/track/boundaries.txt")

def generate_obstacles():
    """Generate obstacle images"""
    # Generate a simple rock obstacle
    rock_surface = pygame.Surface((40, 40), pygame.SRCALPHA)
    
    # Draw an irregular rock shape
    pygame.draw.polygon(rock_surface, (139, 137, 137), [
        (10, 30), (5, 20), (10, 10), (20, 5), 
        (30, 10), (35, 20), (30, 30), (20, 35)
    ])
    
    # Add some shading
    pygame.draw.polygon(rock_surface, (100, 100, 100), [
        (10, 30), (20, 25), (30, 30), (20, 35)
    ])
    
    pygame.image.save(rock_surface, 'assets/obstacles/rock.png')
    print("Generated: assets/obstacles/rock.png")
    
    # Generate a cone obstacle
    cone_surface = pygame.Surface((30, 40), pygame.SRCALPHA)
    
    # Cone body (orange)
    pygame.draw.polygon(cone_surface, (255, 140, 0), [
        (15, 5), (5, 35), (25, 35)
    ])
    
    # White stripes
    pygame.draw.rect(cone_surface, (255, 255, 255), (8, 20, 14, 4))
    pygame.draw.rect(cone_surface, (255, 255, 255), (10, 28, 10, 3))
    
    pygame.image.save(cone_surface, 'assets/obstacles/cone.png')
    print("Generated: assets/obstacles/cone.png")

def generate_checkpoint():
    """Generate checkpoint image"""
    checkpoint_surface = pygame.Surface((160, 10), pygame.SRCALPHA)
    pygame.draw.rect(checkpoint_surface, (0, 255, 0, 128), (0, 0, 160, 10))
    pygame.image.save(checkpoint_surface, 'assets/track/checkpoint.png')
    print("Generated: assets/track/checkpoint.png")

def main():
    print("Generating game assets...")
    generate_car_images()
    generate_track()
    generate_obstacles()
    generate_checkpoint()
    print("\nAll assets generated successfully!")

if __name__ == "__main__":
    main()
