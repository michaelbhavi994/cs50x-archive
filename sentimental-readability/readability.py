from cs50 import get_string


def main():
    # Prompt the user for text to analyze
    text = get_string("Text: ")

    letters = 0
    sentences = 0
    # Start at 1 word when text is non-empty; each space starts another word
    words = 1 if text.strip() else 0

    for char in text:
        if char.isalpha():
            letters += 1
        elif char == " ":
            words += 1
        elif char in ".!?":
            sentences += 1

    # Compute averages per 100 words and apply the Coleman-Liau formula
    L = (letters / words) * 100
    S = (sentences / words) * 100
    index = round(0.0588 * L - 0.296 * S - 15.8)

    # Clamp output to the spec's lower and upper bounds
    if index < 1:
        print("Before Grade 1")
    elif index >= 16:
        print("Grade 16+")
    else:
        print(f"Grade {index}")


if __name__ == "__main__":
    main()
