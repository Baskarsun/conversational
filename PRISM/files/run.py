import asyncio
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.messages import HumanMessage
from master.master_agent_service import create_master_agent

def main():
    """
    Main function to run the AML Copilot (Master Agent) in a loop.
    """
    print("Initializing Master Reasoning Agent...")
    
    # 1. Create the master agent executor
    try:
        agent_executor = create_master_agent()
    except Exception as e:
        print(f"\n--- FATAL ERROR ---")
        print(f"Could not initialize agent: {e}")
        print("Please ensure your GOOGLE_API_KEY is set in the .env file.")
        print("---------------------\n")
        return

    # 2. Initialize the chat history
    chat_history = ChatMessageHistory()

    print("\n-----------------------------------------")
    print(" AML Master Agent is online. (Type 'exit' to quit)")
    print("-----------------------------------------")

    while True:
        try:
            # 3. Get user input
            user_input = input("\n[Analyst]: ")

            if user_input.lower() in ["exit", "quit"]:
                print("\nMaster Agent signing off. Goodbye.")
                break

            # --- THIS IS THE CRITICAL FIX ---
            
            # 4. Add the new user message to the history FIRST
            chat_history.add_user_message(HumanMessage(content=user_input))
            
            print("\n[Master Agent is thinking...]")
            
            # 5. Invoke the agent with the 'messages' key
            # The agent expects the *entire* history, including the new question
            response = agent_executor.invoke(
                {
                    "messages": chat_history.messages,
                }
            )
            
            # 6. The agent graph returns the *entire final state*
            # The final answer is the last message in the 'messages' list
            final_ai_message = response["messages"][-1]
            
            print("\n[AML-Copilot]:")
            print(final_ai_message.content)

            # 7. Add the AI's response to history
            chat_history.add_ai_message(final_ai_message)
            # --------------------------------

        except Exception as e:
            print(f"\nAn error occurred: {e}")
            print("Restarting chat loop...")

def run():
    """
    Entry point for the console script.
    """
    try:
        main()
    except KeyboardInterrupt:
        print("\nMaster Agent shutting down.")

if __name__ == "__main__":
    run()