class Settings:
    """Configuration settings for the AI Memory Demo."""
    
    # API Settings
    DEFAULT_MODEL = "gpt-3.5-turbo"
    MAX_RESPONSE_TOKENS = 200
    
    # Memory Management Settings (optimized for demo visualization)
    CONTEXT_WINDOW_SIZE = 800   # Much smaller for quick demonstration
    MIN_CONTEXT_SIZE = 200      # Minimum allowed
    MAX_CONTEXT_SIZE = 2000     # Maximum allowed
    
    # Rate Limiting Settings (no cooldown for better UX)
    MAX_REQUESTS_PER_MINUTE = 50
    MAX_REQUESTS_PER_HOUR = 200
    COOLDOWN_SECONDS = 0  # No cooldown - instant responses!
    
    # Demo Scenarios
    DEMO_SCENARIOS = {
        'basic_conversation': {
            'name': '💬 Basic Conversation',
            'description': 'Simple back-and-forth chat to see how memory fills up and gets managed.',
            'system_prompt': 'You are a helpful AI assistant. Have a natural conversation with the user.'
        },
        'story_telling': {
            'name': '📚 Story Building',
            'description': 'Collaboratively build a story and watch how details get forgotten as context fills.',
            'system_prompt': 'You are a creative storyteller. Help build an engaging story with the user, remembering characters and plot points.'
        },
        'fact_learning': {
            'name': '🧠 Fact Learning',
            'description': 'Teach the AI facts about yourself and see which ones it remembers.',
            'system_prompt': 'You are learning about the user. Remember facts they tell you and refer back to them in conversation.'
        },
        'problem_solving': {
            'name': '🔧 Problem Solving',
            'description': 'Work through a complex problem and see how solution context gets managed.',
            'system_prompt': 'You are a problem-solving assistant. Help work through complex problems step by step.'
        }
    }
    
    # Token Pricing (for cost calculation)
    TOKEN_PRICING = {
        "gpt-3.5-turbo": {
            "input": 0.0005,    # per 1K tokens
            "output": 0.0015    # per 1K tokens
        },
        "gpt-4": {
            "input": 0.03,      # per 1K tokens
            "output": 0.06      # per 1K tokens
        }
    }
    
    # UI Settings
    MEMORY_ITEM_PREVIEW_LENGTH = 100
    CONVERSATION_DISPLAY_LIMIT = 50
