import serial
import time

PORT = '/dev/ttyUSB0'

def hard_reset():
    try:
        ser = serial.Serial(PORT, 115200, timeout=1)
        print("Sending Hard Reset Sequence...")
        # STOP command
        ser.write(b'\xA5\x25')
        time.sleep(0.1)
        # RESET command
        ser.write(b'\xA5\x40')
        time.sleep(1.0)
        # Re-enable motor via PWM-style start
        ser.write(b'\xA5\xF0\x02\x94\x02\xC1') 
        print("Sequence sent. Check for spin.")
        ser.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    hard_reset()