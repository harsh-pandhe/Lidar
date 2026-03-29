import matplotlib.pyplot as plt
import numpy as np
from rplidar import RPLidar

PORT_NAME = '/dev/ttyUSB0'

def update_plot(lidar):
    plt.ion() # Interactive mode on
    fig, ax = plt.subplots(subplot_kw={'projection': 'polar'})
    ax.set_rmax(4000) # Max range 4000mm (4 meters)
    ax.grid(True)
    
    # Create an empty scatter plot
    scan_plot = ax.scatter([], [], s=5, c='red')
    
    try:
        print("Starting Scan... (Press Ctrl+C to stop)")
        for scan in lidar.iter_scans():
            # Scan data format: [(quality, angle, distance), ...]
            
            # Filter out bad data (distance = 0)
            valid_points = [p for p in scan if p[2] > 0]
            
            if not valid_points:
                continue

            # Convert to radians for matplotlib
            angles = [np.radians(p[1]) for p in valid_points]
            distances = [p[2] for p in valid_points]
            
            # Update the plot with new offsets
            scan_plot.set_offsets(np.c_[angles, distances])
            
            # Redraw smoothly
            fig.canvas.draw_idle()
            plt.pause(0.01)
            
    except KeyboardInterrupt:
        print("Stopping...")
    finally:
        lidar.stop()
        lidar.stop_motor()
        lidar.disconnect()

if __name__ == '__main__':
    lidar = RPLidar(PORT_NAME, baudrate=115200, timeout=3)
    
    # Force kickstart (since your motor is sticky)
    try:
        lidar.start_motor()
        lidar.set_motor_pwm(1023) 
    except: 
        pass
        
    update_plot(lidar)
    