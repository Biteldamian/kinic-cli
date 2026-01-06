
import argparse
import sys
import json
import urllib.request
from kinic_py import KinicMemories

"""
Ollama / LMStudio Plug & Play Integration
-----------------------------------------
This example demonstrates how to give *superpowers* (Long-term Memory) to your
local Ollama or LMStudio models using Kinic.

Prerequisites:
- Ollama running (`ollama serve`) OR LMStudio running local server.
- Default API URL: http://localhost:11434/api/generate (Ollama)
  (For LMStudio, use chat completions endpoint format, usually http://localhost:1234/v1/chat/completions)

This script uses standard libraries to keep dependencies low.
"""

def query_ollama(model, prompt, url="http://localhost:11434/api/generate"):
    """
    Sends a prompt to Ollama and yields the response chunks.
    """
    data = {
        "model": model,
        "prompt": prompt,
        "stream": False 
    }
    
    if "chat/completions" in url: 
        # OpenAI/LMStudio Format
        data = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}]
        }
    
    req = urllib.request.Request(
        url, 
        data=json.dumps(data).encode('utf-8'), 
        headers={'Content-Type': 'application/json'}
    )
    
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode('utf-8'))
            
            # Handle different formats
            if "response" in result: return result["response"] # Ollama
            if "choices" in result: return result["choices"][0]["message"]["content"] # OpenAI/LMStudio
            return str(result)
            
    except urllib.error.URLError as e:
        return f"Error connecting to Local LLM at {url}: {e}. Is it running?"

def main():
    parser = argparse.ArgumentParser(description="Kinic Memory RAG for Ollama/LMStudio")
    parser.add_argument("--memory-id", required=True, help="Memory ID to use as context")
    parser.add_argument("--query", required=True, help="Question to ask")
    parser.add_argument("--model", default="llama3", help="Model name (e.g. llama3, mistral, local-model)")
    parser.add_argument("--url", default="http://localhost:11434/api/generate", help="API Endpoint URL")
    parser.add_argument("--identity", default="kinic_test", help="dfx identity")
    parser.add_argument("--ic", action="store_true", help="Use Mainnet")
    
    args = parser.parse_args()
    
    # 1. Retrieve Context from Kinic
    print(f"🔍 Searching Kinic Memory for: '{args.query}'...")
    memories = KinicMemories(ic=args.ic, identity=args.identity)
    
    results = memories.search(args.memory_id, args.query)
    
    context_text = ""
    if results:
        print(f"✅ Found {len(results)} relevant memories.")
        # Combine top 3 results
        context_text = "\n---\n".join([r[1] for r in results[:3]])
    else:
        print("⚠️  No relevant memories found. Asking model with zero-shot.")

    # 2. Construct RAG Prompt
    rag_prompt = f"""
    You are a helpful assistant with access to the following external memory/context.
    Use the context to answer the user's question. If the answer is not in the context, say so.
    
    [RETRIEVED CONTEXT START]
    {context_text}
    [RETRIEVED CONTEXT END]
    
    User Query: {args.query}
    Answer:
    """
    
    # 3. Query Local Model
    print(f"\n🤖 Asking Local Model ({args.model})...\n")
    response = query_ollama(args.model, rag_prompt, args.url)
    
    print("-" * 40)
    print(response)
    print("-" * 40)

if __name__ == "__main__":
    main()
