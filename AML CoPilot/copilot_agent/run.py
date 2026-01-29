import asyncio
import os
from datetime import datetime
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.messages import HumanMessage
from .master.master_agent_service import create_master_agent

# --- Simple Logger Class ---
class SessionLogger:
    def __init__(self):
        # 1. Ensure the logs directory exists
        if not os.path.exists("logs"):
            os.makedirs("logs")
        
        # 2. Create a unique filename with a timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        self.filepath = f"logs/investigation_{timestamp}.txt"
        
        print(f"📝 Logging this session to: {self.filepath}")
        self.log_to_file(f"--- AML COPILOT SESSION STARTED: {timestamp} ---\n")

    def log(self, message: str):
        """Prints to terminal AND writes to file."""
        print(message)
        self.log_to_file(message)

    def log_to_file(self, message: str):
        """Writes to file only (helper)."""
        try:
            with open(self.filepath, "a", encoding="utf-8") as f:
                f.write(message + "\n")
        except Exception as e:
            print(f"[Logger Error]: {e}")

# ---------------------------

def main():
    """
    Main function to run the AML Copilot (Master Agent) in a loop.
    """
    # Initialize Logger
    logger = SessionLogger()
    
    logger.log("Initializing Master Reasoning Agent...")
    
    # 1. Create the master agent executor
    try:
        agent_executor = create_master_agent()
    except Exception as e:
        logger.log(f"\n--- FATAL ERROR ---")
        logger.log(f"Could not initialize agent: {e}")
        logger.log("Please ensure your GOOGLE_API_KEY is set in the .env file.")
        logger.log("---------------------\n")
        return

    # 2. Initialize the chat history
    chat_history = ChatMessageHistory()

    logger.log("\n-----------------------------------------")
    logger.log(" AML Master Agent is online. (Type 'exit' to quit)")
    logger.log("-----------------------------------------")

    while True:
        try:
            # 3. Get user input
            # We use standard input() for the terminal, then log the result to file
            user_input = input("\n[Analyst]: ")
            
            # Log what the user just typed to the file
            logger.log_to_file(f"\n[Analyst]: {user_input}")

            if user_input.lower() in ["exit", "quit"]:
                logger.log("\nMaster Agent signing off. Goodbye.")
                break

            # 4. Invoke the agent
            logger.log("\n[Master Agent is thinking...]")
            
            response = agent_executor.invoke(
                {
                    "messages": chat_history.messages + [HumanMessage(content=user_input)],
                }
            )

            # 5. Extract final response
            final_ai_message = response["messages"][-1]
            
            # 6. Print and Log the agent's answer
            logger.log("\n[AML-Copilot]:")
            logger.log(final_ai_message.content)

            # 7. Update the chat history
            chat_history.add_user_message(HumanMessage(content=user_input))
            chat_history.add_ai_message(final_ai_message)

        except Exception as e:
            logger.log(f"\nAn error occurred: {e}")
            logger.log("Restarting chat loop...")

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