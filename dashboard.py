import streamlit as st
import cv2
import time
import random

# 1. Setup the Web Page
st.set_page_config(page_title="Smart Junction System", layout="wide")
st.title("🚦 AI-Driven Smart Traffic Dashboard")
st.markdown("Live 4-Way Junction Telemetry & Automated Routing.")

# 2. Create the Video Files Dictionary (Make sure these match your folder!)
video_paths = {
    "North": "north.mp4",
    "East": "east.mp4",
    "South": "south.mp4",
    "West": "west.mp4"
}

# Open all 4 video streams
caps = {lane: cv2.VideoCapture(path) for lane, path in video_paths.items()}

# 3. Create Web Placeholders
# We create empty boxes on the website first, then we will pump video frames into them
col1, col2 = st.columns(2)

placeholders = {}
for lane in ["North", "East", "South", "West"]:
    with (col1 if lane in ["North", "South"] else col2):
        st.subheader(f"{lane} Approach")
        placeholders[lane] = {
            "status": st.empty(),
            "video": st.empty(),
            "metrics": st.empty()
        }
        st.divider()

# 4. System Variables
lanes = ["North", "East", "South", "West"]
current_green_index = 0
timer = 50  # Frames until the light changes (adjust this to make it faster/slower)

# 5. THE INFINITE VIDEO LOOP
# This is what makes the video play and the lights change automatically
while True:
    active_lane = lanes[current_green_index]
    
    for lane in lanes:
        # Read the next frame
        success, frame = caps[lane].read()
        
        # If video ends, loop it back to the start
        if not success:
            caps[lane].set(cv2.CAP_PROP_POS_FRAMES, 0)
            success, frame = caps[lane].read()
            
        # Convert video color for the web
        frame = cv2.resize(frame, (400, 250))
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Update the Video Placeholder
        placeholders[lane]["video"].image(frame_rgb, channels="RGB")
        
        # Update the Status and Timers Placeholder
        is_green = (lane == active_lane)
        if is_green:
            placeholders[lane]["status"].success(f"### 🟢 GREEN LIGHT")
            placeholders[lane]["metrics"].write(f"**Clearance Time Remaining:** {timer} units")
        else:
            placeholders[lane]["status"].error(f"### 🔴 RED LIGHT")
            placeholders[lane]["metrics"].write(f"**Status:** Holding Traffic")

    # Countdown the timer
    timer -= 1
    
    # When timer hits zero, change the light to the next lane!
    if timer <= 0:
        current_green_index = (current_green_index + 1) % 4  # Cycles 0, 1, 2, 3
        timer = 500  # Reset timer
        
    # Small delay to keep the video running at a normal speed (roughly 30 FPS)
    time.sleep(0.03)