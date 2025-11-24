print("\n=== Reward & Feedback System (Final Correct Version) ===")

# Function to safely take numeric input between 0 and 1
def get_input(prompt):
    while True:
        try:
            value = float(input(prompt))
            if 0 <= value <= 1:
                return value
            else:
                print("❌ Error: Please enter a value between 0 and 1 only.\n")
        except:
            print("❌ Invalid input! Please enter a numeric value.\n")

# Get inputs from user
accuracy = get_input("Enter model accuracy (0–1): ")
improvement = get_input("Enter model improvement rate (0–1): ")

# Reward calculation (Weighted Formula)
reward = (accuracy * 70) + (improvement * 30)

# Feedback logic based on accuracy
if accuracy > 0.85:
    feedback = "Outstanding accuracy! Model is performing exceptionally well."
elif accuracy > 0.65:
    feedback = "Good accuracy. The model is stable and reliable."
elif accuracy > 0.40:
    feedback = "Model accuracy is moderate. Needs improvement."
else:
    feedback = "Low accuracy. Model requires retraining."

# Feedback logic based on improvement rate
if improvement > 0.60:
    feedback += " Rapid improvement detected."
elif improvement > 0.30:
    feedback += " Moderate improvement."
else:
    feedback += " Improvement is slow."

# Display final results
print("\n-----------------------------------------------")
print(f"Final Reward Score: {reward:.2f} / 100")
print(f"Feedback: {feedback}")
print("-----------------------------------------------")
