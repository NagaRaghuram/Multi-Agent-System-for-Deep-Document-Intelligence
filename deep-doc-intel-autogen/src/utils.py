import os
import json
from typing import List

# Reuse the same chunking logic
def split_text(text: str, chunk_size: int = 2000, overlap: int = 200) -> List[str]:
    """
    Splits text into chunks with overlap.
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
            next_start = start + 1 # Force at least 1 char progress
            
        # If we are at the end, break
        if end >= text_len:
            break
            
        start = next_start
        
    return chunks

def load_config_list():
    """
    Loads API keys from environment variables and creates a standard OAI_CONFIG_LIST.
    """
    config_list = []
    
    # Check for OpenRouter
    if os.environ.get("OPENROUTER_API_KEY"):
        config_list.append({
            "model": os.environ.get("OPENROUTER_MODEL", "openai/gpt-3.5-turbo"),
            "api_key": os.environ.get("OPENROUTER_API_KEY"),
            "base_url": "https://openrouter.ai/api/v1",
            "max_tokens": 1000, # Lowering this avoids the 402 credit reservation error
            "tags": ["openrouter"]
        })

    # Check for OpenAI
    if os.environ.get("OPENAI_API_KEY"):
        config_list.append({
            "model": "gpt-4-turbo", # Default strong model
            "api_key": os.environ.get("OPENAI_API_KEY"),
            "tags": ["gpt-4"]
        })
        config_list.append({
            "model": "gpt-3.5-turbo", # Default fast model
            "api_key": os.environ.get("OPENAI_API_KEY"),
            "tags": ["gpt-3.5"]
        })
        
    # Check for Anthropic (via LiteLLM proxy usually, but Autogen supports it via specific configs)
    # For simplicity, we assume OpenAI-compatible endpoint or direct key if using generic config
    
    return config_list
