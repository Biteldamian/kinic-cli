# Dexter Powerup - Kinic CLI Enhancements

This document details the latest enhancements to the Kinic CLI, providing powerful new tools for developers to manage and interact with their Trustless Agentic Memory.

## New Features Overview

We have introduced three major "powerups" to the CLI:
1.  **Interactive Shell**: A stateful REPL for rapid testing and interaction.
2.  **Bulk Insert**: High-performance ingestion of multiple files.
3.  **Health Check**: Instant verification of canister status and responsiveness.

Additionally, we've improved error handling to provide clear, actionable feedback when you run out of cycles or encounter canister issues.

---

## 1. Interactive Shell (`shell`)

The shell mode provides a persistent connection to a specific memory canister, allowing you to run multiple commands without the overhead of restarting the CLI for every action.

### Usage
```bash
kinic-cli shell --memory-id <YOUR_MEMORY_PRINCIPAL>
```

### Supported Commands
-   `search <query>`: semantic search.
-   `ask <query>`: (experimental) LLM-based Q&A.
-   `insert <text>`: simple text insertion.
-   `balance`: check KINIC token balance.
-   `exit`: close the shell.

**Example**:
```
kinic >> insert "The launch code is 12345"
kinic >> search "launch code"
- [0.912] The launch code is 12345
```

---

## 2. Bulk Insert (`insert-bulk`)

Easily ingest a directory of knowledge into your memory canister. The command scans for `.md` and `.txt` files and uploads them with a visual progress bar.

### Usage
```bash
kinic-cli insert-bulk --memory-id <YOUR_MEMORY_PRINCIPAL> --dir ./my_knowledge_base
```

**Output**:
```
Scanning directory: ./my_knowledge_base
Found 15 files to process.
[########################################] 15/15 (12s) Bulk insert completed
```

---

## 3. Health Check (`health`)

Quickly verify if your memory canister is active, reachable, and performing vector searches correctly. Useful for CI/CD pipelines or troubleshooting.

### Usage
```bash
kinic-cli health --memory-id <YOUR_MEMORY_PRINCIPAL>
```

**Output**:
```
Checking health for memory: yta6k...
● Status: Online
  Latency: 450ms
```

---

## Troubleshooting

### "Out of Cycles" Error
If you see an error like:
> *Error: The memory canister is out of cycles. Please ensure it has sufficient cycles to perform this operation.*

**Cause**: Operations like storage and computation on the Internet Computer cost "cycles".
**Solution**: You need to top up your canister. Currently, you may need to use `dfx` wallet or the NNS dapp to send cycles to your canister principal.

### "Canister execution failed"
**Cause**: This usually indicates a bug or resource limit in the canister itself.
**Solution**: Check the `health` status. If persistent, check your replica logs if running locally.

---

## Python SDK Examples

We have added new examples to `python/examples/` demonstrating how to build powerful apps with Kinic:
-   `chat_with_pdf.py`: RAG pipeline on PDF documents.
-   `secure_team_memory.py`: Managing access controls.
-   `semantic_code_search.py`: Indexing and searching codebases.
-   `rag_payment_flow.py`: Triggering actions based on memory context.
