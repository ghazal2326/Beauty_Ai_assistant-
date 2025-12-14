"""Main assistant class that integrates all modules"""
import streamlit as st
import random

# Import from the same modules package
from .profile import ProfileManager
from .knowledge_base import BeautyKnowledgeBase
from .chat import ChatManager
from .recommendations import RecommendationManager
from .routines import RoutineManager
from .analytics import AnalyticsManager

class BeautyAIAssistant:
    """Main AI Assistant class that integrates all modules"""
    
    def __init__(self):
        # Initialize managers
        self.profile_manager = ProfileManager()
        self.knowledge_base = BeautyKnowledgeBase()
        self.chat_manager = ChatManager(self.knowledge_base)
        self.recommendation_manager = RecommendationManager()
        self.routine_manager = RoutineManager(self.knowledge_base)
        self.analytics_manager = AnalyticsManager()
    
    def render_sidebar(self):
        """Render sidebar with user profile and tools"""
        with st.sidebar:
            st.title("👤 Your Beauty Profile")
            
            # Profile Editor
            with st.expander("✏️ Edit Profile", expanded=True):
                self.profile_manager.render_profile_editor()
            
            # Quick Tools
            st.title("🛠️ Quick Tools")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("📸 Analyze Skin", use_container_width=True):
                    self._analyze_skin_image()
            
            with col2:
                if st.button("🧪 Check Ingredients", use_container_width=True):
                    self._check_ingredients()
            
            # Daily Beauty Tip
            st.markdown("---")
            st.markdown('<div class="beauty-tip">', unsafe_allow_html=True)
            st.subheader("💡 Daily Beauty Tip")
            tips = [
                "Apply sunscreen even on cloudy days!",
                "Double cleanse at night to remove all makeup.",
                "Exfoliate 2-3 times per week for glowing skin.",
                "Don't forget your neck when applying skincare.",
                "Store vitamin C products in a cool, dark place."
            ]
            st.write(random.choice(tips))
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Analytics
            st.title("📊 Your Stats")
            st.metric("Queries", st.session_state.analytics['queries_processed'])
            st.metric("Products", st.session_state.analytics['products_recommended'])
            st.metric("Routines", st.session_state.analytics['routines_created'])
    
    def _analyze_skin_image(self):
        """Analyze skin image"""
        st.info("📸 Skin Analysis Feature")
        st.write("This feature would analyze skin images to identify concerns like:")
        st.write("- Acne and blemishes")
        st.write("- Pigmentation and dark spots")
        st.write("- Wrinkles and fine lines")
        st.write("- Redness and inflammation")
        st.write("- Pore size and texture")
        
        uploaded_file = st.file_uploader("Upload a skin photo", type=['jpg', 'jpeg', 'png'])
        if uploaded_file:
            st.image(uploaded_file, caption="Your skin photo", width=300)
            st.success("✅ Image uploaded successfully!")
            st.write("**Simulated Analysis:**")
            st.write("- Skin tone: Medium")
            st.write("- Concerns: Mild redness, few visible pores")
            st.write("- Hydration level: Good")
            st.write("- Recommendation: Use calming ingredients like centella asiatica")
    
    def _check_ingredients(self):
        """Check ingredients"""
        st.info("🧪 Ingredient Analysis")
        ingredients = st.text_area(
            "Enter ingredients (comma separated):",
            "hyaluronic acid, niacinamide, retinol, fragrance, alcohol"
        )
        
        if st.button("Analyze Ingredients"):
            ingredient_list = [i.strip() for i in ingredients.split(",")]
            
            st.write("**Analysis Results:**")
            
            # Simple analysis
            good = ["hyaluronic acid", "niacinamide", "ceramides", "peptides"]
            caution = ["retinol", "aha", "bha", "vitamin c"]
            avoid = ["fragrance", "alcohol", "essential oils", "sulfates"]
            
            st.write("✅ **Generally Safe:**")
            safe_ingredients = [i for i in ingredient_list if any(g in i.lower() for g in good)]
            if safe_ingredients:
                for ing in safe_ingredients:
                    st.write(f"  - {ing}")
            else:
                st.write("  None found")
            
            st.write("⚠️ **Use with Caution:**")
            caution_ingredients = [i for i in ingredient_list if any(c in i.lower() for c in caution)]
            if caution_ingredients:
                for ing in caution_ingredients:
                    st.write(f"  - {ing} (start slow, patch test)")
            else:
                st.write("  None found")
            
            st.write("❌ **Potentially Problematic:**")
            avoid_ingredients = [i for i in ingredient_list if any(a in i.lower() for a in avoid)]
            if avoid_ingredients:
                for ing in avoid_ingredients:
                    st.write(f"  - {ing} (may cause irritation)")
            else:
                st.write("  None found")
    
    def render_main_chat(self):
        """Render main chat interface"""
        st.markdown('<h1 class="main-header">💄 AI Beauty Assistant</h1>', unsafe_allow_html=True)
        
        # Get current profile
        profile = self.profile_manager.get_profile()
        
        # Create tabs for different functionalities
        tab1, tab2, tab3, tab4 = st.tabs([
            "💬 Chat Assistant", 
            "🛍️ Recommendations", 
            "📋 Routine Planner",
            "📊 Analytics"
        ])
        
        with tab1:
            self.chat_manager.render_chat_tab(profile)
        
        with tab2:
            self.recommendation_manager.render_recommendations_tab(profile)
        
        with tab3:
            self.routine_manager.render_routine_tab(profile)
        
        with tab4:
            self.analytics_manager.render_analytics_tab()
    
    def run(self):
        """Run the application"""
        try:
            # Sidebar
            self.render_sidebar()
            
            # Main content
            self.render_main_chat()
            
        except Exception as e:
            st.error(f"Application error: {str(e)}")
            st.exception(e)