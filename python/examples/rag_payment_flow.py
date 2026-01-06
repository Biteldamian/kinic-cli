import argparse
import time
from kinic_py import KinicMemories

# Mock Payment System
def process_payment(amount, currency, recipient):
    print(f"\n$$$ INITIATING PAYMENT $$$")
    print(f"Sending {amount} {currency} to {recipient}...")
    time.sleep(1)
    print(f"$$$ PAYMENT SUCCESSFUL $$$\n")

def extract_payment_intent(response_text):
    """
    Very naive parser to extract action from LLM response.
    In real world, you'd use structured outputs (JSON) from the LLM.
    """
    import re
    # Patterns like: "PAY 50 USD TO Alice"
    match = re.search(r"PAY\s+(\d+)\s+([A-Z]+)\s+TO\s+(\w+)", response_text, re.IGNORECASE)
    if match:
        return {
            "amount": int(match.group(1)),
            "currency": match.group(2).upper(),
            "recipient": match.group(3)
        }
    return None

def main():
    parser = argparse.ArgumentParser(description="RAG Driven Payment Agent")
    parser.add_argument("--memory-id", required=False, help="Memory ID containing payment rules/invoices")
    parser.add_argument("--create-new", action="store_true", help="Create a new memory for demo purposes")
    parser.add_argument("--instruction", required=True, help="User instruction (e.g. 'Pay the invoice for project X')")
    parser.add_argument("--identity", default="kinic_test")
    parser.add_argument("--ic", action="store_true")

    args = parser.parse_args()
    memories = KinicMemories(ic=args.ic, identity=args.identity)
    
    memory_id = args.memory_id
    if args.create_new:
         memory_id = memories.create("Payment Demo", "RAG Payment Flow Memory")
         print(f"Created new memory: {memory_id}")
         # Insert dummy invoice for demo
         dummy_invoice = "INVOICE #1024\nFROM: Project X Ltd.\nTO: User\nFOR: Consulting Services\nAMOUNT: 500 USD\nDUE: Immediately\nPAYMENT DETAILS: Pay to Project X Ltd."
         memories.insert_markdown(memory_id, "invoice_1024", dummy_invoice)
         print(f"Inserted dummy invoice to {memory_id}")
         
    if not memory_id:
        print("Error: Must provide --memory-id or --create-new")
        return

    # 1. Search Memory for context
    print(f"Agent received instruction: '{args.instruction}'")
    print("Retrieving context from memory...")
    
    # We ask the AI to formulate a decision based on memory
    # We prepend a system prompt trick to the query to guide the 'ask_ai' output
    # Since ask_ai is (Search + LLM), the query drives the search.
    # But usually 'ask_ai' takes the search results and feeds them to LLM with the query.
    
    # We might need to inject the "Action" requirement into the query effectively
    rag_query = f"""
    Context: Analyze available invoices or contracts relevant to: "{args.instruction}".
    Task: precise payment details.
    Output Format: If a valid payment obligation is found, output exactly "PAY <AMOUNT> <CURRENCY> TO <RECIPIENT>". Otherwise output "NO PAYMENT FOUND".
    """
    
    print("Thinking...")
    # Fix: ask_ai returns tuple (prompt, response)
    prompt, response = memories.ask_ai(memory_id=memory_id, query=rag_query)
    
    print(f"\nAgent Thought Process:\n{response}\n")

    # 2. Act on Decision
    action = extract_payment_intent(response)
    if action:
        print(f"Action Detected: {action}")
        confirm = input("Execute this payment? (y/n): ")
        if confirm.lower() == 'y':
            process_payment(action['amount'], action['currency'], action['recipient'])
        else:
            print("Payment cancelled by user.")
    else:
        print("No executable payment action detected.")

if __name__ == "__main__":
    main()
