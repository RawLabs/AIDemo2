import openai
import tiktoken
from typing import List, Dict, Any
from .settings import Settings

class OpenAIClient:
    """Handles OpenAI API interactions with cost calculation for Memory Demo."""
    
    def __init__(self, api_key: str):
        if not api_key:
            raise ValueError("API key is required")
        
        self.client = openai.OpenAI(api_key=api_key)
        self.settings = Settings()
        
        # Initialize tokenizer with error handling
        try:
            self.tokenizer = tiktoken.encoding_for_model(self.settings.DEFAULT_MODEL)
        except Exception:
            # Fallback if model not found
            self.tokenizer = tiktoken.encoding_for_model("gpt-3.5-turbo")
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in a text string."""
        if not text:
            return 0
        
        try:
            return len(self.tokenizer.encode(text))
        except Exception:
            # Fallback estimation if encoding fails
            return len(text) // 4
    
    def count_message_tokens(self, messages: List[Dict]) -> int:
        """Count tokens in a list of messages (OpenAI format)."""
        if not messages:
            return 0
        
        total = 0
        
        try:
            for message in messages:
                # Count content tokens
                content = message.get("content", "")
                total += self.count_tokens(content)
                
                # Add overhead per message (role, etc.)
                total += 4
                
                # Add name tokens if present
                if "name" in message:
                    total += self.count_tokens(message["name"])
            
            # Add conversation overhead
            total += 2
            
        except Exception:
            # Fallback estimation
            total_chars = sum(len(msg.get("content", "")) for msg in messages)
            total = total_chars // 4
        
        return total
    
    def calculate_cost(self, prompt_tokens: int, completion_tokens: int) -> float:
        """Calculate cost based on token usage."""
        model = self.settings.DEFAULT_MODEL
        
        if model not in self.settings.TOKEN_PRICING:
            return 0.0
        
        try:
            pricing = self.settings.TOKEN_PRICING[model]
            prompt_cost = (prompt_tokens / 1000) * pricing["input"]
            completion_cost = (completion_tokens / 1000) * pricing["output"]
            return prompt_cost + completion_cost
        except Exception:
            return 0.0
    
    def generate_response(self, messages: List[Dict], max_tokens: int = None) -> Dict[str, Any]:
        """Generate AI response with detailed token and cost tracking."""
        if not messages:
            raise ValueError("Messages list cannot be empty")
        
        if max_tokens is None:
            max_tokens = self.settings.MAX_RESPONSE_TOKENS
        
        # Count input tokens
        prompt_tokens = self.count_message_tokens(messages)
        
        try:
            # Make API call
            response = self.client.chat.completions.create(
                model=self.settings.DEFAULT_MODEL,
                messages=messages,
                max_tokens=max_tokens,
                temperature=0.7,  # Balanced creativity for demo
                timeout=30  # Add timeout for better error handling
            )
            
            # Extract response
            if not response.choices:
                raise Exception("No response choices returned from API")
            
            content = response.choices[0].message.content
            if not content:
                content = "(No response generated)"
            
            # Count completion tokens
            completion_tokens = self.count_tokens(content)
            
            # Calculate cost
            cost = self.calculate_cost(prompt_tokens, completion_tokens)
            
            return {
                "content": content,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens,
                "cost": cost,
                "model": self.settings.DEFAULT_MODEL
            }
            
        except openai.APIError as e:
            raise Exception(f"OpenAI API error: {str(e)}")
        except openai.RateLimitError as e:
            raise Exception("Rate limit exceeded. Please try again later.")
        except openai.AuthenticationError as e:
            raise Exception("Invalid API key. Please check your OpenAI API key.")
        except Exception as e:
            raise Exception(f"Unexpected error: {str(e)}")
    
    def estimate_tokens_for_text(self, text: str) -> int:
        """Estimate tokens for any text (helper for UI)."""
        return self.count_tokens(text)
    
    def tokens_to_approximate_words(self, token_count: int) -> int:
        """Convert token count to approximate word count."""
        return int(token_count * 0.75)  # Rough approximation
    
    def get_model_context_limit(self) -> int:
        """Get the maximum context window for the current model."""
        context_limits = {
            "gpt-3.5-turbo": 4096,
            "gpt-4": 8192,
            "gpt-4-turbo": 128000,
            "gpt-4o-mini": 128000
        }
        return context_limits.get(self.settings.DEFAULT_MODEL, 4096)
