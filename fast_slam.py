import time
import numpy as np
import cv2
from rplidar import RPLidar
from breezyslam.algorithms import RMHC_SLAM
from breezyslam.sensors import Laser

# --- CONFIGURATION ---
PORT_NAME = '/dev/ttyUSB0'
MAP_SIZE_PIXELS = 600        # Smaller map = Faster processing
MAP_SIZE_METERS = 12         # 12 Meter range (good for a single room)
SCAN_SIZE = 360              # 1 reading per degree

# Setup SLAM
lidar_model = Laser(scan_size=SCAN_SIZE, scan_rate_hz=10, detection_angle_degrees=360, distance_no_detection_mm=12000)
slam = RMHC_SLAM(lidar_model, MAP_SIZE_PIXELS, MAP_SIZE_METERS)

def run_fast_slam():
    # Connect to Lidar
    lidar = RPLidar(PORT_NAME, baudrate=115200, timeout=3)
    
    # Pre-allocate buffer for the map image
    map_bytes = bytearray(MAP_SIZE_PIXELS * MAP_SIZE_PIXELS)

    try:
        print("1. Connecting...")
        lidar.start_motor()
        try: lidar.set_motor_pwm(1023)
        except: pass
        
        print(">> TILT LIDAR NOW IF NEEDED <<")
        time.sleep(2) 

        print("2. Starting Fast SLAM... (Press 'q' in the window to quit)")

        for i, scan in enumerate(lidar.iter_scans()):
            
            # --- 1. Data Processing (Same as before) ---
            distances = [0] * 360
            for (_, angle, dist) in scan:
                if dist > 0:
                    index = min(int(angle), 359)
                    distances[index] = dist
            
            # Convert to millimeters for BreezySLAM
            slam_distances = [d if d > 0 else 0 for d in distances]

            # --- 2. Update SLAM Core ---
            slam.update(slam_distances)
            
            # Get robot position (x, y, angle)
            x, y, theta = slam.getpos()

            # --- 3. Visualization (OpenCV is fast!) ---
            # Retrieve the map
            slam.getmap(map_bytes)
            
            # Convert bytes to a numpy image
            map_img = np.frombuffer(map_bytes, dtype=np.uint8).reshape((MAP_SIZE_PIXELS, MAP_SIZE_PIXELS))
            
            # OPTIONAL: Colorize the map (Make it look cool/matrix style)
            # Apply a colormap: 0=Black, 255=White -> We flip it so space is Black
            # map_color = cv2.applyColorMap(map_img, cv2.COLORMAP_JET)
            
            # Draw the robot's position as a red circle
            # We map the robot's real-world X/Y to pixel X/Y
            center_scale = MAP_SIZE_METERS * 1000 
            pixel_x = int((x / center_scale) * MAP_SIZE_PIXELS)
            pixel_y = int((y / center_scale) * MAP_SIZE_PIXELS)
            
            # In BreezySLAM, the map is usually bottom-left origin, OpenCV is top-left.
            # We might need to flip the visualization vertically or adjust coordinates.
            # For raw debugging, we just show the map_img directly.
            
            cv2.imshow("Fast SLAM (Press 'q' to quit)", map_img)

            # Check for quit key (Delay 1ms = runs as fast as possible)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    except Exception as e:
        print(f"Error: {e}")
    finally:
        print("Stopping...")
        lidar.stop()
        lidar.stop_motor()
        lidar.disconnect()
        cv2.destroyAllWindows()

if __name__ == '__main__':
    run_fast_slam()