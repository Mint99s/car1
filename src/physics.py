import math

class Physics:
    """Physics engine for handling car movement and collisions"""
    
    @staticmethod
    def calculate_new_position(x, y, speed, angle):
        """
        Calculate new position based on speed and angle
        
        Args:
            x (float): Current x position
            y (float): Current y position
            speed (float): Current speed
            angle (float): Current angle in degrees (0 = right, 90 = up)
            
        Returns:
            tuple: New (x, y) position
        """
        # Convert angle to radians
        rad_angle = math.radians(angle)
        
        # Calculate new position
        new_x = x + speed * math.cos(rad_angle)
        new_y = y - speed * math.sin(rad_angle)  # Pygame y-axis is inverted
        
        return new_x, new_y
    
    @staticmethod
    def calculate_new_angle(current_angle, turn_speed, turning_direction):
        """
        Calculate new angle based on turn speed and direction
        
        Args:
            current_angle (float): Current angle in degrees
            turn_speed (float): How much the car can turn per frame
            turning_direction (int): -1 for left, 1 for right, 0 for no turn
            
        Returns:
            float: New angle in degrees
        """
        new_angle = current_angle + turning_direction * turn_speed
        
        # Keep angle between 0 and 360
        new_angle = new_angle % 360
        if new_angle < 0:
            new_angle += 360
            
        return new_angle
    
    @staticmethod
    def accelerate(current_speed, acceleration, max_speed, is_accelerating):
        """
        Calculate new speed when accelerating
        
        Args:
            current_speed (float): Current speed
            acceleration (float): Acceleration per frame
            max_speed (float): Maximum speed
            is_accelerating (bool): Whether the car is accelerating
            
        Returns:
            float: New speed
        """
        if is_accelerating:
            new_speed = min(current_speed + acceleration, max_speed)
        else:
            new_speed = current_speed
            
        return new_speed
    
    @staticmethod
    def decelerate(current_speed, deceleration, min_speed):
        """
        Calculate new speed when decelerating (braking)
        
        Args:
            current_speed (float): Current speed
            deceleration (float): Deceleration per frame
            min_speed (float): Minimum speed (usually negative for reverse)
            
        Returns:
            float: New speed
        """
        new_speed = max(current_speed - deceleration, min_speed)
        return new_speed
    
    @staticmethod
    def apply_friction(current_speed, friction):
        """
        Apply friction to slow down the car when not accelerating
        
        Args:
            current_speed (float): Current speed
            friction (float): Friction coefficient per frame
            
        Returns:
            float: New speed with friction applied
        """
        if current_speed > 0:
            new_speed = max(current_speed - friction, 0)
        elif current_speed < 0:
            new_speed = min(current_speed + friction, 0)
        else:
            new_speed = 0
            
        return new_speed
    
    @staticmethod
    def check_ellipse_collision(x, y, center_x, center_y, radius_x, radius_y, margin=0):
        """
        Check if a point is inside or outside an ellipse
        
        Args:
            x (float): Point x coordinate
            y (float): Point y coordinate
            center_x (float): Ellipse center x
            center_y (float): Ellipse center y
            radius_x (float): Ellipse radius on x-axis
            radius_y (float): Ellipse radius on y-axis
            margin (float): Margin for collision detection
            
        Returns:
            bool: True if inside, False if outside
        """
        # Calculate normalized distance from center
        dx = (x - center_x) / (radius_x - margin)
        dy = (y - center_y) / (radius_y - margin)
        
        # Check if point is inside ellipse
        distance_squared = dx * dx + dy * dy
        return distance_squared <= 1.0
    
    @staticmethod
    def get_distance_from_track_center(x, y, center_x, center_y, radius_x, radius_y):
        """
        Calculate normalized distance from track center
        
        Args:
            x (float): Point x coordinate
            y (float): Point y coordinate
            center_x (float): Track center x
            center_y (float): Track center y
            radius_x (float): Track outer radius x
            radius_y (float): Track outer radius y
            
        Returns:
            float: Normalized distance (0 = center, 1 = outer edge)
        """
        dx = (x - center_x) / radius_x
        dy = (y - center_y) / radius_y
        return math.sqrt(dx * dx + dy * dy)
    
    @staticmethod
    def get_angle_on_track(x, y, center_x, center_y):
        """
        Calculate the angle of a point relative to the track center
        
        Args:
            x (float): Point x coordinate
            y (float): Point y coordinate
            center_x (float): Track center x
            center_y (float): Track center y
            
        Returns:
            float: Angle in degrees (0 = right, 90 = up)
        """
        dx = x - center_x
        dy = center_y - y  # Invert y for standard coordinate system
        
        angle_rad = math.atan2(dy, dx)
        angle_deg = math.degrees(angle_rad)
        
        # Keep angle between 0 and 360
        if angle_deg < 0:
            angle_deg += 360
            
        return angle_deg
