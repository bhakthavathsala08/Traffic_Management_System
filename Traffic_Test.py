import cv2
import numpy as np
from ultralytics import YOLO

# 1. Load the lightweight YOLO model
model = YOLO("yolov8n.pt")

# 2. Open 4 streams using your uploaded video file
# We offset the starting frame for each lane so they look like different streams
video_paths = ["north.mp4", "east.mp4", "south.mp4", "west.mp4"]
caps = [cv2.VideoCapture(path) for path in video_paths]

# Traffic Controller State Variables
current_green_lane = 0
timer_frames = 120  # Duration of green light cycle in frames (~4-5 seconds for snappy demo)
lane_scores = [0, 0, 0, 0]

print("====================================================")
print("CMRIT Smart 4-Way Traffic Control System Activated")
print("Press 'q' inside the video window to safely exit.")
print("====================================================")

while True:
    frames = []
    
    # Process all 4 lanes simultaneously
    for i, cap in enumerate(caps):
        success, frame = cap.read()
        
        # Infinite loop loop back if a video track ends
        if not success:
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_offsets[i])
            success, frame = cap.read()
            
        # Resize frame down to optimize processing speed on standard laptops
        frame = cv2.resize(frame, (480, 270))
        
        # Run vehicle detection (Classes: 2=car, 3=motorcycle, 5=bus, 7=truck)
        results = model(frame, verbose=False, classes=[2, 3, 5, 7])
        
        # Dynamic Indian Junction Weighting Logic
        # 1 Bus/Truck = 5pts, 1 Car = 2pts, 1 Bike = 1pt
        score = 0
        for box in results[0].boxes:
            cls = int(box.cls[0])
            if cls == 3: score += 1     
            elif cls == 2: score += 2   
            elif cls == 5 or cls == 7: score += 5 
            
        lane_scores[i] = score
        
        # Generate the standard bounding box visualization frame
        annotated_frame = results[0].plot()
        
        # UI Logic: Apply state-based color boundaries (Green vs Red)
        if i == current_green_lane:
            color = (0, 255, 0) # Green border/text
            status_text = f"LANE {i+1}: GREEN | Clear Lane"
        else:
            color = (0, 0, 255) # Red border/text
            status_text = f"LANE {i+1}: RED | Waiting"
            
        # Draw a sleek HUD overlay bar on top of each video feed quadrant
        cv2.rectangle(annotated_frame, (0, 0), (480, 45), (15, 15, 15), -1)
        cv2.putText(annotated_frame, status_text, (15, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        cv2.putText(annotated_frame, f"Density Score: {score}", (300, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Draw colored border wrapper around the specific quadrant view
        cv2.rectangle(annotated_frame, (0, 0), (480, 270), color, 5)
        
        frames.append(annotated_frame)
        
    # Count down current signal timeline
    timer_frames -= 1
    
    # DENSITY BRAIN CRITICAL DECISION POINT:
    # When the green light cycle expires, calculate who gets priority next based on congestion
    if timer_frames <= 0:
        # Switch immediately to the lane with the highest current Traffic Weight Score
        current_green_lane = lane_scores.index(max(lane_scores))
        timer_frames = 120 # Reset cycle countdown timer
        
    # Arrange the 4 quadrants into a unified 2x2 presentation grid array
    top_row = np.hstack((frames[0], frames[1]))
    bottom_row = np.hstack((frames[2], frames[3]))
    junction_dashboard = np.vstack((top_row, bottom_row))
    
    # Display Output window
    cv2.imshow("AI-Driven Dynamic 4-Way Traffic Junction Dashboard", junction_dashboard)
    
    # Safe break mechanism
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Clear resources properly on close
for cap in caps:
    cap.release()
cv2.destroyAllWindows()
print("System deactivated successfully.")