import pytest
from main.artificial_pancreas import ArtificialPancreasSystem

@pytest.fixture
def system():
    """Provides a fresh ArtificialPancreasSystem instance for each test."""
    # Start at a neutral level (100) with default settings
    return ArtificialPancreasSystem(glucose_level=100.0, insulin_sensitivity=1.0, target_glucose=100.0, tolerance=10.0)


def test_glucose_increases_after_meal(system):
    """Verifies that meal() correctly increases glucose level."""
    initial_glucose = system.glucose_level
    carbs = 40.0
    
    # Action
    system.meal(carbs)
    
    # Expected result
    expected_increase = carbs * ArtificialPancreasSystem.GLUCOSE_PER_CARB
    
    # Assert
    assert system.glucose_level == initial_glucose + expected_increase
    assert system.glucose_level > initial_glucose

def test_glucose_decreases_after_excercise(system):
    """Verifies that exercise() correctly decreases glucose level."""
    initial_glucose = system.glucose_level
    duration = 30.0 # 30 minutes of exercise
    
    # Action
    system.exercise(duration)
    
    # Expected result
    expected_decrease = duration * ArtificialPancreasSystem.GLUCOSE_BURN_PER_MIN
    
    # Assert
    assert system.glucose_level == initial_glucose - expected_decrease
    assert system.glucose_level < initial_glucose

def test_correct_action_deliver_insulin(system):
    """Test action when glucose is too high."""
    # Set glucose significantly high 
    system.glucose_level = 125.0 
    
    # Action and state check
    action, new_level = system.predict_action()
    
    # Assert
    assert action == "deliver_insulin"
    # After insulin, the level should return to the target 
    assert new_level == system.target_glucose

def test_correct_action_warn_low_glucose(system):
    """Test action when glucose is too low."""
    # Set glucose significantly low 
    system.glucose_level = 85.0
    
    # Action and state check
    action, new_level = system.predict_action()
    
    # Assert
    assert action == "warn_low_glucose"
    # No action is taken by the system, so level should remain the same
    assert new_level == 85.0 

def test_correct_action_maintain(system):
    """Test action when glucose is within the target range."""
    # Set glucose in the stable range 
    system.glucose_level = 105.0
    
    # Action and state check
    action, new_level = system.predict_action()
    
    # Assert
    assert action == "maintain"
    # No action is taken, so level should remain the same
    assert new_level == 105.0

def test_glucose_never_below_min(system):
    """Verifies that exercise cannot push glucose below the safety floor (50)."""
    initial_glucose = system.glucose_level # 100.0
    
    long_duration = 500.0 
    
    # Action
    system.exercise(long_duration)
    
    # Assert
    assert system.glucose_level == ArtificialPancreasSystem.MIN_GLUCOSE_LEVEL # Should be 50.0

def test_total_insulin_tracking(system):
    """Verifies that total_insulin_delivered is tracked correctly."""
    system.glucose_level = 130.0 # High glucose
    initial_insulin = system.total_insulin_delivered # 0.0
    
    # Action
    system.predict_action()
    
    expected_dose = 30.0 
    
    # Assert
    assert system.total_insulin_delivered == initial_insulin + expected_dose

# --- Sequential and Invalid Input Tests ---

def test_multiple_sequential_events(system):
    """Test a sequence of events to ensure state updates correctly."""
    
    # 1. Meal: 40g carbs 
    system.meal(40.0)
    assert system.glucose_level == 120.0
    
    # 2. Exercise: 40 mins 
    system.exercise(40.0)
    assert system.glucose_level == 108.0
    
    # 3. Predict Action: 108.0 is in the 'maintain' range (90-110).
    action, new_level = system.predict_action()
    
    # Assert final state
    assert action == "maintain"
    assert new_level == 108.0
    assert system.total_insulin_delivered == 0.0

def test_invalid_negative_carbs(system):
    """Test that meal() raises a ValueError for negative input."""
    with pytest.raises(ValueError):
        system.meal(-10.0)

def test_invalid_negative_duration(system):
    """Test that exercise() raises a ValueError for negative input."""
    with pytest.raises(ValueError):
        system.exercise(-5.0)

def test_invalid_non_numeric_input_meal(system):
    """Test that meal() raises a TypeError for non-numeric input."""
    with pytest.raises(TypeError):
        system.meal("twenty")