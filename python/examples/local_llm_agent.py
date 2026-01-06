
import argparse
import sys
import json
import urllib.request
from typing import List, Dict, Any, Optional
from kinic_py import KinicMemories

"""
Local LLM Agent with Kinic Tool Use
-----------------------------------
This script demonstrates a real ReAct/Tool-Use loop using a local LLM (e.g., via LMStudio).
It defines 'search_memory' and 'save_memory' as executable tools.

Setup Instructions:
1. Install LMStudio (https://lmstudio.ai/).
2. Load a model that supports Function Calling / Tool Use (e.g., Hermes 2 Pro, Mistral 7B Instruct v0.3).
3. Start the Local Server in LMStudio (usually port 1234).
4. Run this script:
   python3 local_llm_agent.py --create-new --model "local-model"

The agent will:
- Maintain conversation history.
- Automatically call 'search_memory' when you ask questions requiring context.
- Automatically call 'save_memory' when you ask it to remember something.
"""

# --- Tools Definition ---
TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "search_memory",
            "description": "Search the long-term memory for relevant information. Use this when asked about past events, stored facts, or context not in the current conversation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The semantic search query."
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "save_memory",
            "description": "Save important information, facts, or user preferences to long-term memory for future retrieval.",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "The content to store."
                    },
                    "tag": {
                        "type": "string",
                        "description": "A short tag or category for this memory (optional, default: 'conversation')."
                    }
                },
                "required": ["text"]
            }
        }
    }
]

# --- API Client ---
def chat_completion(
    messages: List[Dict[str, Any]],
    model: str,
    url: str,
    tools: Optional[List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    """
    Sends a request to the local OpenAI-compatible endpoint.
    """
    payload = {
        "model": model,
        "messages": messages,
        "stream": False
    }
    if tools:
        payload["tools"] = tools
        payload["tool_choice"] = "auto"
        
    req = urllib.request.Request(
        f"{url}/chat/completions",
        data=json.dumps(payload).encode('utf-8'),
        headers={'Content-Type': 'application/json'}
    )
    
    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode('utf-8'))
    except urllib.error.URLError as e:
        print(f"❌ Connection Error: {e}")
        print(f"Ensure LMStudio server is running at {url}")
        sys.exit(1)

# --- Agent Loop ---
def run_agent(memories: KinicMemories, memory_id: str, args: argparse.Namespace):
    print(f"\n🤖 Local Agent Initialized (Memory: {memory_id})")
    print(f"📡 Connected to: {args.url}")
    print("Type 'exit' to quit.\n")
    
    history = [
        {"role": "system", "content": "You are a helpful AI assistant with access to long-term memory. Use 'search_memory' to recall information and 'save_memory' to store important user details. Always verify memory before answering factual questions about the user."}
    ]
    
    while True:
        try:
            user_input = input("You: ")
            if user_input.lower() in ['exit', 'quit']:
                break
                
            history.append({"role": "user", "content": user_input})
            
            # --- Inference Step 1 ---
            print("Thinking...", end="\r")
            response = chat_completion(history, args.model, args.url, TOOLS_SCHEMA)
            output_msg = response['choices'][0]['message']
            
            tool_calls = output_msg.get('tool_calls', [])
            
            if tool_calls:
                history.append(output_msg) # Add assistant's tool call request to history
                
                for tool in tool_calls:
                    fn_name = tool['function']['name']
                    fn_args = json.loads(tool['function']['arguments'])
                    call_id = tool['id']
                    
                    print(f"🛠️  Calling Tool: {fn_name}({fn_args})")
                    
                    tool_result = ""
                    
                    if fn_name == "search_memory":
                        results = memories.search(memory_id, fn_args['query'])
                        if results:
                            # Format top 2 results
                            tool_result = f"Found {len(results)} matches:\n" + "\n".join([f"- {r[1]}" for r in results[:2]])
                        else:
                            tool_result = "No matching memories found."
                            
                    elif fn_name == "save_memory":
                        tag = fn_args.get('tag', 'conversation')
                        text = fn_args['text']
                        memories.insert_markdown(memory_id, tag, text)
                        tool_result = f"Successfully saved to memory ID {memory_id}."
                        
                    # --- Send Tool Result back to Model ---
                    history.append({
                        "role": "tool",
                        "content": tool_result,
                        "tool_call_id": call_id,
                         "name": fn_name
                    })
                
                # --- Inference Step 2 (Final Response) ---
                print("Synthesizing...", end="\r")
                final_response = chat_completion(history, args.model, args.url) # No tools needed for final response usually, or keep them
                final_content = final_response['choices'][0]['message']['content']
                print(f"AI: {final_content}\n")
                history.append({"role": "assistant", "content": final_content})
                
            else:
                # No tool called, just normal response
                content = output_msg['content']
                print(f"AI: {content}\n")
                history.append(output_msg)
                
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"Error: {e}")

def main():
    parser = argparse.ArgumentParser(description="Local LLM Agent with Kinic Tool Use")
    parser.add_argument("--memory-id", required=False, help="Existing memory ID")
    parser.add_argument("--create-new", action="store_true", help="Create a new memory")
    parser.add_argument("--url", default="http://localhost:1234/v1", help="Local Server URL (default: LMStudio port 1234)")
    parser.add_argument("--model", default="local-model", help="Model name identifier")
    parser.add_argument("--identity", default="kinic_test", help="dfx identity")
    parser.add_argument("--ic", action="store_true", help="Use Mainnet")
    
    args = parser.parse_args()
    memories = KinicMemories(ic=args.ic, identity=args.identity)
    
    memory_id = args.memory_id
    if args.create_new:
        if not args.memory_id:
             print("Creating new memory for Agent...")
             memory_id = memories.create("Local Agent Memory", "Agentic Storage")
             print(f"Created: {memory_id}")
    
    if not memory_id:
        print("Error: Provide --memory-id or --create-new")
        sys.exit(1)
        
    run_agent(memories, memory_id, args)

if __name__ == "__main__":
    main()
