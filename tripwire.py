import time
from rplidar import RPLidar

PORT_NAME = '/dev/ttyUSB0'
lidar = RPLidar(PORT_NAME, baudrate=115200, timeout=3)

# Define our "Danger Zone"
MIN_ANGLE = 0
MAX_ANGLE = 45
MAX_DIST_MM = 1000 # 1 meter

def check_zone():
    try:
        lidar.start_motor()
        # Force high speed if needed
        try: lidar.set_motor_pwm(1023)
        except: pass
        
        print(f"Monitoring zone: {MIN_ANGLE}-{MAX_ANGLE} degrees, < {MAX_DIST_MM/1000}m")
        print("Press Ctrl+C to stop.")

        for scan in lidar.iter_scans():
            for (_, angle, distance) in scan:
                # Check if point is in the danger zone
                if (MIN_ANGLE <= angle <= MAX_ANGLE) and (distance > 0 and distance < MAX_DIST_MM):
                    print(f"ALARM! Object detected at {angle:.1f}° ({distance:.0f}mm)")
                    # In a real robot, you would stop motors here
                    
    except KeyboardInterrupt:
        print("Stopping...")
    finally:
        lidar.stop()
        lidar.stop_motor()
        lidar.disconnect()

if __name__ == '__main__':
    check_zone()
    