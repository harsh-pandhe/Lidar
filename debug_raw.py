import serial
import time

PORT = '/dev/ttyUSB0'

def force_motor_on():
    try:
        print(f"Opening {PORT} and toggling DTR/RTS to wake motor...")
        # dsrdtr=True is key for some adapters to power the motor
        ser = serial.Serial(PORT, 115200, timeout=1, dsrdtr=True)
        
        # Toggle lines - one of these combinations usually starts the motor
        print("Setting DTR to False, RTS to True...")
        ser.dtr = False
        ser.rts = True
        time.sleep(2)
        
        if ser.in_waiting == 0:
            print("No luck. Trying DTR to True, RTS to False...")
            ser.dtr = True
            ser.rts = False
            time.sleep(2)

        print("Listening for 5 seconds. Watch the Lidar to see if it spins!")
        start = time.time()
        while time.time() - start < 5:
            if ser.in_waiting > 0:
                print(f"SUCCESS! Data is flowing: {ser.read(ser.in_waiting).hex()[:50]}...")
                ser.close()
                return
            time.sleep(0.1)
            
        print("Still no data. The motor is physically silent.")
        ser.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    force_motor_on()