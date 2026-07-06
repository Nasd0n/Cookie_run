import os
import time
import numpy as np
import cv2
from ppadb.client import Client as AdbClient

# =====================================================================
# CONFIGURATION & TIMELINE
# =====================================================================

# Gameplay Timeline: (timestamp_sec, action_type, *args)
GAMEPLAY_TIMELINE = [(1.28, 'jump'), (1.89, 'jump'), (2.48, 'jump'), (3.11, 'jump'), (4.2, 'jump'), (6.01, 'jump'), (6.94, 'jump'), (8.35, 'jump'), (8.63, 'jump'), (10.03, 'jump'), (10.26, 'jump'), (12.12, 'jump'), (12.98, 'slide', 976), (14.42, 'slide', 952), (16.34, 'jump'), (17.01, 'jump'), (17.58, 'jump'), (18.18, 'jump'), (18.83, 'jump'), (19.42, 'jump'), (19.95, 'jump'), (20.52, 'jump'), (21.06, 'jump'), (21.63, 'jump'), (22.14, 'jump'), (22.71, 'jump'), (23.23, 'jump'), (23.84, 'jump'), (24.4, 'jump'), (24.98, 'jump'), (25.56, 'jump'), (26.17, 'jump'), (26.75, 'jump'), (27.6, 'jump'), (28.23, 'jump'), (29.13, 'jump'), (30.54, 'jump'), (31.1, 'jump'), (31.67, 'jump'), (32.31, 'jump'), (33.18, 'jump'), (33.56, 'jump'), (34.31, 'jump'), (35.93, 'slide', 136), (36.79, 'jump'), (37.43, 'jump'), (37.99, 'jump'), (38.56, 'jump'), (39.04, 'jump'), (39.92, 'slide', 136), (40.17, 'slide', 96), (40.37, 'slide', 111), (40.53, 'slide', 103), (40.71, 'slide', 144), (40.9, 'slide', 111), (41.09, 'slide', 1711), (42.93, 'jump'), (43.13, 'jump'), (44.03, 'jump'), (44.59, 'jump'), (45.17, 'jump'), (45.73, 'jump'), (46.27, 'jump'), (46.83, 'jump'), (47.4, 'jump'), (47.99, 'jump'), (48.59, 'jump'), (49.07, 'jump'), (49.61, 'jump'), (50.13, 'jump'), (50.67, 'jump'), (51.2, 'jump'), (51.77, 'jump'), (52.37, 'jump'), (52.95, 'jump'), (53.55, 'jump'), (54.5, 'slide', 287), (54.97, 'jump'), (55.79, 'jump'), (56.36, 'jump'), (56.9, 'jump'), (57.45, 'jump'), (58.39, 'jump'), (58.64, 'jump'), (59.39, 'jump'), (59.76, 'jump'), (60.92, 'jump'), (61.51, 'jump'), (62.06, 'jump'), (62.62, 'jump'), (63.23, 'jump'), (63.8, 'jump'), (64.39, 'jump'), (64.98, 'jump'), (66.04, 'jump'), (66.62, 'jump'), (67.2, 'jump'), (67.81, 'jump'), (68.88, 'jump'), (69.75, 'jump'), (70.37, 'slide', 688), (71.22, 'jump'), (71.77, 'jump'), (72.35, 'jump'), (72.94, 'jump'), (73.5, 'jump'), (74.07, 'jump'), (74.66, 'jump'), (75.19, 'jump'), (75.71, 'jump'), (76.29, 'jump'), (76.83, 'jump'), (77.31, 'jump'), (77.83, 'jump'), (78.29, 'jump'), (78.95, 'jump'), (79.52, 'jump'), (80.08, 'jump'), (80.67, 'jump'), (81.27, 'jump'), (82.07, 'slide', 63), (83.35, 'slide', 3591), (87.12, 'jump'), (87.65, 'slide', 416), (88.26, 'jump'), (88.79, 'jump'), (89.25, 'slide', 2624), (92.26, 'jump'), (92.78, 'slide', 191), (93.14, 'jump'), (94.48, 'jump'), (95.08, 'jump'), (95.29, 'jump'), (96.03, 'jump'), (97.0, 'jump'), (97.91, 'jump'), (98.08, 'jump'), (98.75, 'jump'), (99.31, 'jump'), (99.9, 'jump'), (100.47, 'jump'), (101.11, 'jump'), (101.68, 'jump'), (102.25, 'jump'), (102.83, 'jump'), (103.43, 'jump'), (103.99, 'jump'), (104.63, 'jump'), (105.25, 'jump'), (105.83, 'jump'), (106.36, 'jump'), (106.9, 'jump'), (107.51, 'jump'), (108.08, 'jump'), (108.64, 'jump'), (109.19, 'jump'), (109.77, 'jump'), (110.36, 'jump'), (111.13, 'jump'), (111.77, 'jump'), (112.04, 'jump'), (112.91, 'jump'), (113.19, 'jump'), (114.03, 'slide', 1336), (115.53, 'jump'), (116.41, 'jump'), (116.71, 'jump'), (117.71, 'jump'), (119.63, 'jump'), (120.27, 'jump'), (120.95, 'jump'), (121.18, 'jump'), (121.83, 'slide', 567), (122.94, 'jump'), (123.19, 'jump'), (123.95, 'jump'), (124.51, 'jump'), (125.11, 'jump'), (125.64, 'jump'), (126.23, 'jump'), (126.83, 'jump'), (127.39, 'jump'), (127.99, 'jump'), (128.53, 'jump'), (129.08, 'jump'), (129.61, 'jump'), (130.13, 'jump'), (130.67, 'jump'), (131.23, 'jump'), (131.75, 'jump'), (132.28, 'jump'), (132.79, 'jump'), (133.36, 'jump'), (133.92, 'jump'), (134.49, 'jump'), (135.05, 'jump'), (135.55, 'slide', 688), (136.92, 'slide', 232), (137.29, 'slide', 232), (138.65, 'jump'), (139.27, 'jump'), (139.87, 'jump'), (140.67, 'slide', 1383), (142.19, 'jump'), (142.43, 'jump'), (143.65, 'jump'), (144.23, 'jump'), (144.99, 'jump'), (145.46, 'slide', 671), (146.2, 'jump'), (146.38, 'jump'), (147.04, 'jump'), (148.87, 'jump'), (150.06, 'slide', 159), (151.0, 'jump'), (151.87, 'jump'), (153.02, 'jump'), (153.6, 'jump'), (154.18, 'jump'), (154.73, 'jump'), (155.24, 'jump'), (155.75, 'jump'), (156.3, 'jump'), (156.79, 'jump'), (157.42, 'jump'), (157.95, 'jump'), (158.51, 'jump'), (159.03, 'jump'), (159.57, 'jump'), (160.11, 'jump'), (160.66, 'jump'), (161.21, 'jump'), (161.75, 'jump'), (162.28, 'jump'), (162.81, 'jump'), (163.33, 'jump'), (163.93, 'jump'), (164.58, 'jump'), (165.19, 'jump'), (165.4, 'jump'), (165.93, 'jump'), (166.63, 'slide', 591), (167.31, 'jump'), (167.56, 'jump'), (168.13, 'jump'), (168.67, 'slide', 1456), (170.58, 'jump'), (171.54, 'jump'), (174.66, 'jump'), (174.97, 'jump'), (177.24, 'jump'), (177.81, 'jump'), (178.34, 'jump'), (179.07, 'jump'), (179.73, 'jump'), (180.23, 'jump'), (180.59, 'jump'), (181.25, 'jump'), (181.76, 'jump'), (182.28, 'jump'), (182.82, 'jump'), (183.31, 'jump'), (183.76, 'jump'), (184.27, 'jump'), (184.81, 'jump'), (185.32, 'jump'), (185.86, 'jump'), (186.38, 'jump'), (186.9, 'jump'), (187.47, 'jump'), (188.06, 'jump'), (188.62, 'jump'), (189.1, 'jump'), (189.67, 'jump'), (190.19, 'jump'), (190.72, 'jump'), (192.49, 'jump'), (192.71, 'jump'), (193.58, 'jump'), (195.03, 'jump'), (195.27, 'jump'), (195.77, 'slide', 816), (196.75, 'jump'), (197.37, 'jump'), (197.96, 'jump'), (198.9, 'jump'), (199.21, 'jump'), (199.94, 'slide', 392), (201.57, 'slide', 632), (202.29, 'jump'), (202.74, 'jump'), (202.92, 'jump'), (203.91, 'jump'), (204.54, 'jump'), (205.11, 'jump'), (205.95, 'jump'), (206.45, 'jump'), (206.95, 'jump'), (207.5, 'jump'), (207.99, 'jump'), (208.5, 'jump'), (209.0, 'jump'), (209.6, 'jump'), (210.15, 'jump'), (210.69, 'jump'), (211.22, 'jump'), (211.73, 'jump'), (212.25, 'jump'), (212.78, 'jump'), (213.31, 'jump'), (213.9, 'jump'), (214.41, 'jump'), (214.93, 'jump'), (215.46, 'jump'), (215.99, 'jump'), (216.5, 'jump'), (217.06, 'jump'), (217.55, 'jump'), (218.08, 'jump'), (218.62, 'jump'), (219.15, 'jump'), (219.65, 'jump'), (220.15, 'jump'), (220.63, 'jump'), (221.14, 'jump'), (221.69, 'jump'), (222.19, 'jump'), (222.68, 'jump'), (223.26, 'jump'), (223.55, 'jump'), (224.5, 'jump'), (225.16, 'jump'), (225.8, 'jump'), (226.61, 'jump'), (227.22, 'jump'), (227.45, 'jump'), (228.96, 'jump'), (229.63, 'slide', 511), (230.27, 'jump'), (230.89, 'jump'), (231.8, 'jump'), (232.63, 'jump'), (233.43, 'jump')]


# --- UI Bounding Boxes (X_min, Y_min, X_max, Y_max) ---
BOX_JUMP           = (113, 735, 300, 832)
BOX_SLIDE          = (1303, 735, 1490, 832)
BOX_LOBBY_PLAY     = (918, 727, 1332, 809)
BOX_PRE_START_PLAY = (918, 727, 1332, 809)
BOX_RETURN         = (437, 731, 726, 816)

# =====================================================================
# IN-GAME SCREEN CROP AREA
# =====================================================================
# Format: (Y_min, Y_max, X_min, X_max)
# Change these numbers to match your emulator pointer coordinates!
CROP_IN_GAME = (0, 83, 60, 550)
# =====================================================================

# --- State Detection Image Paths ---
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(SCRIPT_DIR, "templates")

TEMPLATE_PATHS = {
    "lobby":      os.path.join(TEMPLATE_DIR, "lobby_indicator.png"),
    "pre_start":  os.path.join(TEMPLATE_DIR, "pre_start.png"),
    "in_game":    os.path.join(TEMPLATE_DIR, "in_game.png"),
    "game_over":  os.path.join(TEMPLATE_DIR, "game_over.png"),
}

CONFIDENCE_THRESHOLD = 0.5
DEBUG_MATCH_SCORES = True
DEBUG_DUMP_UNKNOWN = True
UNKNOWN_DUMP_AFTER = 5.0
DEBUG_DIR = os.path.join(SCRIPT_DIR, "debug_screens")

# =====================================================================
# STATE MACHINE ORDER
# =====================================================================
# The bot only ever looks for the ONE state it expects to see next.
# This both speeds up detection (1 template match per frame instead of
# up to 4) and prevents the bot from ever "jumping" state out of order.
STATE_ORDER = ["lobby", "pre_start", "in_game", "game_over"]

# How long (sec) we're allowed to sit "not seeing the expected state"
# before we give up waiting and do a full scan across all templates to
# try to figure out where we actually are (self-healing / resync).
RESYNC_TIMEOUT = 8.0

# Poll interval while waiting for each state. in_game gets a much
# tighter loop so we react to the game actually starting as fast as
# possible right after tapping "pre_start".
POLL_INTERVAL = {
    "lobby": 0.5,
    "pre_start": 0.5,
    "in_game": 0.05,
    "game_over": 0.5,
}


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
                "to confirm your emulator/phone shows up as 'device'."
            )
        self.device = devices[0]
        print(f"Connected to device: {self.device.serial}")

        test_shot = self.device.screencap()
        if not test_shot:
            raise RuntimeError("device.screencap() returned nothing.")
        print(f"Screencap test OK ({len(test_shot)} bytes).")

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
            print(f"\nWARNING: one or more templates failed to load.\nExpected folder: {TEMPLATE_DIR}\n")

        if DEBUG_DUMP_UNKNOWN:
            os.makedirs(DEBUG_DIR, exist_ok=True)

        # Index into STATE_ORDER of the state we're currently expecting.
        self.expected_index = 0

    # -----------------------------------------------------------------
    # Randomization helpers
    # -----------------------------------------------------------------
    def get_gaussian_coords(self, box):
        xmin, ymin, xmax, ymax = box
        center_x = (xmin + xmax) / 2
        center_y = (ymin + ymax) / 2
        std_x = (xmax - xmin) / 6
        std_y = (ymax - ymin) / 6
        x = int(np.clip(np.random.normal(center_x, std_x), xmin, xmax))
        y = int(np.clip(np.random.normal(center_y, std_y), ymin, ymax))
        return x, y

    def get_jitter(self):
        jitter = np.random.normal(0, 0.015)
        return np.clip(jitter, -0.04, 0.04)

    # -----------------------------------------------------------------
    # Screen capture / detection
    # -----------------------------------------------------------------
    def capture_screen(self):
        result = self.device.screencap()
        if not result:
            raise RuntimeError("screencap() returned empty result mid-run.")
        nparr = np.frombuffer(result, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)
        if img is None:
            raise RuntimeError("cv2.imdecode() failed to decode the screencap bytes.")
        return img

    def _match_template(self, screen, state_name):
        """Run matchTemplate for a single named state, applying the
        in_game crop only when checking for in_game. Returns (matched, score)."""
        template = self.templates.get(state_name)
        if template is None:
            return False, -1.0

        if state_name == "in_game":
            ymin, ymax, xmin, xmax = CROP_IN_GAME
            search_area = screen[ymin:ymax, xmin:xmax]
        else:
            search_area = screen

        if template.shape[0] > search_area.shape[0] or template.shape[1] > search_area.shape[1]:
            return False, -1.0

        res = cv2.matchTemplate(search_area, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, _ = cv2.minMaxLoc(res)
        return max_val >= CONFIDENCE_THRESHOLD, max_val

    def check_expected_state(self, screen):
        """Check ONLY the state currently expected by the state machine."""
        expected_name = STATE_ORDER[self.expected_index]
        matched, score = self._match_template(screen, expected_name)
        if DEBUG_MATCH_SCORES:
            tag = "MATCH" if matched else "waiting"
            print(f"  [{tag}] expecting '{expected_name}' (score={score:.3f}, threshold={CONFIDENCE_THRESHOLD})")
        return expected_name, matched, score

    def full_scan(self, screen):
        """Fallback: check every known template and return the best match.
        Used only when we've been stuck waiting past RESYNC_TIMEOUT."""
        best_name, best_score = "unknown", -1.0
        for state_name in self.templates:
            matched, score = self._match_template(screen, state_name)
            if score > best_score:
                best_name, best_score = state_name, score
            if matched:
                return state_name, score
        return ("unknown" if best_score < CONFIDENCE_THRESHOLD else best_name), best_score

    # -----------------------------------------------------------------
    # Input helpers
    # -----------------------------------------------------------------
    def tap(self, box):
        x, y = self.get_gaussian_coords(box)
        tap_duration = int(np.clip(np.random.normal(85, 20), 50, 150))
        self.device.shell(f"input swipe {x} {y} {x} {y} {tap_duration}")

    def hold(self, box, duration_ms):
        x, y = self.get_gaussian_coords(box)
        self.device.shell(f"input swipe {x} {y} {x} {y} {duration_ms}")

    def execute_timeline(self, latency_offset=0.19):
        print("State: In-Game. Baseline anchor set. Executing timeline...")
        start_time = time.time() - latency_offset
        timeline = sorted(GAMEPLAY_TIMELINE, key=lambda x: x[0])

        for action_config in timeline:
            target_offset = action_config[0]
            action_type = action_config[1]

            jitter = self.get_jitter()
            target_time = start_time + target_offset + jitter

            while time.time() < target_time:
                if target_time - time.time() > 0.005:
                    time.sleep(0.001)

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

    # -----------------------------------------------------------------
    # State transition handlers
    # -----------------------------------------------------------------
    def _advance_state(self):
        self.expected_index = (self.expected_index + 1) % len(STATE_ORDER)

    def _handle_state(self, state_name):
        """Perform the action associated with a freshly-detected state,
        then advance the state machine to expect the next one."""
        if state_name == "lobby":
            print("Detected Lobby. Simulating reaction time...")
            time.sleep(np.random.uniform(0.6, 1.2))
            self.tap(BOX_LOBBY_PLAY)
            time.sleep(1.5)

        elif state_name == "pre_start":
            print("Detected Pre-Start. Simulating reaction time...")
            time.sleep(np.random.uniform(0.6, 1.2))
            self.tap(BOX_PRE_START_PLAY)
            # No extra sleep here on purpose: we immediately want to start
            # tight-polling for in_game so we anchor the timeline as
            # accurately as possible.

        elif state_name == "in_game":
            self.execute_timeline()

        elif state_name == "game_over":
            print("Detected Game Over. Simulating reaction time...")
            time.sleep(np.random.uniform(1.0, 2.0))
            self.tap(BOX_RETURN)
            self.current_runs += 1
            print(f"--- Completed Run {self.current_runs} ---")
            time.sleep(2.0)

        self._advance_state()

    # -----------------------------------------------------------------
    # Main loop
    # -----------------------------------------------------------------
    def run(self):
        print("Starting CookieBot...\n")
        print(f"State order enforced: {' -> '.join(STATE_ORDER)} -> (loop)\n")

        while True:
            if self.max_runs > 0 and self.current_runs >= self.max_runs:
                print(f"\nTarget of {self.max_runs} runs reached! Shutting down safely.")
                break

            screen = self.capture_screen()
            expected_name, matched, score = self.check_expected_state(screen)

            if matched:
                self._unknown_since = None
                self._handle_state(expected_name)
            else:
                # Track how long we've been waiting on the expected state.
                if self._unknown_since is None:
                    self._unknown_since = time.time()
                elapsed = time.time() - self._unknown_since

                if elapsed > RESYNC_TIMEOUT:
                    print(f"  [resync] '{expected_name}' not seen for {RESYNC_TIMEOUT}s+, "
                          f"running full scan to re-sync state...")
                    found_name, found_score = self.full_scan(screen)
                    if found_name != "unknown" and found_name in STATE_ORDER:
                        print(f"  [resync] recovered state '{found_name}' (score={found_score:.3f}). "
                              f"Re-aligning state machine.")
                        self.expected_index = STATE_ORDER.index(found_name)
                        self._unknown_since = None
                    else:
                        if DEBUG_DUMP_UNKNOWN:
                            fname = os.path.join(DEBUG_DIR, f"unknown_{int(time.time())}.png")
                            cv2.imwrite(fname, screen)
                            print(f"  [debug] still unknown after resync attempt, saved screen to: {fname}")
                        self._unknown_since = time.time()

            time.sleep(POLL_INTERVAL[expected_name])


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