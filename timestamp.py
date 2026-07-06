import os
import time
import cv2
import numpy as np
from pynput import keyboard
from ppadb.client import Client as AdbClient

# =====================================================================
# CONFIGURATION
# =====================================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
IN_GAME_TEMPLATE_PATH = os.path.join(SCRIPT_DIR, "templates", "in_game.png")
CONFIDENCE_THRESHOLD = 0.5

start_time = None
final_log = []
k_press_data = {}

# =====================================================================
# 1. ADB & VISION SETUP
# =====================================================================
print("Connecting to ADB...")
client = AdbClient(host="127.0.0.1", port=5037)
devices = client.devices()
if not devices:
    raise RuntimeError("No ADB devices connected.")
device = devices[0]
print(f"Connected to device: {device.serial}")

template = cv2.imread(IN_GAME_TEMPLATE_PATH, cv2.IMREAD_GRAYSCALE)
if template is None:
    raise RuntimeError(f"Could not load template at {IN_GAME_TEMPLATE_PATH}")

def capture_screen():
    result = device.screencap()
    nparr = np.frombuffer(result, np.uint8)
    return cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)

def wait_for_game_start():
    print("\n[Phase 1] Watching screen for 'in_game.png'...")
    while True:
        screen = capture_screen()
        
        # ==========================================================
        # FIX 2: CROP THE SEARCH AREA
        # Change these numbers to roughly match where your template is!
        # Format: screen[y_start : y_end,  x_start : x_end]
        # Example: Top right corner of a 1080p screen
        # ==========================================================
        cropped_screen = screen[0:83, 60:550] 
        
        # Safety check: make sure your crop area isn't smaller than your template
        if template.shape[0] > cropped_screen.shape[0] or template.shape[1] > cropped_screen.shape[1]:
            print("ERROR: Your crop area is smaller than your template image!")
            time.sleep(1)
            continue
            
        # Notice we are now searching 'cropped_screen' instead of 'screen'
        res = cv2.matchTemplate(cropped_screen, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, _ = cv2.minMaxLoc(res)
        
        if max_val >= CONFIDENCE_THRESHOLD:
            trigger_time = time.time()
            print(f"\n>>> IN-GAME DETECTED! (Confidence: {max_val:.2f}) <<<")
            print(">>> TIMELINE STARTED AT 0.0s! <<<")
            return trigger_time

# =====================================================================
# 2. KEYBOARD RECORDER LOGIC
# =====================================================================
def on_press(key):
    global start_time
    if start_time is None:
        return 

    current_action_time = time.time()
    elapsed_seconds = current_action_time - start_time
    
    try:
        if key.char == 'j':
            entry = (round(elapsed_seconds, 2), "jump")
            final_log.append(entry)
            print(f"[{elapsed_seconds:.2f}s] Recorded: {entry}")
            
        elif key.char == 'k':
            if 'k' not in k_press_data:
                k_press_data['k'] = {
                    'abs_press_time': current_action_time, 
                    'rel_elapsed_time': elapsed_seconds    
                }
    except AttributeError:
        pass

def on_release(key):
    global start_time
    if start_time is None:
        return

    try:
        if key.char == 'k' and 'k' in k_press_data:
            release_time = time.time()
            press_data = k_press_data.pop('k')
            
            duration_ms = int((release_time - press_data['abs_press_time']) * 1000)
            entry = (round(press_data['rel_elapsed_time'], 2), "slide", duration_ms)
            final_log.append(entry)
            print(f"[{entry[0]}s] Recorded: {entry}")
            
    except AttributeError:
        if key == keyboard.Key.esc:
            print("\n--- Recording Stopped ---")
            print("Copy this directly into your bot's GAMEPLAY_TIMELINE array:\n")
            # --- Changed to print on a single line ---
            print(final_log) 
            return False

# =====================================================================
# MAIN EXECUTION
# =====================================================================
if __name__ == "__main__":
    listener = keyboard.Listener(on_press=on_press, on_release=on_release)
    listener.start()
    
    start_time = wait_for_game_start()
    
    print("\n[Phase 2] Recording inputs. Press 'j' to jump, hold 'k' to slide.")
    print("Press 'ESC' to stop recording and print the timeline.")
    
    listener.join()