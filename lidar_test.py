import serial
import time

# CONFIGURATION
PORT = '/dev/ttyUSB0'
BAUD = 460800

try:
    print(f"Attempting to connect to {PORT}...")
    ser = serial.Serial(PORT, BAUD, timeout=1)
    
    if ser.is_open:
        print(f"Connected! Sending Start Command...")
        # Send Start command
        cmd = b'\xAA\x55\x60\x00\x5F'
        ser.write(cmd)
        print("Scanning... Press Ctrl+C to stop.")
        
        while True:
            # 1. Search for Header (AA 55)
            if ser.read(1) == b'\xAA':
                if ser.read(1) == b'\x55':
                    # Packet found! 
                    # The structure is usually: 
                    # [AA] [55] [CT] [LEN] [Dist_Low] [Dist_High] [Status] [Reserved] [Check]
                    
                    # Read the next 4 bytes: CT, LEN, Dist_L, Dist_H
                    info = ser.read(4)
                    
                    if len(info) == 4:
                        # info[0] is Command Type (0x60)
                        # info[1] is Payload Length (0x04)
                        dist_l = info[2]
                        dist_h = info[3]
                        
                        # Calculate Distance
                        distance = dist_l + (dist_h << 8)
                        
                        print(f"Distance: {distance} mm")

except KeyboardInterrupt:
    print("\nStopping...")
    ser.close()
except Exception as e:
    print(f"Error: {e}")
