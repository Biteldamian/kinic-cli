from typing import Optional
from .memories import KinicMemories

class RagClient:
    """Helper for Retrieval Augmented Generation workflows."""

    def __init__(self, memories: KinicMemories):
        self.memories = memories

    def query_with_context(
        self,
        memory_id: str,
        query: str,
        prompt_template: Optional[str] = None,
        top_k: int = 5
    ) -> str:
        """
        Performs a search and fills a prompt template, returning the constructed prompt.
        This allows you to inspect the prompt before sending it to an LLM, 
        or use your own LLM client.

        Args:
            memory_id: Target memory to search.
            query: The user's question/query.
            prompt_template: A string with placeholders {context} and {query}.
            top_k: Number of results to retrieve.

        Returns:
            The fully constructed prompt string.
        """
        if prompt_template is None:
            prompt_template = (
                "Answer the question based strictly on the context below.\n\n"
                "Context:\n{context}\n\n"
                "Question: {query}\n\n"
                "Answer:"
            )

        # 1. Search Memory
        results = self.memories.search(memory_id, query)
        
        # 2. Format Context
        # Take top_k results
        top_results = results[:top_k]
        context_str = "\n---\n".join([text for _, text in top_results])

        # 3. Fill Template
        prompt = prompt_template.format(context=context_str, query=query)
        return prompt

    def ask(
        self,
        memory_id: str,
        query: str,
        prompt_template: Optional[str] = None,
        top_k: int = 5
    ) -> str:
        """
        Uses the internal LLM capability (via ask_ai) but with client-side context assembly?
        
        Actually, the native `ask_ai` does search AND generation on the backend (or in Rust).
        If we want to use the native `ask_ai` we are limited to its internal prompting.
        
        Refined approach: This RAG helper supports "Client-Side RAG", where we prepare the prompt
        for an external LLM (like OpenAI/Claude) using Kinic as the vector store.
        
        For native Kinic AI, use memories.ask_ai().
        """
        # This method is a placeholder if we wanted to pipe properly.
        # For now, let's stick to query_with_context as the utility.
        pass
