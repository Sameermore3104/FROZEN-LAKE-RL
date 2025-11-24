import os
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns


# -------------------------------------------------------
# Make folder if not exists
# -------------------------------------------------------
def make_dir(path):
    if not os.path.exists(path):
        os.makedirs(path)


# -------------------------------------------------------
# Reset env safely (works for BOTH Gym & Gymnasium)
# -------------------------------------------------------
def reset_env(env):
    result = env.reset()

    # Gymnasium → returns (state, info)
    if isinstance(result, tuple) and len(result) == 2:
        state, info = result
        return state

    # Gym (old) → returns state only
    return result


# -------------------------------------------------------
# Step env safely (works for BOTH Gym & Gymnasium)
# -------------------------------------------------------
def step_env(env, action):
    result = env.step(action)

    # Gymnasium → (next_state, reward, terminated, truncated, info)
    if len(result) == 5:
        next_state, reward, terminated, truncated, info = result
        done = terminated or truncated
        return next_state, reward, done, info

    # Gym (old) → (state, reward, done, info)
    next_state, reward, done, info = result
    return next_state, reward, done, info


# -------------------------------------------------------
# Plot Rewards
# -------------------------------------------------------
def plot_rewards(rewards, save_path):
    plt.figure(figsize=(10, 5))
    plt.plot(rewards, label="Reward per Episode")
    plt.xlabel("Episodes")
    plt.ylabel("Reward")
    plt.title("Training Rewards")
    plt.legend()
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()


# -------------------------------------------------------
# Heatmap for Q-Table
# -------------------------------------------------------
def q_heatmap(Q, save_path):
    plt.figure(figsize=(12, 6))
    sns.heatmap(Q, annot=False, cmap="viridis")
    plt.title("Q-Table Heatmap")
    plt.xlabel("Actions")
    plt.ylabel("States")
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()


# -------------------------------------------------------
# Save policy arrows
# -------------------------------------------------------
def save_policy_arrows(Q, env, save_path):
    n_states = env.observation_space.n
    n_cols = int(np.sqrt(n_states))

    arrows = np.full((n_cols, n_cols), "", dtype=object)

    action_map = {
        0: "←",
        1: "↓",
        2: "→",
        3: "↑"
    }

    for s in range(n_states):
        best_action = int(np.argmax(Q[s]))
        arrows[s // n_cols][s % n_cols] = action_map[best_action]

    import matplotlib.pyplot as plt
    plt.figure(figsize=(6, 6))
    plt.title("Optimal Policy Arrows")
    plt.axis("off")

    table = plt.table(cellText=arrows, loc="center", cellLoc="center")
    table.scale(1, 2)

    plt.savefig(save_path)
    plt.close()
