import tkinter as tk
import random

# إعدادات اللعبة
options = ["rock", "paper", "scissors"]
user_score = 0
computer_score = 0
round_number = 1

def play_round(user_choice):
    global user_score, computer_score, round_number

    if user_score == 3 or computer_score == 3:
        return

    computer_choice = random.choice(options)

    result_text = f"Round {round_number}\n"
    result_text += f"You chose: {user_choice}\n"
    result_text += f"Computer chose: {computer_choice}\n\n"

    if user_choice == computer_choice:
        result_text += "Result: Tie"
    elif (
        (user_choice == "rock" and computer_choice == "scissors") or
        (user_choice == "paper" and computer_choice == "rock") or
        (user_choice == "scissors" and computer_choice == "paper")
    ):
        user_score += 1
        result_text += "Result: You win this round"
    else:
        computer_score += 1
        result_text += "Result: Computer wins this round"

    round_number += 1
    update_ui(result_text)

def update_ui(message):
    result_label.config(text=message)
    score_label.config(
        text=f"Score: You {user_score} | Computer {computer_score}"
    )

    if user_score == 3:
        result_label.config(text="You are the CHAMPION")
        disable_buttons()
    elif computer_score == 3:
        result_label.config(text="Computer wins the game")
        disable_buttons()

def disable_buttons():
    rock_btn.config(state="disabled")
    paper_btn.config(state="disabled")
    scissors_btn.config(state="disabled")

# إنشاء النافذة
root = tk.Tk()
root.title("Rock Paper Scissors - Desktop")
root.geometry("400x350")
root.resizable(False, False)

# العنوان
title_label = tk.Label(
    root,
    text="Rock Paper Scissors\nBest of 3",
    font=("Arial", 16, "bold")
)
title_label.pack(pady=10)

# السكور
score_label = tk.Label(
    root,
    text="Score: You 0 | Computer 0",
    font=("Arial", 12)
)
score_label.pack(pady=5)

# النتيجة
result_label = tk.Label(
    root,
    text="Choose your move",
    font=("Arial", 11),
    justify="center"
)
result_label.pack(pady=10)

# الأزرار
button_frame = tk.Frame(root)
button_frame.pack(pady=20)

rock_btn = tk.Button(
    button_frame,
    text="Rock",
    width=10,
    command=lambda: play_round("rock")
)
rock_btn.grid(row=0, column=0, padx=5)

paper_btn = tk.Button(
    button_frame,
    text="Paper",
    width=10,
    command=lambda: play_round("paper")
)
paper_btn.grid(row=0, column=1, padx=5)

scissors_btn = tk.Button(
    button_frame,
    text="Scissors",
    width=10,
    command=lambda: play_round("scissors")
)
scissors_btn.grid(row=0, column=2, padx=5)

# تشغيل التطبيق
root.mainloop()
