from typing import List

class TextChunker:
    @staticmethod
    def split_text(text: str, chunk_size: int = 2000, overlap: int = 200) -> List[str]:
        """
        Simple overlapping character-based chunker.
        In a real system, this would be token-based.
        """
        if not text:
            return []
            
        chunks = []
        start = 0
        text_len = len(text)
        
        while start < text_len:
            end = min(start + chunk_size, text_len)
            
            # Adjust end to nearest newline if possible, but ensure minimum progress
            if end < text_len:
                last_newline = text.rfind('\n', start, end)
                if last_newline != -1 and last_newline > start + overlap:
                    end = last_newline + 1
            
            chunks.append(text[start:end])
            
            # Calculate next start position
            next_start = end - overlap
            
            # Ensure we always make forward progress
            if next_start <= start:
                next_start = start + 1 # Force at least 1 char progress if overlap is too big for the chunk
                
            # If we are at the end, break
            if end >= text_len:
                break
                
            start = next_start

            
        return chunks
