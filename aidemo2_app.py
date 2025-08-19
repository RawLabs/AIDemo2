import streamlit as st
import os
from datetime import datetime
from dotenv import load_dotenv

# Import our modular components
from src.api_client import OpenAIClient
from src.memory_manager import MemoryManager
from src.ui_components import UIComponents
from src.rate_limiter import RateLimiter
from src.settings import Settings

# Load environment variables
load_dotenv()

# Configure page
st.set_page_config(
    page_title="AI Memory Demo-cation",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

class AIDemoApp:
    """Main application class for AI Memory Demo-cation."""
    
    def __init__(self):
        self.settings = Settings()
        self.ui = UIComponents()
        self.rate_limiter = RateLimiter()
        
        # Initialize memory manager in session state to persist across runs
        if 'memory_manager' not in st.session_state:
            st.session_state.memory_manager = MemoryManager(
                context_window_size=self.settings.CONTEXT_WINDOW_SIZE
            )
        self.memory_manager = st.session_state.memory_manager
        
        # Initialize API client with proper error handling
        self.api_client = self._initialize_api_client()
        
        # Connect token counter to memory manager if API client is available
        if self.api_client:
            self.memory_manager.set_token_counter(
                self.api_client.count_message_tokens
            )
    
    def _initialize_api_client(self):
        """Initialize the OpenAI API client with proper error handling."""
        api_key = self._get_api_key()
        
        if not api_key:
            return None
        
        try:
            return OpenAIClient(api_key)
        except Exception as e:
            st.error(f"Failed to initialize OpenAI client: {str(e)}")
            return None
    
    def _get_api_key(self):
        """Get API key from environment or Streamlit secrets safely."""
        api_key = None
        
        # Try environment variable first (for local development)
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            return api_key
        
        # Try Streamlit secrets (for cloud deployment)
        try:
            if hasattr(st, 'secrets') and "OPENAI_API_KEY" in st.secrets:
                api_key = st.secrets["OPENAI_API_KEY"]
        except Exception:
            # Secrets not available or not configured
            pass
        
        return api_key
    
    def initialize_session_state(self):
        """Initialize all session state variables."""
        defaults = {
            'conversation_history': [],
            'memory_bank': [],
            'total_cost': 0.0,
            'total_tokens_used': 0,
            'demo_started': False,
            'selected_scenario': 'basic_conversation',
            'system_prompt_set': False
        }
        
        for key, default_value in defaults.items():
            if key not in st.session_state:
                st.session_state[key] = default_value
    
    def _ensure_system_prompt(self):
        """Ensure system prompt is set for the selected scenario."""
        if not st.session_state.system_prompt_set or st.session_state.selected_scenario:
            scenario_key = st.session_state.selected_scenario
            if scenario_key in self.settings.DEMO_SCENARIOS:
                system_prompt = self.settings.DEMO_SCENARIOS[scenario_key]['system_prompt']
                self.memory_manager.set_system_message(system_prompt)
                st.session_state.system_prompt_set = True
    
    def render_sidebar(self):
        """Render the sidebar with controls and information."""
        with st.sidebar:
            st.title("🧠 Memory Demo Controls")
            
            # API Status Check
            if not self.api_client:
                st.error("🔑 **API Key Required**")
                st.markdown("""
                **For local development:**
                Create a `.env` file with:
                ```
                OPENAI_API_KEY=your_key_here
                ```
                
                **For cloud deployment:**
                Add `OPENAI_API_KEY` to Streamlit secrets.
                """)
                st.stop()
            else:
                st.success("✅ API Connected")
            
            # Scenario selection
            scenario = st.selectbox(
                "Choose Demo Scenario:",
                options=list(self.settings.DEMO_SCENARIOS.keys()),
                format_func=lambda x: self.settings.DEMO_SCENARIOS[x]['name'],
                key='scenario_selector'
            )
            
            # Update scenario if changed
            if scenario != st.session_state.selected_scenario:
                st.session_state.selected_scenario = scenario
                st.session_state.system_prompt_set = False
                self._ensure_system_prompt()
            
            # Display scenario description
            scenario_info = self.settings.DEMO_SCENARIOS[scenario]
            st.info(f"**{scenario_info['name']}**\n\n{scenario_info['description']}")
            
            # Memory settings
            st.subheader("⚙️ Memory Settings")
            context_size = st.slider(
                "Context Window Size (tokens)",
                min_value=self.settings.MIN_CONTEXT_SIZE,
                max_value=self.settings.MAX_CONTEXT_SIZE,
                value=self.memory_manager.context_window_size,
                step=100,
                help="Maximum tokens that can fit in AI's immediate memory"
            )
            
            if context_size != self.memory_manager.context_window_size:
                self.memory_manager.update_context_window_size(context_size)
            
            # Usage statistics
            self.ui.render_usage_stats(
                st.session_state.total_cost,
                st.session_state.total_tokens_used,
                len(st.session_state.memory_bank)
            )
            
            # Rate limiting info
            rate_stats = self.rate_limiter.get_usage_stats()
            self.ui.render_rate_limit_info(rate_stats)
            
            # Reset button
            if st.button("🔄 Reset Demo", type="secondary"):
                self.reset_demo()
    
    def render_main_content(self):
        """Render the main content area."""
        # Ensure system prompt is set
        self._ensure_system_prompt()
        
        # Header
        st.title("🧠 AI Memory Demo-cation")
        st.markdown("*Understanding how AI memory works through interactive demonstrations*")
        
        # Rate limiting check
        rate_stats = self.rate_limiter.get_usage_stats()
        if rate_stats['seconds_until_next'] > 0:
            st.warning(f"⏳ Please wait {rate_stats['seconds_until_next']:.0f} seconds before making another request.")
            return
        
        # Memory visualization section
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("💭 Context Window (AI's Working Memory)")
            current_context = self.memory_manager.get_current_context()
            print(f"DEBUG: UI rendering context with {len(current_context)} messages")
            for i, msg in enumerate(current_context):
                print(f"  UI Message {i}: {msg['role']} - {msg['content'][:30]}...")
            self.ui.render_context_window(current_context, self.memory_manager.context_window_size)
        
        with col2:
            st.subheader("🏦 Memory Bank (Long-term Storage)")
            self.ui.render_memory_bank(st.session_state.memory_bank, self.on_memory_retrieve)
        
        # Educational content
        self.ui.render_memory_explanation()
        
        # Chat interface
        st.subheader("💬 Conversation")
        
        # Display conversation history
        for message in st.session_state.conversation_history:
            with st.chat_message(message["role"]):
                st.write(message["content"])
                if "metadata" in message:
                    with st.expander("📊 Message Metadata", expanded=False):
                        col1, col2, col3 = st.columns(3)
                        metadata = message["metadata"]
                        with col1:
                            if "total_tokens" in metadata:
                                st.metric("Tokens", metadata["total_tokens"])
                        with col2:
                            if "cost" in metadata:
                                st.metric("Cost", f"${metadata['cost']:.4f}")
                        with col3:
                            if "model" in metadata:
                                st.write(f"**Model:** {metadata['model']}")
        
        # Chat input
        if prompt := st.chat_input("Type your message here...", disabled=not self.api_client):
            self.handle_user_input(prompt)
    
    def handle_user_input(self, user_input: str):
        """Process user input and generate AI response with proper error handling."""
        try:
            # Validate input
            if not user_input or not user_input.strip():
                st.error("Please enter a message.")
                return
            
            # Check rate limit
            if not self.rate_limiter.can_make_request():
                st.error("Rate limit exceeded. Please wait before sending another message.")
                return
            
            # Add user message to conversation history
            user_message = {
                "role": "user",
                "content": user_input.strip(),
                "timestamp": datetime.now().isoformat()
            }
            st.session_state.conversation_history.append(user_message)
            
            # CRITICAL: Add to memory manager BEFORE getting context
            print(f"DEBUG: Adding user message to memory manager: {user_input[:50]}...")
            self.memory_manager.add_message(user_message)
            
            # Get current context for API call (this should now include the user message)
            print("DEBUG: Getting context from memory manager...")
            context = self.memory_manager.get_current_context()
            print(f"DEBUG: Context has {len(context)} messages")
            
            # Generate AI response
            with st.spinner("AI is thinking..."):
                try:
                    response_data = self.api_client.generate_response(
                        messages=context,
                        max_tokens=self.settings.MAX_RESPONSE_TOKENS
                    )
                    
                    # Process response
                    ai_message = {
                        "role": "assistant",
                        "content": response_data["content"],
                        "timestamp": datetime.now().isoformat(),
                        "metadata": {
                            "total_tokens": response_data["total_tokens"],
                            "prompt_tokens": response_data["prompt_tokens"],
                            "completion_tokens": response_data["completion_tokens"],
                            "cost": response_data["cost"],
                            "model": response_data["model"]
                        }
                    }
                    
                    # Add to conversation history
                    st.session_state.conversation_history.append(ai_message)
                    
                    # Update memory manager
                    self.memory_manager.add_message(ai_message)
                    
                    # Handle memory bank operations
                    removed_messages = self.memory_manager.manage_memory()
                    if removed_messages:
                        # Add removed messages to memory bank
                        for msg in removed_messages:
                            st.session_state.memory_bank.append({
                                **msg,
                                "removed_at": datetime.now().isoformat()
                            })
                        st.success(f"💾 {len(removed_messages)} messages moved to memory bank")
                    
                    # Update usage statistics
                    st.session_state.total_cost += response_data["cost"]
                    st.session_state.total_tokens_used += response_data["total_tokens"]
                    
                    # Record rate limit usage
                    self.rate_limiter.record_request()
                    
                except Exception as e:
                    st.error(f"API Error: {str(e)}")
                    # Remove the user message since we couldn't process it
                    if st.session_state.conversation_history and st.session_state.conversation_history[-1] == user_message:
                        st.session_state.conversation_history.pop()
                    return
            
        except Exception as e:
            st.error(f"Unexpected error: {str(e)}")
            return
        
        # Rerun to update the display
        st.rerun()  # RE-ENABLED - should work now with session state
    
    def on_memory_retrieve(self, memory_item):
        """Handle retrieval of memory from the memory bank."""
        try:
            # Add retrieved memory back to current context
            self.memory_manager.add_message(memory_item, priority=True)
            st.success(f"🔄 Retrieved memory: {memory_item['content'][:50]}...")
            st.rerun()
        except Exception as e:
            st.error(f"Error retrieving memory: {str(e)}")
    
    def reset_demo(self):
        """Reset the demo to initial state."""
        try:
            # Reset session state
            for key in ['conversation_history', 'memory_bank']:
                st.session_state[key] = []
            
            for key in ['total_cost', 'total_tokens_used']:
                st.session_state[key] = 0.0
            
            st.session_state.system_prompt_set = False
            
            # Reset memory manager (recreate it)
            st.session_state.memory_manager = MemoryManager(
                context_window_size=self.settings.CONTEXT_WINDOW_SIZE
            )
            self.memory_manager = st.session_state.memory_manager
            
            # Reconnect token counter
            if self.api_client:
                self.memory_manager.set_token_counter(
                    self.api_client.count_message_tokens
                )
            
            # Re-set system prompt for current scenario
            self._ensure_system_prompt()
            
            st.success("🔄 Demo reset successfully!")
            st.rerun()
            
        except Exception as e:
            st.error(f"Error resetting demo: {str(e)}")
    
    def run(self):
        """Main application run method with error handling."""
        try:
            self.initialize_session_state()
            self.render_sidebar()
            self.render_main_content()
            
        except Exception as e:
            st.error(f"Application error: {str(e)}")
            st.info("Please refresh the page to restart the demo.")

# Run the application
if __name__ == "__main__":
    try:
        app = AIDemoApp()
        app.run()
    except Exception as e:
        st.error(f"Failed to start application: {str(e)}")
        st.info("Please check your configuration and try again.")
