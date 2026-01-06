#!/usr/bin/env python3
"""
Kinic SDK Comprehensive Demo
----------------------------
This script demonstrates the full power of the Kinic Python SDK:
1. Creating a new memory canister.
2. Checking wallet balance.
3. Batch ingesting files from a directory using `FileIngester`.
4. Performing Semantic Search.
5. Simple RAG (Retrieval Augmented Generation) using `RagClient`.

Prerequisites:
- A dfx identity with cycles/tokens (e.g., 'kinic_test').
- A directory of text/markdown files to ingest (optional, defaults to './rust').
"""

import sys
import os
import argparse
from kinic_py import KinicMemories, FileIngester, RagClient

def box_print(msg):
    print(f"\n{'-'*60}\n{msg}\n{'-'*60}")

def main():
    parser = argparse.ArgumentParser(description="Kinic SDK Full Demo")
    parser.add_argument("--identity", default="kinic_test", help="DFX Identity to use")
    parser.add_argument("--dir", default="../../rust", help="Directory to ingest (default: ../../rust)")
    parser.add_argument("--existing-memory", help="Skip creation and use existing ID")
    parser.add_argument("--ic", action="store_true", help="Use Mainnet")
    args = parser.parse_args()

    # 1. Initialize SDK
    print(f"Initializing SDK with identity: '{args.identity}'...")
    memories = KinicMemories(ic=args.ic, identity=args.identity)

    # 2. Check Balance
    try:
        tokens, cycles = memories.balance()
        print(f"💰 Wallet Balance: {tokens} Tokens | {cycles:.2f}T Cycles")
    except Exception as e:
        print(f"⚠️  Could not fetch balance: {e}")

    # 3. Create or Select Memory
    memory_id = args.existing_memory
    if not memory_id:
        box_print("🚀 Creating New Memory Canister")
        try:
            # You can customize naming here
            name = "Kinic Demo Memory"
            desc = "Created via Python SDK Full Demo"
            print(f"Deploying '{name}'...")
            memory_id = memories.create(name, desc)
            print(f"✅ Successfully created memory: {memory_id}")
        except Exception as e:
            print(f"❌ Creation failed: {e}")
            sys.exit(1)
    else:
        print(f"ℹ️  Using existing memory: {memory_id}")

    # 4. Ingest Data
    if args.dir and os.path.isdir(args.dir):
        box_print(f"📂 Batch Ingestion from '{args.dir}'")
        ingester = FileIngester(memories)
        
        # Ingest .rs files as an example (since this is a Rust project root)
        # You can add .md, .txt, .py etc.
        extensions = ['rs', 'md', 'toml'] 
        print(f"Scanning for {extensions} files...")
        
        count = ingester.ingest_directory(
            memory_id=memory_id,
            directory=args.dir,
            extensions=extensions,
            recursive=True
        )
        print(f"✅ Ingested {count} chunks into memory.")
    else:
        print(f"⚠️  Directory '{args.dir}' not found. Skipping ingestion.")

    # 5. Semantic Search
    box_print("🔍 Semantic Search Demo")
    query = "How do I create a memory?"
    print(f"Query: '{query}'")
    
    results = memories.search(memory_id, query)
    if results:
        top_score, top_text = results[0]
        print(f"🏆 Top Match ({top_score:.4f}):\n{top_text[:200]}...")
    else:
        print("No results found.")

    # 6. RAG (Augmented Query)
    box_print("🤖 RAG Demo (RagClient)")
    rag = RagClient(memories)
    
    # We construct a prompt using context from the memory
    rag_query = "Summarize the key structs in the code"
    print(f"Drafting RAG prompt for: '{rag_query}'")
    
    prompt = rag.query_with_context(
        memory_id=memory_id,
        query=rag_query,
        top_k=3
    )
    
    print("\n📝 Generated Contextual Prompt (Client-Side RAG):")
    print(f"{prompt[:500]}...\n[...truncated...]")

    # 7. Native AI Chat (Server-Side)
    # This uses the backend LLM if configured
    box_print("💬 Native AI Chat (Server-Side)")
    try:
        # Note: This might struggle if no OpenAI key is set on the backend, 
        # but it demonstrates the API call.
        print(f"Asking AI: '{rag_query}'")
        # result is (prompt, response) tuple/object depending on binding
        # Updated SDK returns object-like or tuple? 
        # Looking at lib.rs: Ok((result.prompt, result.response))
        # So it returns a tuple in Python: (prompt, response)
        prompt, response = memories.ask_ai(memory_id, rag_query)
        print(f"🤖 AI Response:\n{response}")
    except Exception as e:
        print(f"⚠️  AI Chat failed (this is expected if no LLM API key is set on canister): {e}")

    box_print("🎉 Demo Complete!")

if __name__ == "__main__":
    main()
