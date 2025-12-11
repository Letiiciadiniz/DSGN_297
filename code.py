import board
import pwmio
import time
import adafruit_hcsr04
import digitalio
import busio
import adafruit_mpr121

# --- Setup ---
# I2C for MPR121
i2c = busio.I2C(board.GP5, board.GP4)
mpr121 = adafruit_mpr121.MPR121(i2c)

# --- Servos setup ---
servo1 = pwmio.PWMOut(board.GP16, variable_frequency=True)
servo1.frequency = 50

servo2 = pwmio.PWMOut(board.GP21, variable_frequency=True)   # 👈 Second servo added
servo2.frequency = 50

# Ultrasonic setup
sonar = adafruit_hcsr04.HCSR04(trigger_pin=board.GP14, echo_pin=board.GP15)

# LEDs setup
led1 = digitalio.DigitalInOut(board.GP13)
led1.direction = digitalio.Direction.OUTPUT
led2 = digitalio.DigitalInOut(board.GP10)
led2.direction = digitalio.Direction.OUTPUT

# --- Helper Functions ---
def angle_to_duty_cycle(angle):
    """Convert an angle (0–180) to servo duty cycle."""
    min_pulse = 0.5
    max_pulse = 2.5
    pulse = min_pulse + (angle / 180) * (max_pulse - min_pulse)
    return int((pulse / 20) * 65535)

def move_servos(angle):
    """Move both servos smoothly to their respective angles."""
    servo1_angle = angle
    servo2_angle = angle  # 👈 Opposite direction
    
    servo1.duty_cycle = angle_to_duty_cycle(servo1_angle)
    servo2.duty_cycle = angle_to_duty_cycle(servo2_angle)
    time.sleep(0.5)

# --- Initial position ---
REST_ANGLE = 80
ACTIVE_ANGLE = 90

move_servos(REST_ANGLE)

# --- Main Loop ---
while True:
    try:
        distance = sonar.distance
        print(f"Distance: {distance:.2f} cm")
        led1.value = led2.value = (distance < 25)
    except RuntimeError:
        print("Sensor error. Retrying...")

    time.sleep(0.2)

    pin0 = mpr121.filtered_data(0)
    print(f"Filtered data from pin 0: {pin0}")

    # --- Detect Petting ---
    if pin0 < 200:
        time.sleep(1)
        if mpr121.filtered_data(0) < 125:
            print("Petting detected!")
            led1.value = led2.value = True

            # Move forward (opposite directions)
            move_servos(ACTIVE_ANGLE)
            print("PLAY_SOUND")  # <-- PC should play sound when this prints

            # Wait while sound plays
            time.sleep(2)

            # Return back
            move_servos(REST_ANGLE)
            print("Back to rest.")

            led1.value = led2.value = False
            time.sleep(1)
