"""Smart trashcan for Raspberry Pi Pico (MicroPython)."""
from machine import Pin, PWM, time_pulse_us
from time import sleep, sleep_us, ticks_ms, ticks_diff

# Settings you can change
OPEN_DISTANCE_CM = 20
HOLD_OPEN_MS = 3000
CLOSED_ANGLE = 0
OPEN_ANGLE = 90

# Hardware
trig = Pin(14, Pin.OUT, value=0)
echo = Pin(15, Pin.IN)
servo = PWM(Pin(16))
servo.freq(50)


def set_angle(angle):
    # 0 degrees = 0.5 ms pulse, 180 degrees = 2.5 ms pulse
    pulse_ns = 500_000 + angle * 2_000_000 // 180
    servo.duty_ns(pulse_ns)


def read_distance_cm():
    trig.low()
    sleep_us(2)
    trig.high()
    sleep_us(10)
    trig.low()

    duration = time_pulse_us(echo, 1, 30000)
    if duration < 0:        # no echo received
        return None
    return duration * 0.0343 / 2


set_angle(CLOSED_ANGLE)
is_open = False
last_seen = ticks_ms()

while True:
    distance = read_distance_cm()

    if distance is not None and distance < OPEN_DISTANCE_CM:
        last_seen = ticks_ms()
        if not is_open:
            print("Opening")
            set_angle(OPEN_ANGLE)
            is_open = True
    elif is_open and ticks_diff(ticks_ms(), last_seen) > HOLD_OPEN_MS:
        print("Closing")
        set_angle(CLOSED_ANGLE)
        is_open = False

    sleep(0.1)