"""Analytics module"""
import streamlit as st
from typing import Dict

class AnalyticsManager:
    """Manages analytics and dashboard"""
    
    def render_analytics_tab(self):
        """Render analytics dashboard"""
        st.markdown('<h2 class="sub-header">📊 AI Assistant Analytics</h2>', unsafe_allow_html=True)
        
        # Simple analytics
        st.subheader("📈 Usage Statistics")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Queries Processed", st.session_state.analytics['queries_processed'])
        with col2:
            st.metric("Products Recommended", st.session_state.analytics['products_recommended'])
        with col3:
            st.metric("Routines Created", st.session_state.analytics['routines_created'])
        with col4:
            cart_count = len(st.session_state.get('product_cart', []))
            st.metric("Products in Cart", cart_count)
        
        # User Profile Summary
        self._render_profile_summary()
        
        # Activity Log
        self._render_activity_log()
    
    def _render_profile_summary(self):
        """Render user profile summary"""
        st.subheader("👤 Profile Summary")
        profile = st.session_state.user_profile
        
        col_a, col_b = st.columns(2)
        with col_a:
            st.write(f"**Skin Type:** {profile['skin_type'] or 'Not set'}")
            st.write(f"**Age:** {profile['age'] or 'Not set'}")
            st.write(f"**Budget:** {profile['budget']}")
        
        with col_b:
            concerns = profile['concerns']
            st.write(f"**Concerns:** {', '.join(concerns) if concerns else 'None specified'}")
            st.write(f"**Saved Routines:** {len(st.session_state.get('saved_routines', []))}")
            st.write(f"**Chat History:** {len(st.session_state.get('messages', []))} messages")
    
    def _render_activity_log(self):
        """Render recent activity log"""
        st.subheader("📝 Recent Activity")
        messages = st.session_state.get('messages', [])
        if messages:
            for i, msg in enumerate(messages[-5:]):
                role = "👤 You" if msg["role"] == "user" else "🤖 AI"
                st.write(f"{role}: {msg['content'][:100]}...")
        else:
            st.info("No activity yet. Start chatting!")