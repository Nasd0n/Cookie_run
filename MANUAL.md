# Cookie Run Classic Bot — User Manual

A step-by-step setup guide for `cookie_bot.py`.

---

## Table of Contents
1. [Install Python and Libraries](#1-install-python-and-libraries)
2. [Enable ADB in MuMu Player](#2-enable-adb-in-mumu-player)
3. [Get Your Button Coordinates](#3-get-your-button-coordinates)
4. [Capture Your Template Images](#4-capture-your-template-images)
5. [Record Your Gameplay Timeline](#5-record-your-gameplay-timeline)
6. [Edit the Script Configuration](#6-edit-the-script-configuration)
7. [Running the Bot](#7-running-the-bot)
8. [Stopping the Bot](#8-stopping-the-bot)
9. [Troubleshooting](#9-troubleshooting)

---

## 1. Install Python and Libraries

Make sure you have Python installed. Then open a Command Prompt and run:

```
pip install pure-python-adb opencv-python numpy
```

---

## 2. Enable ADB in MuMu Player

The bot talks to your emulator through ADB (Android Debug Bridge).

1. Open **MuMu Player**.
2. Click the **Settings** gear icon on the side toolbar.
3. Go to **General Settings** -> Find **ADB Debugging** and enable it.
4. Note the ADB port shown (usually `7555` for MuMu Player).
5. Open a **Command Prompt** on your PC and run:
   ```
   adb connect 127.0.0.1:7555
   ```
6. Then verify it is connected by running:
   ```
   adb devices
   ```
   You should see your emulator listed.

> **Note:** If MuMu Player uses a different port, change `7555` to your port number in the command above AND update the `port=5037` value inside `cookie_bot.py` to match.

---

## 3. Get Your Button Coordinates

The script needs to know where each button is on YOUR screen. These values will be different depending on your emulator window size.

### Step-by-Step: Enable Pointer Location

1. Inside MuMu Player, open **Settings** (the Android settings app).
2. Scroll to the bottom -> Tap **About tablet**.
3. Tap **Build number** 7 times rapidly until you see "You are now a developer!"
4. Go back to Settings -> Tap **Developer options**.
5. Scroll down to the **Input** section -> Turn on **Pointer location**.
6. A bar will appear at the top of your screen showing live X and Y coordinates.

### Coordinates You Need to Record

For each button listed below, touch and hold it inside the emulator.
Note the X and Y values shown at the top of the screen.

You need FOUR values per button (top-left and bottom-right corners of the button):
- Touch the TOP-LEFT corner of the button -> write down X_min, Y_min
- Touch the BOTTOM-RIGHT corner of the button -> write down X_max, Y_max

| Variable in Script    | What to Measure                                  |
|-----------------------|--------------------------------------------------|
| BOX_JUMP              | The Jump button during gameplay                  |
| BOX_SLIDE             | The Slide button during gameplay                 |
| BOX_LOBBY_PLAY        | The green Play! button on the main lobby         |
| BOX_PRE_START_PLAY    | The green Play! button on the boosts screen      |
| BOX_RETURN            | The button that returns you to lobby after a run |

Once done, turn Pointer location OFF so the bar disappears.

---

## 4. Capture Your Template Images

The bot uses small screenshot crops to identify which screen it is currently on.

### Images to Create (save all inside the templates/ folder)

| Filename              | What to Crop                                                                  |
|-----------------------|-------------------------------------------------------------------------------|
| lobby_indicator.png   | Already exists! Verify it shows something unique to the lobby screen.         |
| pre_start.png         | Crop the "Buy Upgrades!" text from the boosts screen.                         |
| in_game.png           | Crop the Pause button (top-right during a run) or the score counter UI.       |
| game_over.png         | Crop the score text or the OK/continue button on the results screen.          |

### Tips for Good Templates
- Keep crops small (roughly 80x80 to 150x150 pixels).
- Avoid cropping areas with animations (moving characters, flashing lights).
- Pick areas with unique, high-contrast text or icons that ONLY appear on that one screen.

---

## 5. Record Your Gameplay Timeline

The timeline tells the bot exactly when to jump or slide, measured in seconds from game start.

### How to Record

1. Use OBS Studio (free) or your screen recorder to record a manual run.
2. Open the recording in a video editor (DaVinci Resolve is free) or VLC.
3. Find the exact frame where the in-game UI first appears (your 0.00 second mark).
4. Scrub forward frame-by-frame and note the timestamp of every Jump and Slide.

### Timeline Format

Edit the GAMEPLAY_TIMELINE list at the top of cookie_bot.py:

```python
GAMEPLAY_TIMELINE = [
    (1, "jump"),           # Jump at 1.25 seconds
    (3, "slide", 800),     # Hold slide for 800ms starting at 3.40 seconds
    (4.1, "double_jump"),    # Double jump at 5.10 seconds
    (5, "jump"),           # Jump at 7.05 seconds
]
```

Action types:
- "jump"         -> (time, "jump")                  -> A single quick tap
- "double_jump"  -> (time, "double_jump")            -> Two taps with ~150ms gap
- "slide"        -> (time, "slide", duration_ms)     -> Hold slide for duration_ms milliseconds

---

## 6. Edit the Script Configuration

Open cookie_bot.py in any text editor and update the values at the very top of the file:

```python
BOX_JUMP           = (100, 800, 300, 1000)   # <- Replace with your values
BOX_SLIDE          = (1600, 800, 1800, 1000) # <- Replace with your values
BOX_LOBBY_PLAY     = (1500, 850, 1800, 1000) # <- Replace with your values
BOX_PRE_START_PLAY = (1500, 850, 1800, 1000) # <- Replace with your values
BOX_RETURN         = (800, 900, 1100, 1000)  # <- Replace with your values
```

Also check the template paths match your file names:
```python
TEMPLATE_LOBBY      = "templates/lobby_indicator.png"
TEMPLATE_PRE_START  = "templates/pre_start.png"
TEMPLATE_IN_GAME    = "templates/in_game.png"
TEMPLATE_GAME_OVER  = "templates/game_over.png"
```

---

## 7. Running the Bot

1. Make sure MuMu Player is open and Cookie Run Classic is on the main lobby screen.
2. Open a Command Prompt inside D:\Games\Cookie_run\
   (Hold Shift + right-click inside the folder -> "Open PowerShell window here")
3. Type this command and press Enter:
   ```
   python cookie_bot.py
   ```
4. The script will ask:
   ```
   How many runs do you want to complete? (Enter 0 for infinite):
   ```
   Type a number (e.g. 5) and press Enter. Type 0 to run forever.

5. The bot will take over from there. You can leave it running in the background!

---

## 8. Stopping the Bot

Click on the terminal window, then press:

    Ctrl + C

The bot will immediately stop and print: "Bot stopped by user."

---

## 9. Troubleshooting

| Problem                          | Solution                                                                          |
|----------------------------------|-----------------------------------------------------------------------------------|
| No ADB devices connected         | Run `adb connect 127.0.0.1:7555` first. Check your MuMu ADB port.                |
| Bot is stuck on unknown state    | Re-crop your template images. Lower CONFIDENCE_THRESHOLD from 0.8 to 0.75.       |
| Bot clicks in the wrong place    | Re-calibrate your bounding boxes using the Pointer Location tool.                 |
| Jumps are too early or too late  | Adjust latency_offset in execute_timeline(). Increase if late, decrease if early. |
| ModuleNotFoundError              | Run `pip install pure-python-adb opencv-python numpy` again.                      |
