import random


def play_game():
    choices = ("rock", "paper", "scissors")
    winning_moves = {
        "rock": "scissors",
        "paper": "rock",
        "scissors": "paper",
    }

    while True:
        player = input("Choose rock, paper, or scissors (or quit): ").strip().lower()

        if player == "quit":
            print("Thanks for playing!")
            break
        if player not in choices:
            print("Please enter rock, paper, or scissors.")
            continue

        opponent = random.choice(choices)
        print("Your opponent chose", opponent + ".")

        if player == opponent:
            print("It's a tie!")
        elif winning_moves[player] == opponent:
            print("You win!")
        else:
            print("You lose!")


if __name__ == "__main__":
    play_game()
