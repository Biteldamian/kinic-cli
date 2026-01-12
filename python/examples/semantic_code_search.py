import argparse
import os
from kinic_py import KinicMemories, FileIngester

def index_directory(memories, memory_id, source_dir):
    print(f"Using FileIngester to scan and ingest '{source_dir}'...")
    ingester = FileIngester(memories)
    
    # Define extensions we care about for code search
    extensions = ['py', 'rs', 'js', 'ts', 'md', 'html', 'css', 'json', 'toml']
    
    # Perform ingestion
    count = ingester.ingest_directory(
        memory_id=memory_id,
        directory=source_dir,
        extensions=extensions,
        recursive=True
    )
    print(f"✅ Ingestion complete. Total chunks: {count}")

def main():
    parser = argparse.ArgumentParser(description="Semantic Code Search")
    parser.add_argument("--dir", required=True, help="Source code directory to index")
    parser.add_argument("--memory-id", required=True, help="Memory ID")
    parser.add_argument("--query", help="Immediate search query")
    parser.add_argument("--index", action="store_true", help="Perform indexing before searching")
    parser.add_argument("--identity", default="kinic_test")
    parser.add_argument("--ic", action="store_true")

    args = parser.parse_args()
    memories = KinicMemories(use_mainnet=args.ic, identity=args.identity)

    if args.index:
        index_directory(memories, args.memory_id, args.dir)

    if args.query:
        print(f"\nSearching for: '{args.query}'")
        results = memories.search(memory_id=args.memory_id, query=args.query)
        
        print("\n--- Results ---")
        for score, text in results:
            # Truncate text for display
            display_text = text[:200].replace('\n', ' ') + "..."
            print(f"[{score:.4f}] {display_text}")

if __name__ == "__main__":
    main()
