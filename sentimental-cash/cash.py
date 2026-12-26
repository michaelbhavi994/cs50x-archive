from cs50 import get_float


def main():
    # Prompt until the user enters a non-negative dollar amount
    while True:
        dollars = get_float("Change owed: ")
        if dollars >= 0:
            break

    # Convert dollars to cents and round to avoid binary float drift (e.g., 4.2)
    cents = round(dollars * 100)

    # Greedily count the fewest coins needed (quarters, dimes, nickels, pennies)
    coins = 0
    for coin in (25, 10, 5, 1):
        coins += cents // coin
        cents %= coin

    # Print only the final coin count on the last line
    print(coins)


if __name__ == "__main__":
    main()
