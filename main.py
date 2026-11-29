from machine import I2C, Pin
import time

ADDR = 0x68

# I2C bus
i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=400000)

if ADDR not in i2c.scan():
    print("MPU6050 not found")
    raise SystemExit

# wake sensor
i2c.writeto_mem(ADDR, 0x6B, b"\x00")

# placeholder mapping
FACES = {
    "+z": "Study",
    "-z": "Idle",
    "+x": "Homework",
    "-x": "Break",
    "+y": "Sleep",
    "-y": "Social",
}


def to_signed(high, low):
    value = (high << 8) | low
    if value >= 32768:
        value -= 65536
    return value


def read_accel():
    data = i2c.readfrom_mem(ADDR, 0x3B, 6)
    x = to_signed(data[0], data[1]) / 16384
    y = to_signed(data[2], data[3]) / 16384
    z = to_signed(data[4], data[5]) / 16384
    return x, y, z


def face_up(x, y, z):
    axes = {"x": x, "y": y, "z": z}
    axis = max(axes, key=lambda a: abs(axes[a]))
    sign = "+" if axes[axis] > 0 else "-"
    return FACES[sign + axis]


while True:
    x, y, z = read_accel()
    print("x={:.2f} y={:.2f} z={:.2f} {}".format(x, y, z, face_up(x, y, z)))
    time.sleep(0.5)
