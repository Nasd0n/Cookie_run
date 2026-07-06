def adjust_timestamps(input_list, buffer_seconds):
    """
    Takes a list of recorded actions and subtracts/adds a buffer to the timestamps.
    """
    adjusted_list = []
    
    for item in input_list:
        # Check if it's a "slide" tuple (length 3) or a "jump" tuple (length 2)
        if len(item) == 3:
            original_time, action, duration = item
            # Subtract the buffer from the timestamp, ensuring it doesn't drop below 0
            new_time = max(0.0, original_time - buffer_seconds)
            # Rebuild the slide tuple with the new time (keeping duration the same)
            adjusted_list.append((round(new_time, 2), action, duration))
            
        elif len(item) == 2:
            original_time, action = item
            new_time = max(0.0, original_time - buffer_seconds)
            # Rebuild the jump tuple
            adjusted_list.append((round(new_time, 2), action))
            
    return adjusted_list

# --- 1. PASTE YOUR PREVIOUS OUTPUT LIST HERE ---
previous_output = [(11.38, 'jump'), (11.99, 'jump'), (12.61, 'jump'), (13.22, 'jump'), (14.3, 'jump'), (15.67, 'jump'), (16.77, 'jump'), (18.01, 'jump'), (18.27, 'jump'), (19.66, 'jump'), (19.89, 'jump'), (21.45, 'slide', 568), (22.73, 'slide', 633), (24.01, 'slide', 887), (25.89, 'jump'), (26.8, 'jump'), (27.83, 'jump'), (28.46, 'jump'), (28.97, 'jump'), (29.62, 'jump'), (30.08, 'jump'), (30.77, 'jump'), (33.21, 'slide', 767), (34.97, 'jump'), (35.65, 'jump'), (36.89, 'jump'), (37.17, 'jump'), (38.36, 'jump'), (38.95, 'jump'), (39.53, 'jump'), (40.16, 'jump'), (40.8, 'jump'), (41.29, 'jump'), (42.03, 'jump'), (42.21, 'jump'), (42.95, 'jump'), (43.34, 'jump'), (44.45, 'jump'), (44.65, 'jump'), (45.42, 'jump'), (47.15, 'jump'), (48.13, 'jump'), (49.03, 'jump'), (49.36, 'jump'), (52.21, 'slide', 1975), (54.66, 'slide', 1495), (56.41, 'jump'), (57.05, 'jump'), (57.21, 'jump'), (58.43, 'jump'), (58.63, 'jump'), (59.38, 'jump'), (60.86, 'jump'), (61.1, 'jump'), (61.84, 'jump'), (62.02, 'jump'), (62.77, 'jump'), (62.95, 'jump'), (63.77, 'jump'), (64.41, 'jump'), (65.74, 'slide', 639), (67.93, 'jump'), (69.03, 'jump'), (70.25, 'jump'), (70.53, 'jump'), (71.55, 'jump'), (71.84, 'jump'), (73.08, 'jump'), (73.74, 'jump'), (74.34, 'jump'), (74.97, 'jump'), (75.58, 'jump'), (75.91, 'jump'), (76.64, 'jump'), (76.81, 'jump'), (77.52, 'jump'), (78.11, 'jump'), (78.65, 'jump'), (79.23, 'jump'), (79.76, 'jump'), (80.89, 'jump'), (81.78, 'jump'), (82.62, 'slide', 480), (83.9, 'jump'), (84.18, 'jump'), (85.14, 'jump'), (85.87, 'jump'), (86.18, 'jump'), (87.01, 'jump'), (87.77, 'jump'), (88.56, 'jump'), (89.19, 'jump'), (89.97, 'slide', 711), (91.33, 'jump'), (91.57, 'jump'), (92.43, 'jump'), (93.33, 'jump'), (94.61, 'slide', 375), (95.71, 'jump'), (97.02, 'jump'), (97.66, 'jump'), (98.51, 'slide', 776), (99.6, 'jump'), (100.13, 'slide', 639), (101.08, 'jump'), (101.49, 'jump'), (102.68, 'slide', 416), (104.61, 'jump'), (105.03, 'jump'), (106.14, 'slide', 774), (107.27, 'jump'), (107.98, 'jump'), (108.23, 'jump'), (109.14, 'jump')]

# --- 2. DEFINE YOUR BUFFER TIME (in seconds) ---
# This amount will be subtracted from every timestamp
BUFFER_TIME = 8.37 

# --- 3. PROCESS AND PRINT ---
new_output = adjust_timestamps(previous_output, BUFFER_TIME)

print("Original List:")
print(previous_output)
print("\nAdjusted List (with buffer applied):")
print(new_output)