import numpy as np

# Load Q-table
q_table = np.load("frozenlake_qtable.npy")  # change file name if 8x8

ACTION_NAMES = ["LEFT", "DOWN", "RIGHT", "UP"]

def display_q_table(q_table):
    print("="*60)
    print(f"{'State':<6} | {'LEFT':^8} | {'DOWN':^8} | {'RIGHT':^8} | {'UP':^8} | Best Action")
    print("="*60)
    for state, q_values in enumerate(q_table):
        best_action_idx = np.argmax(q_values)
        best_action = ACTION_NAMES[best_action_idx]
        q_str = " | ".join(f"{v:^8.2f}" for v in q_values)
        print(f"{state:<6} | {q_str} | {best_action}")
    print("="*60)

display_q_table(q_table)
