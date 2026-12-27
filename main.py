from config import APP_CONFIG, display_configuration
import chat
import history
import knowledge


def show_menu():
    print("=" * 45)
    print(f"  {APP_CONFIG['app_name']}")
    print("=" * 45)
    print("  1. Ask a question")
    print("  2. Summarize a document")
    print("  3. View conversation history")
    print("  4. View application configuration")
    print("  5. View unique questions")
    print("  6. Exit")
    print("=" * 45)


def handle_summarize_menu():
    docs = knowledge.list_available_documents(APP_CONFIG["knowledge_folder"])
    if not docs:
        print("\n[Error] No supported documents found in the knowledge_base folder.\n")
        return

    print("\nAvailable documents:")
    for idx, (filename, word_count) in enumerate(docs, start=1):
        print(f"  {idx}. {filename} ({word_count} words)")

    choice = chat.clean_prompt(
        input("\nEnter document number or filename (or 'cancel' to go back): ")
    )

    if not choice or choice.lower() == "cancel":
        print("Cancelled.\n")
        return

    if choice.isdigit():
        doc_index = int(choice) - 1
        if 0 <= doc_index < len(docs):
            filename = docs[doc_index][0]
        else:
            print("[Error] Invalid document number selected.\n")
            return
    else:
        filename = choice

    result = knowledge.summarize_document(filename, APP_CONFIG["knowledge_folder"])

    if result["status"] == "success":
        print(f"\n{result['answer']}")
        print(f"[Source: {result['source']} | Estimated Tokens: {result['tokens_used']}]\n")
    else:
        print(f"\n[Error] {result['answer']}\n")


def main():
    print(f"\nWelcome, {APP_CONFIG['user_name']}!")
    print(f"Loaded local knowledge base from: '{APP_CONFIG['knowledge_folder']}/'\n")

    while True:
        show_menu()
        raw_choice = input("Select an option (1-6): ").strip()

        if not raw_choice:
            print("\n[Error] Selection cannot be blank. Please enter a number from 1 to 6.\n")
            continue

        try:
            task = int(raw_choice)
        except ValueError:
            print(f"\n[Error] '{raw_choice}' is not a valid number. Please enter 1 to 6.\n")
            continue

        if task == 1:
            chat.new_chat(history.convo_history)
        elif task == 2:
            handle_summarize_menu()
        elif task == 3:
            history.display_chat_history(history.convo_history)
        elif task == 4:
            display_configuration(APP_CONFIG)
        elif task == 5:
            history.display_unique_questions(history.convo_history)
        elif task == 6:
            history.save_conversation(history.convo_history)
            print("\nConversation saved. Goodbye!\n")
            break
        else:
            print("\n[Error] Invalid option. Please choose a number between 1 and 6.\n")


if __name__ == "__main__":
    main()
