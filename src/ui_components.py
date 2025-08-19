import streamlit as st
from typing import List, Dict, Any, Callable
import json
from datetime import datetime

class UIComponents:
    """UI components for the Memory Demo."""
    
    def render_context_window(self, context_messages: List[Dict], max_tokens: int):
        """Render the context window visualization."""
        if not context_messages:
            st.info("🔍 Context window is empty. Start a conversation to see AI's working memory!")
            return
        
        # Use actual token count from memory manager if available
        estimated_tokens = 0
        for msg in context_messages:
            content = msg.get("content", "")
            estimated_tokens += len(content) // 4  # Rough estimation
        
        # Progress bar for memory usage
        usage_percent = min((estimated_tokens / max_tokens) * 100, 100)
        
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            st.progress(usage_percent / 100)
        with col2:
            st.metric("Tokens Used", f"{estimated_tokens:,}")
        with col3:
            st.metric("Capacity", f"{max_tokens:,}")
        
        # Color coding based on usage
        if usage_percent > 80:
            st.error(f"⚠️ Memory nearly full ({usage_percent:.1f}%)")
        elif usage_percent > 60:
            st.warning(f"📝 Memory filling up ({usage_percent:.1f}%)")
        else:
            st.success(f"✅ Memory available ({usage_percent:.1f}%)")
        
        # Display context messages
        st.subheader("💭 Current Context Messages:")
        
        with st.expander("View All Context Messages", expanded=False):
            for i, msg in enumerate(context_messages):
                role_emoji = "🧠" if msg["role"] == "system" else "👤" if msg["role"] == "user" else "🤖"
                
                with st.container():
                    st.markdown(f"**{role_emoji} {msg['role'].title()}:**")
                    content = msg.get("content", "")
                    
                    # Show character/token counts
                    char_count = len(content)
                    estimated_msg_tokens = char_count // 4
                    
                    col1, col2 = st.columns([4, 1])
                    with col1:
                        st.write(content)
                    with col2:
                        st.caption(f"{estimated_msg_tokens} tokens")
                    
                    if i < len(context_messages) - 1:
                        st.divider()
    
    def render_memory_bank(self, memory_items: List[Dict], on_retrieve_callback: Callable = None):
        """Render the memory bank (long-term storage)."""
        if not memory_items:
            st.info("🏦 Memory bank is empty. Messages will appear here when they're moved out of working memory.")
            return
        
        st.metric("Stored Messages", len(memory_items))
        
        # Display memory items
        for i, item in enumerate(memory_items[:10]):  # Show last 10 items
            with st.expander(f"Memory {i+1}: {item.get('role', 'unknown').title()}", expanded=False):
                content = item.get("content", "")
                
                # Show preview
                preview = content[:100] + "..." if len(content) > 100 else content
                st.write(preview)
                
                # Metadata
                col1, col2 = st.columns(2)
                with col1:
                    if "timestamp" in item:
                        st.caption(f"Original: {item['timestamp'][:19]}")
                    if "removed_at" in item:
                        st.caption(f"Stored: {item['removed_at'][:19]}")
                
                with col2:
                    # Retrieve button
                    if on_retrieve_callback and st.button(f"🔄 Retrieve", key=f"retrieve_{i}"):
                        on_retrieve_callback(item)
        
        if len(memory_items) > 10:
            st.caption(f"... and {len(memory_items) - 10} more items")
    
    def render_usage_stats(self, total_cost: float, total_tokens: int, memory_items_count: int):
        """Render usage statistics."""
        st.subheader("📊 Session Statistics")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Cost", f"${total_cost:.4f}")
        
        with col2:
            st.metric("Tokens Used", f"{total_tokens:,}")
        
        with col3:
            st.metric("Items in Memory Bank", memory_items_count)
    
    def render_scenario_info(self, scenario_key: str, scenarios: Dict[str, Dict]):
        """Render information about the selected scenario."""
        if scenario_key not in scenarios:
            return
        
        scenario = scenarios[scenario_key]
        
        st.info(f"""
        **{scenario['name']}**
        
        {scenario['description']}
        
        💡 **What to try:**
        - Start a conversation and watch the context window fill up
        - See how older messages get moved to the memory bank
        - Try retrieving old memories to bring them back into context
        """)
    
    def render_memory_explanation(self):
        """Render educational content about AI memory."""
        with st.expander("🎓 How AI Memory Works", expanded=False):
            st.markdown("""
            **AI Memory is Like a Short-Term Working Memory:**
            
            🧠 **Context Window**: AI can only "remember" a limited number of recent messages (tokens)
            
            📊 **Token Limits**: Each model has a maximum context size (e.g., 4,096 tokens for GPT-3.5)
            
            🔄 **Memory Management**: When the context fills up, older messages must be removed
            
            🏦 **Long-term Storage**: Removed messages can be stored externally and retrieved when needed
            
            **Key Insights:**
            - AI doesn't truly "remember" - it only sees recent conversation
            - Context management is crucial for maintaining coherent conversations
            - Important information should be reinforced or stored strategically
            """)
    
    def render_token_breakdown(self, api_client):
        """Render a token counting demonstration."""
        with st.expander("🔢 Token Counter Tool", expanded=False):
            st.markdown("**See how different text uses tokens:**")
            
            sample_text = st.text_area(
                "Enter text to analyze:",
                value="Hello! How are you doing today?",
                height=100,
                key="token_analyzer"
            )
            
            if sample_text and api_client:
                token_count = api_client.count_tokens(sample_text)
                word_count = len(sample_text.split())
                char_count = len(sample_text)
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Tokens", token_count)
                with col2:
                    st.metric("Words", word_count)
                with col3:
                    st.metric("Characters", char_count)
                
                st.write(f"**Ratio**: {char_count/max(token_count,1):.1f} characters per token")
    
    def render_conversation_controls(self):
        """Render conversation control buttons."""
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📥 Export Conversation"):
                # This would be handled by the main app
                return "export"
        
        with col2:
            if st.button("📤 Import Conversation"):
                # This would be handled by the main app  
                return "import"
        
        with col3:
            if st.button("🗑️ Clear All"):
                return "clear"
        
        return None
    
    def render_rate_limit_info(self, rate_stats: Dict):
        """Render rate limiting information."""
        if rate_stats['seconds_until_next'] > 0:
            st.warning(f"⏳ Please wait {rate_stats['seconds_until_next']:.0f} seconds before next request")
        
        with st.expander("⚡ Rate Limits", expanded=False):
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric(
                    "Requests This Minute", 
                    f"{rate_stats['requests_this_minute']}/{rate_stats['max_per_minute']}"
                )
            
            with col2:
                st.metric(
                    "Requests This Hour",
                    f"{rate_stats['requests_this_hour']}/{rate_stats['max_per_hour']}"
                )
