import streamlit as st
import time
from datetime import datetime, timedelta
from typing import List
from .settings import Settings

class RateLimiter:
    """Simple rate limiting for the Memory Demo."""
    
    def __init__(self):
        self.settings = Settings()
        self._initialize_session_state()
    
    def _initialize_session_state(self):
        """Initialize rate limiting session state."""
        if 'request_timestamps' not in st.session_state:
            st.session_state.request_timestamps = []
        if 'last_request_time' not in st.session_state:
            st.session_state.last_request_time = 0
    
    def can_make_request(self) -> bool:
        """Check if user can make a request."""
        current_time = time.time()
        
        # Check cooldown period
        time_since_last = current_time - st.session_state.last_request_time
        if time_since_last < self.settings.COOLDOWN_SECONDS:
            return False
        
        # Clean old timestamps (older than 1 hour)
        hour_ago = current_time - 3600
        st.session_state.request_timestamps = [
            ts for ts in st.session_state.request_timestamps 
            if ts > hour_ago
        ]
        
        # Check hourly limit
        if len(st.session_state.request_timestamps) >= self.settings.MAX_REQUESTS_PER_HOUR:
            return False
        
        # Check per-minute limit
        minute_ago = current_time - 60
        recent_requests = [
            ts for ts in st.session_state.request_timestamps 
            if ts > minute_ago
        ]
        
        if len(recent_requests) >= self.settings.MAX_REQUESTS_PER_MINUTE:
            return False
        
        return True
    
    def record_request(self):
        """Record a successful request."""
        current_time = time.time()
        st.session_state.request_timestamps.append(current_time)
        st.session_state.last_request_time = current_time
    
    def time_until_reset(self) -> float:
        """Get seconds until user can make another request."""
        current_time = time.time()
        time_since_last = current_time - st.session_state.last_request_time
        
        if time_since_last < self.settings.COOLDOWN_SECONDS:
            return self.settings.COOLDOWN_SECONDS - time_since_last
        
        return 0
    
    def get_usage_stats(self) -> dict:
        """Get current usage statistics."""
        current_time = time.time()
        minute_ago = current_time - 60
        hour_ago = current_time - 3600
        
        # Clean old timestamps
        st.session_state.request_timestamps = [
            ts for ts in st.session_state.request_timestamps 
            if ts > hour_ago
        ]
        
        recent_minute = len([
            ts for ts in st.session_state.request_timestamps 
            if ts > minute_ago
        ])
        
        recent_hour = len(st.session_state.request_timestamps)
        
        return {
            'requests_this_minute': recent_minute,
            'requests_this_hour': recent_hour,
            'max_per_minute': self.settings.MAX_REQUESTS_PER_MINUTE,
            'max_per_hour': self.settings.MAX_REQUESTS_PER_HOUR,
            'seconds_until_next': self.time_until_reset()
        }
