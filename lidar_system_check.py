import serial
import time

# Use the port found in dmesg
PORT = '/dev/ttyUSB0'

try:
    print(f"Connecting to {PORT}...")
    # dsrdtr=True is essential for many A1 adapters to power the logic board
    ser = serial.Serial(PORT, 115200, timeout=2, dsrdtr=True)
    ser.dtr = True 
    
    print("Sending RESET command (A5 40)...")
    ser.write(b'\xA5\x40')
    time.sleep(1)
    
    if ser.in_waiting > 0:
        data = ser.read(ser.in_waiting)
        print(f"SUCCESS! Hardware responded with: {data.hex().upper()}")
        print("Your Lidar is now talking. You can run test_lidar.py.")
    else:
        print("FAILED: No response. Check the ribbon cable and USB cable again.")
        
    ser.close()
except Exception as e:
    print(f"Error: {e}")