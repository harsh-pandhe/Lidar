from rplidar import RPLidar
import time

PORT_NAME = '/dev/ttyUSB0'

def run_lidar():
    lidar = RPLidar(PORT_NAME, baudrate=115200, timeout=3)

    try:
        print("1. Connected. Attempting to kickstart motor...")
        
        # Method A: Standard start
        lidar.start_motor()
        
        # Method B: FORCE MAX SPEED (Crucial for some A1M8 units)
        # 1023 is usually max speed (sometimes 660 on older firmware)
        try:
            lidar.set_motor_pwm(1023)
            print("   -> PWM forced to 1023")
        except:
            print("   -> PWM command not supported (ignoring)")

        print("2. Waiting 3 seconds for spin up...")
        time.sleep(3) 

        # Check if it's spinning by trying to read ONE byte
        if lidar._serial.in_waiting == 0:
            print("\nWARNING: No data coming in. Motor likely NOT spinning.")
        else:
            print(f"   -> Data detected in buffer! ({lidar._serial.in_waiting} bytes)")

        print("3. Attempting to scan...")
        for i, scan in enumerate(lidar.iter_scans()):
            print(f"Scan {i} | Points: {len(scan)}")
            if i > 10: break

    except Exception as e:
        print(f"\nERROR: {e}")

    finally:
        print("Stopping...")
        lidar.stop()
        lidar.stop_motor()
        lidar.disconnect()

if __name__ == '__main__':
    run_lidar()