# Import time library for controlling duration of each note
import time

# Import RPi.GPIO library for controlling the GPIO pins and PWM on the buzzer
import RPi.GPIO as GPIO

# --- Setup GPIO and PWM for Piezo Buzzer ---
# Set GPIO numbering mode to BCM (Broadcom chip numbering)
GPIO.setmode(GPIO.BCM)
# Configure GPIO pin 18 as output to control the piezo buzzer
GPIO.setup(18, GPIO.OUT)
# Create PWM (Pulse Width Modulation) object on pin 18 with 1000 Hz initial frequency
# Higher frequency means higher pitch sound from the buzzer
pwm = GPIO.PWM(18, 1000)  # 1000 Hz initial frequency
# Start PWM with 50% duty cycle (controls volume/loudness)
pwm.start(50)  # 50% duty cycle

# Start try block to handle keyboard interrupt gracefully
try:
    # Test sequence with different pitches - plays musical scale
    # Each tuple contains (frequency in Hz, duration in seconds)
    pitches = [
        (262, 0.5),   # C4 - middle C note
        (294, 0.5),   # D4 - D note
        (330, 0.5),   # E4 - E note
        (349, 0.5),   # F4 - F note
        (392, 0.5),   # G4 - G note
        (440, 0.5),   # A4 - A note (concert pitch standard)
        (494, 0.5),   # B4 - B note
        (523, 0.5),   # C5 - one octave above middle C
    ]
    
    # Loop through each note in the scale
    for frequency, duration in pitches:
        # Change PWM frequency to play the specified note pitch
        pwm.ChangeFrequency(frequency)
        # Keep the buzzer at this frequency for the specified duration
        time.sleep(duration)
    
    # Create silent pause after scale
    # Stop PWM signal to turn off the buzzer
    pwm.stop()
    # Wait 0.5 seconds for the pause
    time.sleep(0.5)
    
    # Print completion message
    print("Piezo test complete!")
    
# Catch Ctrl+C keyboard interrupt to exit the test gracefully
except KeyboardInterrupt:
    print("Test interrupted")
# Finally block always executes to ensure proper cleanup
finally:
    # Stop PWM to turn off the buzzer
    pwm.stop()
    # Reset all GPIO pins to default state to prevent issues
    GPIO.cleanup()