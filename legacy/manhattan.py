# -*- coding: utf-8 -*-
"""
Created on Thu Dec 12 10:39:23 2024

@author: ntang
"""

def move_to_manhattan_simple(p_goal) -> None:
    print("In move_to_manhattan")
    global real_pos_x_y_cm  # Current position (global variable)
    
    delta_p = p_goal - real_pos_x_y_cm
    print(f"Target position: {p_goal}, current position: {real_pos_x_y_cm}. Delta: {delta_p}")
    
    # mouvements en Y en premier
    if delta_p[1] > 0:  # Move up
        change_direction(0)  # Align to 0° (facing upwards)
        move_forward(delta_p[1])  # Move up
        print(delta_p[1])
    elif delta_p[1] < 0:  # Move down
        change_direction(-180)  # Align to -180° (facing downwards)
        move_forward(abs(delta_p[1]))  # Move down (absolute value)
        print(delta_p[1])
    # mouvements en x en second
    if delta_p[0] < 0:  # Move right
        change_direction(90)  # Align to 90° (facing right)
        move_forward(delta_p[0])  # Move right
        print(delta_p[0])
    elif delta_p[0] > 0:  # Move left
        change_direction(-90)  # Align to -90° (facing left)
        move_forward(abs(delta_p[0]))  # Move left (absolute value)
        print(delta_p[0])
    
    # Update the current position after moving
    ideal_pos_x_y_cm = p_goal
    print(f"Movement complete. New position: {real_pos_x_y_cm}")

move_to_manhattan_simple((0, 125))
