from app.graph import debales_agent


def run_chatbot():
    print("\nDebales AI Assistant")
    print("Type 'exit' to stop.\n")

    while True:
        question = input("You: ").strip()

        if question.lower() in ["exit", "quit", "bye"]:
            print("Assistant: Goodbye!")
            break

        if not question:
            print("Assistant: Please enter a valid question.")
            continue

        initial_state = {
            "question": question,
            "route": "",
            "rag_context": "",
            "serp_context": "",
            "rag_sources": [],
            "rag_has_context": False,
            "serp_has_context": False,
            "final_answer": "",
        }

        try:
            result = debales_agent.invoke(initial_state)

            print("\nAssistant:")
            print(result["final_answer"])
            
        except Exception as error:
            print(f"Assistant: Something went wrong: {error}")


if __name__ == "__main__":
    run_chatbot()
