from typing import List, Dict, Any, Optional
from datetime import datetime
import json

class MemoryManager:
    """Manages AI memory context window and long-term storage."""
    
    def __init__(self, context_window_size: int = 2000):
        self.context_window_size = context_window_size
        self.current_context = []  # Messages currently in working memory
        self.system_message = None
        self.token_counter = None  # Will be set by the main app
    
    def set_token_counter(self, token_counter_func):
        """Set the token counting function from API client."""
        self.token_counter = token_counter_func
    
    def set_system_message(self, system_prompt: str):
        """Set the system message for the conversation."""
        self.system_message = {
            "role": "system",
            "content": system_prompt,
            "timestamp": datetime.now().isoformat(),
            "metadata": {"type": "system", "permanent": True}
        }
    
    def add_message(self, message: Dict[str, Any], priority: bool = False):
        """Add a message to working memory."""
        # Add timestamp if not present
        if "timestamp" not in message:
            message["timestamp"] = datetime.now().isoformat()
        
        # Create a copy to avoid reference issues
        message_copy = message.copy()
        
        # Add to context (priority messages go to front)
        if priority:
            self.current_context.insert(0, message_copy)
        else:
            self.current_context.append(message_copy)
        
        # Debug: print current context length
        print(f"DEBUG: Added message, context now has {len(self.current_context)} messages")
    
    def get_current_context(self) -> List[Dict[str, Any]]:
        """Get the current context window formatted for OpenAI API."""
        messages = []
        
        # Always include system message first
        if self.system_message:
            messages.append({
                "role": self.system_message["role"],
                "content": self.system_message["content"]
            })
        
        # Add conversation messages
        for msg in self.current_context:
            messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        # Debug output
        print(f"DEBUG: get_current_context() returning {len(messages)} messages")
        print(f"DEBUG: current_context has {len(self.current_context)} messages")
        for i, msg in enumerate(messages):
            print(f"  Message {i}: {msg['role']} - {msg['content'][:50]}...")
        
        return messages
    
    def calculate_current_tokens(self) -> int:
        """Calculate total tokens in current context."""
        if not self.token_counter:
            # Rough estimation if no token counter available
            total_chars = 0
            for msg in self.get_current_context():
                total_chars += len(msg.get("content", ""))
            return total_chars // 4  # Rough approximation
        
        return self.token_counter(self.get_current_context())
    
    def manage_memory(self) -> List[Dict[str, Any]]:
        """Manage memory when approaching context limit. Returns removed messages."""
        current_tokens = self.calculate_current_tokens()
        removed_messages = []
        
        print(f"DEBUG: manage_memory() called, current_tokens: {current_tokens}, limit: {self.context_window_size}")
        print(f"DEBUG: current_context has {len(self.current_context)} messages before management")
        
        # If we're over 90% of context limit, start removing old messages
        threshold = self.context_window_size * 0.9
        if current_tokens > threshold:
            print(f"DEBUG: Over threshold ({threshold}), starting memory management")
            
            # Always keep system message and last few exchanges
            safe_count = min(4, len(self.current_context))  # Keep last 2 exchanges
            
            while (current_tokens > (self.context_window_size * 0.7) and 
                   len(self.current_context) > safe_count):
                
                # Remove oldest message (not system message)
                oldest_msg = None
                oldest_index = -1
                
                for i, msg in enumerate(self.current_context):
                    if msg.get("metadata", {}).get("permanent"):
                        continue  # Skip permanent messages
                    
                    if oldest_msg is None:
                        oldest_msg = msg
                        oldest_index = i
                    elif msg.get("timestamp", "") < oldest_msg.get("timestamp", ""):
                        oldest_msg = msg
                        oldest_index = i
                
                if oldest_index >= 0:
                    removed_msg = self.current_context.pop(oldest_index)
                    removed_messages.append(removed_msg)
                    print(f"DEBUG: Removed message: {removed_msg['role']} - {removed_msg['content'][:30]}...")
                    current_tokens = self.calculate_current_tokens()
                else:
                    break  # No more removable messages
        else:
            print(f"DEBUG: Under threshold, no memory management needed")
        
        print(f"DEBUG: manage_memory() complete, current_context has {len(self.current_context)} messages")
        return removed_messages
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get current memory statistics."""
        current_tokens = self.calculate_current_tokens()
        
        return {
            "current_tokens": current_tokens,
            "max_tokens": self.context_window_size,
            "usage_percentage": (current_tokens / self.context_window_size) * 100,
            "messages_in_context": len(self.current_context),
            "tokens_remaining": self.context_window_size - current_tokens
        }
    
    def update_context_window_size(self, new_size: int):
        """Update the context window size."""
        self.context_window_size = new_size
        # Trigger memory management if needed
        self.manage_memory()
    
    def clear_context(self, keep_system: bool = True):
        """Clear the current context."""
        if keep_system:
            self.current_context = []
        else:
            self.current_context = []
            self.system_message = None
    
    def export_context(self) -> str:
        """Export current context as JSON."""
        export_data = {
            "system_message": self.system_message,
            "context": self.current_context,
            "metadata": {
                "exported_at": datetime.now().isoformat(),
                "context_window_size": self.context_window_size
            }
        }
        return json.dumps(export_data, indent=2)
    
    def import_context(self, json_data: str):
        """Import context from JSON."""
        try:
            data = json.loads(json_data)
            self.system_message = data.get("system_message")
            self.current_context = data.get("context", [])
            return True
        except:
            return False
    
    def get_context_preview(self, max_chars: int = 100) -> List[Dict[str, str]]:
        """Get a preview of current context for UI display."""
        preview = []
        
        for msg in self.current_context:
            content = msg.get("content", "")
            preview_content = content[:max_chars]
            if len(content) > max_chars:
                preview_content += "..."
            
            preview.append({
                "role": msg["role"],
                "content": preview_content,
                "timestamp": msg.get("timestamp", ""),
                "full_content": content
            })
        
        return preview
    
    def reset(self):
        """Reset memory manager to initial state."""
        self.current_context = []
        self.system_message = None
