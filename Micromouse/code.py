import board
import time

import digitalio
import neopixel
import rotaryio
import pwmio

from irsensor import IRSensors
import adafruit_motor.motor as motor

print("starting micromouse code")

""" Peripherals """

# debug LED
led = digitalio.DigitalInOut(board.LED)
led.direction = digitalio.Direction.OUTPUT

# button
but = digitalio.DigitalInOut(board.GP3)
but.pull = digitalio.Pull.UP

# neopixel
rgb = neopixel.NeoPixel(board.GP4, 1)

# IR sensors
ir = IRSensors(
    board.GP7,  board.GP5,  board.GP6,  board.GP28,  # left
    board.GP9,  board.GP10, board.GP11, board.GP26,  # center
    board.GP21, board.GP20, board.GP22, board.GP27   # right
)

# encoders
lenc = rotaryio.IncrementalEncoder(board.GP12, board.GP13)
renc = rotaryio.IncrementalEncoder(board.GP19, board.GP18)

# motors
lmot = motor.DCMotor(
    pwmio.PWMOut(board.GP16, frequency=20000),
    pwmio.PWMOut(board.GP17, frequency=20000)
)
rmot = motor.DCMotor(
    pwmio.PWMOut(board.GP15, frequency=20000),
    pwmio.PWMOut(board.GP14, frequency=20000)
)

lmot.decay_mode = motor.SLOW_DECAY
rmot.decay_mode = motor.SLOW_DECAY


""" Main """

if __name__ == "__main__":
    print("Hello World! Running automatically...")

    # startup blink
    print("Blinking the LED underneath your micromouse...")
    for _ in range(6):
        led.value = not led.value
        time.sleep(0.25)

    # startup neopixel
    print("Turning on Neopixel on top of your micromouse...")
    rgb[0] = (255, 0, 0)
    time.sleep(0.5)
    rgb[0] = (0, 255, 0)
    time.sleep(0.5)
    rgb[0] = (0, 0, 255)
    time.sleep(0.5)
    rgb[0] = (1, 1, 1)

    # quick IR scan
    print("Scanning IR sensors for 3 seconds...")
    start_time = time.monotonic()
    while time.monotonic() - start_time < 3:
        ir.scan()
        print(
            "LEFT:", int(ir.lir_a), int(ir.lir_b),
            "| CENTER:", int(ir.cir_a), int(ir.cir_b),
            "| RIGHT:", int(ir.rir_a), int(ir.rir_b),
            "| ENC:", lenc.position, renc.position
        )
        time.sleep(0.1)

    print("Starting forward drive now...")
    print("If it still goes backward, flip the motor signs below.\n")

    # reset encoders just for logging
    lenc.position = 0
    renc.position = 0

    # IMPORTANT:
    # These are set negative because your mouse was previously moving backward
    # when given positive throttle.
    forward_left = -0.25
    forward_right = -0.25

    lmot.throttle = forward_left
    rmot.throttle = forward_right

    while True:
        print("lenc:", lenc.position, "renc:", renc.position)
        time.sleep(0.1)

#Distance bullshit 
class Distance():
    def __init__(self,
        ir,
        la_a, la_b, lb_a, lb_b,
        ca_a, ca_b, cb_a, cb_b,
        ra_a, ra_b, rb_a, rb_b,
    ):
        # store constants
        self.ir = ir
        self.la_a, self.la_b, self.lb_a, self.lb_b = la_a, la_b, lb_a, lb_b
        self.ca_a, self.ca_b, self.cb_a, self.cb_b = ca_a, ca_b, cb_a, cb_b
        self.ra_a, self.ra_b, self.rb_a, self.rb_b = ra_a, ra_b, rb_a, rb_b

        # allocate memory for distances
        self.la, self.lb = 0, 0
        self.ca, self.cb = 0, 0
        self.ra, self.rb = 0, 0

    def scan(self):
        self.ir.scan()
        self.la = self.la_a * self.ir.lir_a + self.la_b
        self.lb = self.lb_a * self.ir.lir_b + self.lb_b
        self.ca = self.ca_a * self.ir.cir_a + self.ca_b
        self.cb = self.cb_a * self.ir.cir_b + self.cb_b
        self.ra = self.ra_a * self.ir.rir_a + self.ra_b
        self.rb = self.rb_a * self.ir.rir_b + self.rb_b

""" Peripherals """

# IR sensors
ir = IRSensors(
    board.GP7,  board.GP5,  board.GP6,  board.GP28, # left
    board.GP9,  board.GP10, board.GP11, board.GP26, # center
    board.GP21, board.GP20, board.GP22, board.GP27, # right
    avg=10
)

""" Main """

dist = Distance(
    ir,
    0.0299, -63.6, 0.0195, -39.1,
    0.0300, -60.4, 0.0251, -47.9,
    0.0258, -50.5, 0.0292, -54.0,
)

"""Make Sure to align the constants in the right place:
        la_a, la_b, lb_a, lb_b,
        ca_a, ca_b, cb_a, cb_b,
        ra_a, ra_b, rb_a, rb_b,
"""

if __name__ == "__main__":
    while True:
        dist.scan()
        print(
            "lir_a:", dist.la, "\t", "lir_b:", dist.lb, "\t",
            "cir_a:", dist.ca, "\t", "cir_b:", dist.cb, "\t",
            "rir_a:", dist.ra, "\t", "rir_b:", dist.rb
        )
        time.sleep(0.05)