import os
import glob
from typing import List, Optional
from .memories import KinicMemories

class FileIngester:
    """Helper for batch ingestion of files into Kinic Memory."""

    def __init__(self, memories: KinicMemories):
        self.memories = memories

    def ingest_directory(
        self,
        memory_id: str,
        directory: str,
        extensions: Optional[List[str]] = None,
        recursive: bool = True
    ) -> int:
        """
        Scans a directory for files and ingests them.
        
        Args:
            memory_id: Target memory canister ID.
            directory: Path to scan.
            extensions: List of extensions to include (e.g. ['.md', '.txt']). Defaults to common text types.
            recursive: Whether to scan subdirectories.
            
        Returns:
            Total number of text chunks inserted.
        """
        if extensions is None:
            extensions = ['.md', '.txt', '.py', '.rs', '.js', '.ts', '.html', '.css', '.json']

        files = []
        for ext in extensions:
            # Normalize extension format
            if not ext.startswith('.'):
                ext = f'.{ext}'
            pattern = os.path.join(directory, "**" if recursive else "", f"*{ext}")
            files.extend(glob.glob(pattern, recursive=recursive))

        total_chunks = 0
        print(f"Found {len(files)} files to ingest...")

        for file_path in files:
            try:
                # Determine tag from relative path
                tag = os.path.relpath(file_path, directory)
                
                # Check for PDF specifically if we want to support it here, 
                # but KinicMemories has insert_pdf_file.
                if file_path.lower().endswith('.pdf'):
                    chunks = self.memories.insert_pdf_file(memory_id, tag, file_path)
                else:
                    # Assume text
                    # We use insert_markdown_file which reads from disk
                    chunks = self.memories.insert_markdown_file(memory_id, tag, file_path)
                
                total_chunks += chunks
                # Optional: logging or callback could be added here
                
            except Exception as e:
                print(f"Failed to ingest {file_path}: {e}")

        return total_chunks
