import os
import time
import numpy as np
import cv2
from ppadb.client import Client as AdbClient

# =====================================================================
# CONFIGURATION & TIMELINE
# =====================================================================

# Gameplay Timeline: (timestamp_sec, action_type, *args)
GAMEPLAY_TIMELINE = [(2.29, 'jump'), (2.94, 'jump'), (3.43, 'jump'), (4.11, 'jump'), (6.39, 'jump'), (7.53, 'jump'), (8.78, 'jump'), (8.98, 'jump'), (10.39, 'jump'), (10.6, 'jump'), (12.17, 'slide', 632), (13.43, 'slide', 616), (14.79, 'slide', 912), (16.59, 'jump'), (17.46, 'jump'), (18.59, 'jump'), (19.18, 'jump'), (19.43, 'jump'), (20.17, 'jump'), (20.71, 'jump'), (21.23, 'jump'), (24.0, 'slide', 799), (25.63, 'jump'), (26.34, 'jump'), (27.57, 'jump'), (27.83, 'jump'), (29.06, 'jump'), (29.64, 'jump'), (30.26, 'jump'), (30.83, 'jump'), (31.46, 'jump'), (31.77, 'jump'), (32.52, 'jump'), (33.0, 'jump'), (33.71, 'jump'), (34.21, 'jump'), (34.91, 'jump'), (35.08, 'jump'), (37.85, 'jump'), (38.82, 'jump'), (39.73, 'jump'), (40.12, 'jump'), (43.04, 'slide', 1783), (45.5, 'slide', 1608), (47.63, 'jump'), (47.91, 'jump'), (49.11, 'jump'), (49.35, 'jump'), (50.12, 'jump'), (51.61, 'jump'), (51.89, 'jump'), (52.67, 'jump'), (52.85, 'jump'), (53.61, 'jump'), (53.8, 'jump'), (54.64, 'jump'), (54.83, 'jump'), (56.41, 'slide', 712), (58.63, 'jump'), (59.71, 'jump'), (60.99, 'jump'), (61.27, 'jump'), (62.28, 'jump'), (62.55, 'jump'), (63.71, 'jump'), (64.29, 'jump'), (64.85, 'jump'), (65.41, 'jump'), (66.06, 'jump'), (66.36, 'jump'), (67.12, 'jump'), (67.28, 'jump'), (68.06, 'jump'), (68.62, 'jump'), (68.88, 'jump'), (69.71, 'jump'), (70.15, 'jump'), (71.6, 'jump'), (72.47, 'jump'), (73.35, 'slide', 455), (74.63, 'jump'), (74.99, 'jump'), (75.87, 'jump'), (76.61, 'jump'), (76.86, 'jump'), (77.8, 'jump'), (78.41, 'jump'), (79.31, 'jump'), (79.98, 'jump'), (80.75, 'slide', 743), (81.99, 'jump'), (82.3, 'jump'), (83.07, 'jump'), (83.67, 'jump'), (84.3, 'jump'), (85.03, 'slide', 327), (86.38, 'jump'), (87.1, 'jump'), (87.84, 'jump'), (88.48, 'jump'), (89.23, 'slide', 864), (90.34, 'jump'), (90.95, 'slide', 632), (91.88, 'jump'), (92.5, 'jump'), (95.42, 'jump'), (95.71, 'jump'), (96.9, 'slide', 776), (97.95, 'jump'), (98.71, 'jump'), (98.96, 'jump'), (99.93, 'jump')]

# --- UI Bounding Boxes (X_min, Y_min, X_max, Y_max) ---
# Update these by looking at the top-left and bottom-right corners of the buttons
BOX_JUMP           = (113, 735, 300, 832)
BOX_SLIDE          = (1303, 735, 1490, 832)
BOX_LOBBY_PLAY     = (918, 727, 1332, 809)  # The Play button on the main lobby
BOX_PRE_START_PLAY = (918, 727, 1332, 809)  # The Play button on the pre-start (boosts) screen
BOX_RETURN         = (437, 731, 726, 816)   # The button to return to lobby after game over

# --- State Detection Image Paths ---
# NOTE: these are resolved relative to this script's own folder, not your
# terminal's current working directory. This avoids the #1 cause of a
# silent "stuck in unknown state" bug: cv2.imread() failing quietly
# because the script was launched from a different folder.
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(SCRIPT_DIR, "templates")

TEMPLATE_PATHS = {
    "lobby":      os.path.join(TEMPLATE_DIR, "lobby_indicator.png"),
    "pre_start":  os.path.join(TEMPLATE_DIR, "pre_start.png"),
    "in_game":    os.path.join(TEMPLATE_DIR, "in_game.png"),
    "game_over":  os.path.join(TEMPLATE_DIR, "game_over.png"),
}

CONFIDENCE_THRESHOLD = 0.7

# Set to True to print the best match score every single loop, even when
# nothing crosses the threshold. Extremely useful for tuning thresholds
# and confirming templates are cropped from the right screen resolution.
DEBUG_MATCH_SCORES = True

# Set to True to save a timestamped screenshot every time the state is
# "unknown" for longer than UNKNOWN_DUMP_AFTER seconds. Lets you inspect
# exactly what the bot is seeing when it can't classify the screen.
DEBUG_DUMP_UNKNOWN = True
UNKNOWN_DUMP_AFTER = 5.0
DEBUG_DIR = os.path.join(SCRIPT_DIR, "debug_screens")


# =====================================================================
# CORE SYSTEM LOGIC
# =====================================================================

class CookieBot:
    def __init__(self, host="127.0.0.1", port=5037, max_runs=0):
        self.max_runs = max_runs
        self.current_runs = 0
        self._unknown_since = None

        print(f"Connecting to ADB server at {host}:{port} ...")
        self.client = AdbClient(host=host, port=port)

        devices = self.client.devices()
        if not devices:
            raise RuntimeError(
                "No ADB devices connected. Run `adb devices` in a terminal "
                "to confirm your emulator/phone shows up as 'device' (not "
                "'unauthorized' or 'offline') before running this script."
            )
        self.device = devices[0]
        print(f"Connected to device: {self.device.serial}")

        # Sanity check: confirm screencap actually works before we start
        # the main loop, so a broken ADB pipe fails loudly and immediately
        # instead of hanging silently inside run().
        test_shot = self.device.screencap()
        if not test_shot:
            raise RuntimeError(
                "device.screencap() returned nothing. Try `adb shell "
                "screencap -p /sdcard/test.png` manually to check ADB "
                "screenshot permissions on this device."
            )
        print(f"Screencap test OK ({len(test_shot)} bytes).")

        # Load templates with explicit diagnostics instead of failing silently
        self.templates = {}
        any_failed = False
        for name, path in TEMPLATE_PATHS.items():
            img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
            if img is None:
                print(f"  [FAIL] Template '{name}' could not be loaded from: {path}")
                any_failed = True
            else:
                print(f"  [OK]   Template '{name}' loaded ({img.shape[1]}x{img.shape[0]}) from: {path}")
            self.templates[name] = img

        if any_failed:
            print(
                "\nWARNING: one or more templates failed to load. Any state "
                "with a missing template can NEVER be detected, and if ALL "
                "templates fail, the bot will sit in 'unknown' forever with "
                "no error -- this looks exactly like the bot being 'stuck'.\n"
                f"Expected folder: {TEMPLATE_DIR}\n"
            )

        if DEBUG_DUMP_UNKNOWN:
            os.makedirs(DEBUG_DIR, exist_ok=True)

    # --- Randomization Methods ---

    def get_gaussian_coords(self, box):
        """Calculates a 2D Gaussian coordinate within the given bounding box."""
        xmin, ymin, xmax, ymax = box
        center_x = (xmin + xmax) / 2
        center_y = (ymin + ymax) / 2

        std_x = (xmax - xmin) / 6
        std_y = (ymax - ymin) / 6

        x = int(np.clip(np.random.normal(center_x, std_x), xmin, xmax))
        y = int(np.clip(np.random.normal(center_y, std_y), ymin, ymax))
        return x, y

    def get_jitter(self):
        """Returns a Gaussian timing jitter in seconds, clipped to +/- 0.04s."""
        jitter = np.random.normal(0, 0.015)
        return np.clip(jitter, -0.04, 0.04)

    # --- ADB Interaction Methods ---

    def capture_screen(self):
        result = self.device.screencap()
        if not result:
            raise RuntimeError("screencap() returned empty result mid-run.")
        nparr = np.frombuffer(result, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)
        if img is None:
            raise RuntimeError(
                "cv2.imdecode() failed to decode the screencap bytes. "
                "The screenshot data may be corrupted or in an unexpected format."
            )
        return img

    def detect_state(self, screen):
        best_name, best_score = "unknown", -1.0
        for state_name, template in self.templates.items():
            if template is None:
                continue
            if template.shape[0] > screen.shape[0] or template.shape[1] > screen.shape[1]:
                # Template is bigger than the screen capture -- guaranteed
                # never to match. Usually means the template was cropped
                # from a screenshot at a different resolution than the
                # device is currently rendering at.
                continue
            res = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, _ = cv2.minMaxLoc(res)
            if max_val > best_score:
                best_name, best_score = state_name, max_val
            if max_val >= CONFIDENCE_THRESHOLD:
                return state_name

        if DEBUG_MATCH_SCORES:
            print(f"  [no match] closest state: '{best_name}' (score={best_score:.3f}, "
                  f"threshold={CONFIDENCE_THRESHOLD})")

        return "unknown"

    def tap(self, box):
        """Simulates a human tap by holding for a random tiny duration (50-150ms)."""
        x, y = self.get_gaussian_coords(box)
        # Gaussian distribution for tap duration (mean 85ms, std dev 20ms)
        tap_duration = int(np.clip(np.random.normal(85, 20), 50, 150))
        self.device.shell(f"input swipe {x} {y} {x} {y} {tap_duration}")

    def hold(self, box, duration_ms):
        """Simulates a press-and-hold by swiping in place (0 distance)."""
        x, y = self.get_gaussian_coords(box)
        self.device.shell(f"input swipe {x} {y} {x} {y} {duration_ms}")

    # --- Gameplay Execution ---

    def execute_timeline(self, latency_offset=0.15):
        print("State: In-Game. Baseline anchor set. Executing timeline...")
        start_time = time.time() - latency_offset
        timeline = sorted(GAMEPLAY_TIMELINE, key=lambda x: x[0])

        for action_config in timeline:
            target_offset = action_config[0]
            action_type = action_config[1]

            # Apply Jitter to absolute target time
            jitter = self.get_jitter()
            target_time = start_time + target_offset + jitter

            # Polling loop to hit exact timestamp
            while time.time() < target_time:
                if target_time - time.time() > 0.005:
                    time.sleep(0.001)

            # Execute Action
            if action_type == "jump":
                self.tap(BOX_JUMP)
                print(f"  -> jump @ {target_offset}s")
            elif action_type == "double_jump":
                self.tap(BOX_JUMP)
                delay = 0.150 + self.get_jitter()
                time.sleep(max(0.05, delay))
                self.tap(BOX_JUMP)
                print(f"  -> double_jump @ {target_offset}s")
            elif action_type == "slide":
                self.hold(BOX_SLIDE, action_config[2])
                print(f"  -> slide @ {target_offset}s for {action_config[2]}ms")

        print("Timeline complete. Waiting for game over screen...")

    # --- Main Loop ---

    def run(self):
        print("Starting CookieBot...\n")
        in_game_verified = False

        while True:
            if self.max_runs > 0 and self.current_runs >= self.max_runs:
                print(f"\nTarget of {self.max_runs} runs reached! Shutting down safely.")
                break

            screen = self.capture_screen()
            state = self.detect_state(screen)
            print(f"[state] {state}")

            if state == "unknown":
                if self._unknown_since is None:
                    self._unknown_since = time.time()
                elif DEBUG_DUMP_UNKNOWN and (time.time() - self._unknown_since) > UNKNOWN_DUMP_AFTER:
                    fname = os.path.join(DEBUG_DIR, f"unknown_{int(time.time())}.png")
                    cv2.imwrite(fname, screen)
                    print(f"  [debug] been 'unknown' for {UNKNOWN_DUMP_AFTER}s+, "
                          f"saved current screen to: {fname}")
                    self._unknown_since = time.time()  # reset so it doesn't spam every loop
            else:
                self._unknown_since = None

            if state == "lobby":
                print("Detected Lobby. Simulating reaction time...")
                time.sleep(np.random.uniform(0.6, 1.2))  # Random human reaction delay
                self.tap(BOX_LOBBY_PLAY)
                in_game_verified = False
                time.sleep(1.5)  # Wait for animation to pre-start screen

            elif state == "pre_start":
                print("Detected Pre-Start. Simulating reaction time...")
                time.sleep(np.random.uniform(0.6, 1.2))  # Random human reaction delay
                self.tap(BOX_PRE_START_PLAY)
                in_game_verified = False
                time.sleep(2.0)  # Wait for loading screen to begin

            elif state == "in_game":
                if not in_game_verified:
                    in_game_verified = True
                    self.execute_timeline()

            elif state == "game_over":
                print("Detected Game Over. Simulating reaction time...")
                time.sleep(np.random.uniform(1.0, 2.0))  # Slightly longer reaction for results screen
                self.tap(BOX_RETURN)
                in_game_verified = False

                self.current_runs += 1
                print(f"--- Completed Run {self.current_runs} ---")

                time.sleep(2.0)

            time.sleep(0.5)


if __name__ == "__main__":
    try:
        user_input = input("How many runs do you want to complete? (Enter 0 for infinite): ")
        target_runs = int(user_input) if user_input.strip().isdigit() else 0

        bot = CookieBot(max_runs=target_runs)
        bot.run()
    except KeyboardInterrupt:
        print("\nBot stopped by user.")
    except RuntimeError as e:
        print(f"\n[FATAL] {e}")
