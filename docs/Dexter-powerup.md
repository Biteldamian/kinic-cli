# Dexter Powerup - Kinic CLI Enhancements

> **Experimental Branch: Dexter-experimental**
> This documentation covers the new features, SDK enhancements, and AI integrations introduced in this branch.

## 🚀 Key Features

1.  **Interactive Shell with Identity Management**: A persistent dashboard that handles identity switching automatically.
2.  **Bulk Ingestion**: High-speed loading of knowledge bases.
3.  **Local AI Agents**: "Plug & Play" support for LMStudio, Ollama, and custom PyTorch models.
4.  **Health Monitoring**: One-command system status.

---

## 1. The Interactive Shell (`kinic-cli shell`)

The new default mode for `kinic-cli` is an interactive shell.

```bash
kinic-cli
```

### New Capabilities:
-   **Identity Selector**: If your default `dfx` identity has keychain issues (common on macOS), the shell will catch the error and **prompt you to select a valid identity** from your system list.
-   **Persistent Session**: No need to pass `--identity` and `--memory-id` for every command.
-   **Dashboard**: Shows your active memory, balance, and a registry of known memories (stored in `~/.kinic/memories.json`).

**Commands**:
-   `create`: Interactively create and name a new memory.
-   `use <index>`: Switch active memory.
-   `search <query>`: Semantic search.
-   `ask <query>`: Ask the hosted Kinic AI.
-   `insert <text>`: Quick Insert.
-   `list`: Refresh your memory list.

---

## 2. Bulk Operations

### Bulk Insert
Ingest an entire directory of `.md` and `.txt` files with a progress bar.

```bash
kinic-cli insert-bulk --memory-id <ID> --dir ./my_docs
```

### Health Check
Verify your canister is online and responding to vector queries.

```bash
kinic-cli health --memory-id <ID>
```

---

## 3. Python SDK & Local AI Agents

We have upgraded the Python SDK (`kinic_py`) and providing "ready-to-run" agent templates in `python/examples/`.

### 🧠 Local AI Agent (Tool Use)
Turn your local LLM (running via LMStudio) into an Agent that can **read** and **write** to Kinic Memory.

**Prerequisites**:
1.  Run [LMStudio](https://lmstudio.ai/) with the Local Server enabled (port 1234).
2.  Load a model that supports Tool Calling (e.g., `Hermes 2 Pro`, `Mistral 7B`).

**Run the Agent**:
```bash
python3 python/examples/local_llm_agent.py --create-new --url "http://localhost:1234/v1"
```

**How it works**:
-   The script defines `search_memory` and `save_memory` tools.
-   The local model decides when to call them based on your conversation.
-   **Example**: "My project secret code is 777" -> Agent calls `save_memory`. "What is my project code?" -> Agent calls `search_memory`.

### 🦙 Ollama / RAG
Simple "Retrieval Augmented Generation" for Ollama or LMStudio.

```bash
python3 python/examples/ollama_rag.py \
  --memory-id <ID> \
  --query "What is the capital of Mars?" \
  --model llama3
```
This performs a semantic search on Kinic, constructs a prompt with context, and feeds it to your local model.

---

## 4. Other SDK Examples

All examples have been updated to use `--identity kinic_test` by default for a smoother experience.

| Script | Description |
| :--- | :--- |
| `full_demo.py` | **The Kitchen Sink**. demonstrates Creation, Ingestion, Search, and RAG in one go. |
| `chat_with_pdf.py` | Indexes a PDF and starts a chat session with it. |
| `secure_team_memory.py` | Creates a memory and assigns Admin/Viewer roles to other principals. |
| `rag_payment_flow.py` | Example of an agent that pays invoices based on memory context. |

---

## 5. Testing

We have added a Python test suite to ensure examples and bindings are stable.

```bash
# Run all tests
pytest python/tests
```

**What is tested:**
-   `test_examples.py`: Verifies that all example scripts compile and run (`--help`).
-   `test_ingestion.py`: Verifies the bulk ingestion logic.
-   `test_memories.py`: Verifies the core `KinicMemories` class methods.

---

## Happy Building! 🪄

For technical support or tokens, verify you are on the `Dexter-experimental` branch and check `README.md`.
