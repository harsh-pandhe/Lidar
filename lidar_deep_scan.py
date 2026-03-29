import serial
import time
import binascii

PORT = '/dev/ttyUSB0'
BAUD = 115200

def send_command(ser, cmd):
    print(f"Sending: {binascii.hexlify(cmd)}")
    ser.write(cmd)
    time.sleep(0.5)

def diagnostic():
    try:
        print(f"--- RPLidar Deep Diagnostic on {PORT} ---")
        # Initialize with DTR/RTS set to True as a 'Power On' signal
        ser = serial.Serial(PORT, BAUD, timeout=2, dsrdtr=True)
        ser.dtr = True
        ser.rts = True
        
        # 1. TEST: GET DEVICE INFO (A5 50)
        # This works even if the motor is NOT spinning.
        print("\n[1/3] Testing Logic Board (Get Info)...")
        ser.reset_input_buffer()
        send_command(ser, b'\xA5\x50')
        
        response = ser.read(27) # Info response is usually 27 bytes
        if response:
            print(f"SUCCESS: Logic board responded!")
            print(f"Raw Info: {binascii.hexlify(response)}")
        else:
            print("FAILED: No response from logic board. (Check power/cable)")

        # 2. TEST: MOTOR KICKSTART
        # We try three ways to get it moving.
        print("\n[2/3] Testing Motor Kickstart...")
        print("Trying PWM Start command...")
        send_command(ser, b'\xA5\xF0\x02\x94\x02\xC1') # Start Motor command
        
        time.sleep(1)
        if ser.in_waiting == 0:
            print("Standard command failed. Toggling DTR Line...")
            ser.dtr = False # Some adapters use Low to enable motor
            time.sleep(1)
        
        print("--> LOOK AT THE LIDAR: Is it spinning now?")
        
        # 3. TEST: RAW MEASUREMENT STREAM
        print("\n[3/3] Testing Data Stream (Start Scan)...")
        send_command(ser, b'\xA5\x20') # Standard Scan
        
        start_time = time.time()
        data_caught = False
        while time.time() - start_time < 4:
            if ser.in_waiting > 0:
                chunk = ser.read(ser.in_waiting)
                print(f"SUCCESS: Caught {len(chunk)} bytes of raw scan data!")
                data_caught = True
                break
            time.sleep(0.1)
            
        if not data_caught:
            print("FAILED: Motor spinning or not, no scan data is reaching the PC.")

        ser.close()
        print("\n--- Diagnostic Complete ---")

    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    diagnostic()