import argparse
import os
import sys
from kinic_py import KinicMemories

def chat_loop(memories, memory_id):
    """Simple chat loop for RAG interaction"""
    print(f"\n--- Chatting with PDF Memory ({memory_id}) ---")
    print("Type 'exit' to quit.\n")

    while True:
        try:
            query = input("You: ")
            if query.lower() in ['exit', 'quit']:
                break
            
            # Use 'ask_ai' which performs RAG: Search -> Prompt -> LLM (Mock/Real)
            # Ensure 'top_k' is passed if supported by the wrapper, or let defaults handle it.
            # Python wrapper signature: ask_ai(ic, identity, memory_id, query, top_k=None, language=None)
            # The KinicMemories class might abstract this. Let's check the class usage or use direct wrapper if needed.
            # Using the class method:
            
            # Note: The current Python wrapper for 'ask_ai' returns a result object or tuple.
            # Let's assume standard usage.
            # Correctly handle tuple return (prompt, response)
            prompt, response = memories.ask_ai(memory_id=memory_id, query=query, top_k=3)
            
            print(f"AI: {response}\n")
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}")

def main():
    parser = argparse.ArgumentParser(description="Chat with your PDF using Kinic Memory")
    parser.add_argument("--pdf", required=True, help="Path to PDF file")
    parser.add_argument("--create-new", action="store_true", help="Create a new memory canister for this PDF")
    parser.add_argument("--memory-id", help="Existing memory ID to use")
    parser.add_argument("--identity", default="kinic_test", help="dfx identity to use")
    parser.add_argument("--ic", action="store_true", help="Use Mainnet")

    args = parser.parse_args()

    memories = KinicMemories(ic=args.ic, identity=args.identity)

    memory_id = args.memory_id

    if args.create_new:
        print("Creating new memory canister...")
        memory_id = memories.create(name="PDF Chat", description=f"Memory for {os.path.basename(args.pdf)}")
        print(f"Created memory: {memory_id}")

    if not memory_id:
        print("Error: You must provide --memory-id or --create-new")
        sys.exit(1)

    # Insert PDF if requested (or just assume we want to chat with it)
    # Ideally checking if it's already indexed is hard without state, so we just insert if path provided.
    if args.pdf:
        print(f"Indexing PDF: {args.pdf}...")
        # Note: insert_pdf_file is the method.
        # It handles conversion to markdown and embedding.
        count = memories.insert_pdf_file(memory_id=memory_id, tag=os.path.basename(args.pdf), path=args.pdf)
        print(f"Indexed {count} text chunks from PDF.")

    chat_loop(memories, memory_id)

if __name__ == "__main__":
    main()
