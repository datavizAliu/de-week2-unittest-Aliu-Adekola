import math # Import math 

class ArtificialPancreasSystem:
    """A simplified model for data-driven glucose regulation."""
        
    # Class-level constants for the simulation logic
    GLUCOSE_PER_CARB = 0.5      # fixed increase per carb unit (mg/dL per gram)
    GLUCOSE_BURN_PER_MIN = 0.3  # fixed decrease per minute of exercise (mg/dL per min)
    MIN_GLUCOSE_LEVEL = 50      # The safety floor for glucose (mg/dL)

    def __init__(self, glucose_level: float, insulin_sensitivity: float = 1.0, target_glucose: float = 100.0, tolerance: float = 10.0):
        """Initializes the system's state variables."""
        # Initialize attributes
        self.glucose_level = glucose_level
        self.insulin_sensitivity = insulin_sensitivity
        self.target_glucose = target_glucose
        self.tolerance = tolerance
        self.total_insulin_delivered = 0.0 # New attribute to track total insulin

    def meal(self, carbs: float):
        """
        Simulate a meal event (input feature: carbs).
        Increases glucose level.
        """
        # Input validation for carbs
        if carbs < 0:
            raise ValueError("Carbohydrate intake cannot be negative.")
        if not isinstance(carbs, (int, float)):
             raise TypeError("Carbs must be a number.")

        # Apply the logic: glucose goes up
        self.glucose_level += carbs * self.GLUCOSE_PER_CARB
        return self.glucose_level

    def exercise(self, duration: float):
        """
        Simulate physical activity (input feature: duration).
        Decreases glucose level, capped at MIN_GLUCOSE_LEVEL.
        """
        # Input validation for duration
        if duration < 0:
            raise ValueError("Exercise duration cannot be negative.")
        if not isinstance(duration, (int, float)):
             raise TypeError("Duration must be a number.")
        
        # Apply the logic: glucose goes down
        glucose_drop = duration * self.GLUCOSE_BURN_PER_MIN
        self.glucose_level -= glucose_drop
        
        if self.glucose_level < self.MIN_GLUCOSE_LEVEL:
            self.glucose_level = self.MIN_GLUCOSE_LEVEL
            
        return self.glucose_level

    def predict_action(self):
        """
        Predict and apply an appropriate system action based on the current state.
        Returns the action name and the new glucose level.
        """
        
        # 1. Define the safe boundaries
        upper_bound = self.target_glucose + self.tolerance
        lower_bound = self.target_glucose - self.tolerance

        current_level = self.glucose_level
        action = "maintain"
        
        if current_level > upper_bound:
            
            excess_glucose = current_level - self.target_glucose
            
            
            insulin_dose = excess_glucose / self.insulin_sensitivity 
            
            # Apply the insulin effect: glucose drops by the dose * sensitivity
            glucose_drop = insulin_dose * self.insulin_sensitivity 
            self.glucose_level -= glucose_drop
            
            # Update the total insulin tracking
            self.total_insulin_delivered += insulin_dose
            
            action = "deliver_insulin"
            
        elif current_level < lower_bound:
            # Glucose is too low -> Warn
            action = "warn_low_glucose"
            
        else:
            action = "maintain"

        # Ensure the level doesn't drop below the minimum, even after insulin
        if self.glucose_level < self.MIN_GLUCOSE_LEVEL:
            self.glucose_level = self.MIN_GLUCOSE_LEVEL

        # Return the resulting action and the final glucose level
        return action, self.glucose_level