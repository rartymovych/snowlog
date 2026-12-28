import time
import os
import sdcard
from machine import Pin, SPI, UART, ADC

spi = SPI(1, baudrate=1_000_000, polarity=0, phase=0,
          sck=Pin(14), mosi=Pin(15), miso=Pin(12))
cs = Pin(13, Pin.OUT, value=1)

def write_reg(reg, value):
    cs.value(0)
    spi.write(bytes([reg, value]))
    cs.value(1)
    
def read_reg(reg):
    cs.value(0)
    spi.write(bytes([reg | 0x80]))
    data = spi.read(1)
    cs.value(1)
    return data[0]

def read_burst(reg, n):
    cs.value(0)
    spi.write(bytes([reg | 0x80]))
    data = spi.read(n)
    cs.value(1)
    return data

write_reg(0x10, 0x4C)
print(hex(read_reg(0x10)))
write_reg(0x11, 0x4C)
print(hex(read_reg(0x11)))
time.sleep(0.1)


def to_signed(lo, hi):
    value = lo + hi * 256
    if value > 32767:
        value = value - 65536
    return value

spi_sd = SPI(0, baudrate=1_000_000, sck=Pin(18), mosi=Pin(19), miso=Pin(16))
sd = sdcard.SDCard(spi_sd, Pin(17))
os.mount(sd, "/sd")

gps = UART(0, baudrate=9600, tx=Pin(0), rx=Pin(1), rxbuf=1024)
buf = b""
utc = ""
lat = ""
lon = ""
fix = ""
sats = ""
hdop = ""
alt = ""
speed = ""
course = ""
date = ""
renamed = False
vsys_adc = ADC(29)
led = Pin(25, Pin.OUT)
vsys = "%.2f" % (vsys_adc.read_u16() / 65535 * 3.3 * 3)

nums = [int(x[4:7]) for x in os.listdir("/sd") if x.startswith("ride")]
n = max(nums) + 1 if nums else 1
name = "/sd/ride%03d.csv" % n

print(name)
f = open(name, "w")
f.write("t_ms,ax,ay,az,gx,gy,gz,utc,lat,lon,speed,alt,sats,fix,course,hdop,vsys\n")

write_reg(0x0A, 0x00)
write_reg(0x09, 0x44)
write_reg(0x0A, 0x06)

gx = 0
gy = 0
gz = 0
ax = 0
ay = 0
az = 0

start = time.ticks_ms()
last_flush = time.ticks_ms()
while True:
    chunk = gps.read()
    if chunk:
        buf = buf + chunk
        while b"\n" in buf:
            line, buf = buf.split(b"\n", 1)
            fields = line.split(b",")
            if fields[0] == b"$GPGGA" and len(fields) > 9:
                utc = fields[1].decode()
                lat = fields[2].decode() + fields[3].decode()
                lon = fields[4].decode() + fields[5].decode()
                fix = fields[6].decode()
                sats = fields[7].decode()
                hdop = fields[8].decode()
                alt = fields[9].decode()
            elif fields[0] == b"$GPRMC" and len(fields) > 9:
                speed = fields[7].decode()
                course = fields[8].decode()
                date = fields[9].decode()
    lo = read_reg(0x3A)
    hi = read_reg(0x3B)
    count = lo + (hi & 3) * 256
    if count >= 2:
        tnow = time.ticks_ms()
        n = count // 2
        k = 0
        for i in range(count):
            w = read_burst(0x78, 7)
            tag = w[0] >> 3
            x = to_signed(w[1], w[2])
            y = to_signed(w[3], w[4])
            z = to_signed(w[5], w[6])
            if tag == 1:
                gx = x
                gy = y
                gz = z
            elif tag == 2:
                ax = x
                ay = y
                az = z
                t = tnow - int((n - 1 - k) * 9.6)
                k = k + 1
                f.write(str(t) + "," + str(ax) + "," + str(ay) + "," + str(az) + "," + str(gx) + "," + str(gy) + "," + str(gz) + "," + utc + "," + lat + "," + lon + "," + speed + "," + alt + "," + sats + "," + fix + "," + course + "," + hdop + "," + vsys + "\n")
    now = time.ticks_ms()
    if time.ticks_diff(now, last_flush) > 1000:
        f.flush()
        vsys = "%.2f" % (vsys_adc.read_u16() / 65535 * 3.3 * 3)
        last_flush = now
        led.toggle()
    if not renamed and fix != "0" and len(date) == 6:
        try:
            f.close()
            newname = name[:-4] + "_20" + date[4:6] + "-" + date[2:4] + "-" + date[0:2] + "_" + utc[0:4] + "Z.csv"
            os.rename(name, newname)
            name = newname
            print(name)
        except:
            pass
        f = open(name, "a")
        renamed = True

f.close()
print("done")
