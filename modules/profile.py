"""Profile management module"""
import streamlit as st
from typing import Dict, List

class ProfileManager:
    """Manages user profile and preferences"""
    
    def __init__(self):
        self.initialize_session_state()
    
    def initialize_session_state(self):
        """Initialize all session state variables"""
        default_state = {
            'messages': [],
            'user_profile': {
                'skin_type': None,
                'concerns': [],
                'age': None,
                'budget': '$$',
                'allergies': [],
                'skin_tone': None,
                'climate': None,
                'routine_complexity': 'moderate'
            },
            'chat_history': [],
            'agent_responses': [],
            'product_cart': [],
            'saved_routines': [],
            'analytics': {
                'queries_processed': 0,
                'products_recommended': 0,
                'routines_created': 0
            }
        }
        
        for key, value in default_state.items():
            if key not in st.session_state:
                st.session_state[key] = value
    
    def get_profile(self) -> Dict:
        """Get current user profile"""
        return st.session_state.user_profile
    
    def update_profile(self, updates: Dict):
        """Update user profile"""
        st.session_state.user_profile.update(updates)
    
    def render_profile_editor(self):
        """Render profile editing interface"""
        profile = self.get_profile()
        
        # Skin Type
        skin_types = ["Dry", "Oily", "Combination", "Normal", "Sensitive"]
        
        # Handle the case where skin_type might be None or empty
        current_value = profile['skin_type']
        
        # Set default index
        if current_value and current_value in skin_types:
            current_index = skin_types.index(current_value)
            select_index = current_index + 1  # +1 for "Select" option
        else:
            select_index = 0
            current_value = "Select"
        
        # Skin type selector
        new_skin_type = st.selectbox(
            "Skin Type",
            ["Select"] + skin_types,
            index=select_index
        )
        
        # Only update if a valid skin type is selected
        if new_skin_type != "Select":
            profile['skin_type'] = new_skin_type
        
        # Concerns
        concerns_options = [
            "Acne", "Aging/Wrinkles", "Dark Spots", "Redness", 
            "Dryness", "Oiliness", "Large Pores", "Sensitivity",
            "Dullness", "Dark Circles", "Sun Damage"
        ]
        profile['concerns'] = st.multiselect(
            "Primary Concerns",
            concerns_options,
            default=profile['concerns']
        )
        
        # Age
        profile['age'] = st.slider("Age", 10, 80, profile['age'] or 25)
        
        # Budget
        profile['budget'] = st.select_slider(
            "Budget Range",
            options=["$", "$$", "$$$", "$$$$"],
            value=profile['budget']
        )
        
        # Save button
        if st.button("💾 Save Profile", use_container_width=True):
            self.update_profile(profile)
            st.success("Profile saved! Now you'll get personalized advice.")
            st.rerun()