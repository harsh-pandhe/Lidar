import time
import numpy as np
import matplotlib.pyplot as plt
from rplidar import RPLidar
from breezyslam.algorithms import RMHC_SLAM
from breezyslam.sensors import Laser

# --- CONFIGURATION ---
PORT_NAME = '/dev/ttyUSB0'
MAP_SIZE_PIXELS = 800
MAP_SIZE_METERS = 16 # Reduced to 16m for better indoor detail
SCAN_SIZE = 360 

# Setup SLAM
lidar_model = Laser(scan_size=SCAN_SIZE, scan_rate_hz=10, detection_angle_degrees=360, distance_no_detection_mm=12000)
slam = RMHC_SLAM(lidar_model, MAP_SIZE_PIXELS, MAP_SIZE_METERS)

def run_slam():
    plt.ion()
    fig, ax = plt.subplots(figsize=(8, 8))
    map_img = ax.imshow(np.zeros((MAP_SIZE_PIXELS, MAP_SIZE_PIXELS), dtype=np.uint8), 
                        cmap='gray', vmin=0, vmax=255, origin='lower')
    ax.set_title("Real-Time SLAM (Move Slowly!)")

    lidar = RPLidar(PORT_NAME, baudrate=115200, timeout=3)

    try:
        print("1. Connecting...")
        lidar.start_motor()
        try: lidar.set_motor_pwm(1023)
        except: pass
        time.sleep(2) # TILT THE LIDAR NOW!

        print("2. Mapping... (Ctrl+C to stop)")
        map_bytes = bytearray(MAP_SIZE_PIXELS * MAP_SIZE_PIXELS)

        for i, scan in enumerate(lidar.iter_scans()):
            # Create empty array of 360 measurements
            distances = [0] * 360
            
            # Map points to degrees
            for (_, angle, dist) in scan:
                if dist > 0:
                    index = min(int(angle), 359)
                    distances[index] = dist

            # Convert to mm for SLAM (0 means no return)
            slam_distances = [d if d > 0 else 0 for d in distances]

            # Update SLAM
            slam.update(slam_distances)

            # Draw Map every 10 frames
            if i % 10 == 0:
                slam.getmap(map_bytes)
                map_arr = np.frombuffer(map_bytes, dtype=np.uint8).reshape((MAP_SIZE_PIXELS, MAP_SIZE_PIXELS))
                map_img.set_data(map_arr)
                plt.pause(0.001)

    except KeyboardInterrupt:
        print("Stopping...")
    finally:
        lidar.stop()
        lidar.stop_motor()
        lidar.disconnect()

if __name__ == '__main__':
    run_slam()