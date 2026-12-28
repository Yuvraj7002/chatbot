"""Simple rule-based chatbot demonstrating functions, if-elif logic, loops, and I/O."""


def normalize_input(text: str) -> str:
    """Normalize user input for consistent rule matching."""
    return text.strip().lower().rstrip("?!.")


def get_response(user_input: str) -> str:
    """Return a predefined reply based on rule-based if-elif matching."""
    cleaned = normalize_input(user_input)

    if not cleaned:
        return "Please type something so we can chat."
    elif cleaned in ("hello", "hi", "hey"):
        return "Hi!"
    elif cleaned in ("how are you", "how are you doing"):
        return "I am fine, thanks!"
    elif cleaned in ("thanks", "thank you"):
        return "You're welcome!"
    elif cleaned == "help":
        return "Try saying 'hello', 'how are you', 'thanks', or 'bye'."
    elif cleaned in ("bye", "goodbye", "exit", "quit"):
        return "Goodbye!"
    else:
        return "Sorry, I didn't understand that. Type 'help' to see what I understand."


def is_exit_command(user_input: str) -> bool:
    """Check whether the user wants to end the conversation."""
    return normalize_input(user_input) in ("bye", "goodbye", "exit", "quit")


def run_chatbot() -> None:
    """Run the interactive chatbot input-output loop."""
    print("Chatbot: Hi! Type 'hello', 'how are you', or 'bye' to exit.")

    while True:
        try:
            user_input = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print("\nChatbot: Goodbye!")
            break

        reply = get_response(user_input)
        print(f"Chatbot: {reply}")

        if is_exit_command(user_input):
            break


if __name__ == "__main__":
    run_chatbot()
