"""Skincare routine planner module"""
import streamlit as st
from datetime import datetime
from typing import Dict, List

class RoutineManager:
    """Manages skincare routine planning"""
    
    def __init__(self, knowledge_base):
        self.knowledge_base = knowledge_base
    
    def create_skincare_routine(self, profile: Dict, params: Dict) -> Dict:
        """Create personalized skincare routine"""
        skin_type = profile.get('skin_type', '').lower() if profile.get('skin_type') else ''
        
        # Step templates based on routine type
        templates = {
            "Morning": {
                "Simple": ["Cleanse", "Moisturize", "Sunscreen"],
                "Moderate": ["Cleanse", "Tone", "Serum", "Moisturize", "Sunscreen"],
                "Advanced": ["Cleanse", "Tone", "Eye Serum", "Treatment Serum", "Moisturizer", "Face Oil", "Sunscreen"]
            },
            "Evening": {
                "Simple": ["Double Cleanse", "Moisturize"],
                "Moderate": ["Double Cleanse", "Tone", "Treatment", "Moisturize", "Eye Cream"],
                "Advanced": ["Oil Cleanse", "Water Cleanse", "Tone", "Exfoliate", "Treatment Serum", "Moisturizer", "Face Oil", "Eye Cream", "Lip Treatment"]
            }
        }
        
        # Get appropriate steps
        routine_type = params['routine_type']
        complexity = params['complexity'].split(" ")[0]  # Get "Simple", "Moderate", or "Advanced"
        
        if routine_type in ["Morning", "Evening"]:
            steps = templates[routine_type].get(complexity, templates[routine_type]["Moderate"])
        elif routine_type == "Weekly":
            steps = [
                "Monday: Exfoliation + Hydrating Mask",
                "Wednesday: Vitamin C Boost + Sheet Mask", 
                "Friday: Clay Mask + Retinol Treatment",
                "Sunday: Rest Day (Simple Cleansing + Moisturizing)"
            ]
        else:  # Complete Daily
            steps = [
                "🌅 Morning: Cleanse → Tone → Vitamin C → Moisturize → Sunscreen",
                "🌙 Evening: Double Cleanse → Tone → Treatment → Moisturize → Eye Cream",
                "📅 Weekly: Exfoliate (2x) → Mask (1-2x) → Rest (1 day)"
            ]
        
        # Skin-specific recommendations
        skin_recommendations = {
            "dry": {
                "cleanser": "Cream or milk cleanser",
                "moisturizer": "Rich cream with ceramides",
                "treatment": "Hyaluronic acid serum",
                "tip": "Apply products to damp skin for better absorption"
            },
            "oily": {
                "cleanser": "Gel or foaming cleanser",
                "moisturizer": "Oil-free gel moisturizer", 
                "treatment": "Niacinamide or salicylic acid",
                "tip": "Don't skip moisturizer - hydration helps regulate oil"
            },
            "combination": {
                "cleanser": "Balancing gel cleanser",
                "moisturizer": "Lightweight lotion",
                "treatment": "Hyaluronic acid for cheeks, niacinamide for T-zone",
                "tip": "Zone treatment - different products for different areas"
            },
            "sensitive": {
                "cleanser": "Fragrance-free cream cleanser",
                "moisturizer": "Soothing cream with ceramides",
                "treatment": "Centella asiatica or oat extract",
                "tip": "Patch test everything and introduce slowly"
            },
            "normal": {
                "cleanser": "Gentle cream or gel cleanser",
                "moisturizer": "Balanced moisturizer",
                "treatment": "Vitamin C or peptides",
                "tip": "Focus on prevention and maintenance"
            }
        }
        
        skin_rec = skin_recommendations.get(skin_type, skin_recommendations["normal"])
        
        # Build routine description
        routine = f"""## **{routine_type} Skincare Routine for {profile.get('skin_type', 'Your')} Skin**
        
**Complexity:** {params['complexity']}
**Time Required:** {params['time_available']} minutes
**Focus Areas:** {', '.join(params['focus_areas']) or 'General maintenance'}
        
### **Step-by-Step:**"""
        
        for i, step in enumerate(steps, 1):
            routine += f"\n{i}. **{step}**"
            if step.lower() in ["cleanse", "double cleanse"]:
                routine += f" → Use: {skin_rec['cleanser']}"
            elif "moisturiz" in step.lower():
                routine += f" → Use: {skin_rec['moisturizer']}"
            elif "serum" in step.lower() or "treatment" in step.lower():
                routine += f" → Use: {skin_rec['treatment']}"
        
        routine += f"""
        
### **💡 Personalized Tips for {profile.get('skin_type', 'Your')} Skin:**
• {skin_rec['tip']}
• Apply products from thinnest to thickest consistency
• Wait 30-60 seconds between layers
• Always use SPF 30+ in morning routines
• Listen to your skin - adjust based on how it feels
        
### **🎯 Focus Area Recommendations:**"""
        
        focus_tips = {
            "Hydration": "Layer hydrating toners and serums under moisturizer",
            "Anti-aging": "Retinol at night, Vitamin C in morning, peptides daily",
            "Acne Control": "Salicylic acid for pores, benzoyl peroxide for active acne",
            "Brightening": "Vitamin C in AM, niacinamide or azelaic acid in PM",
            "Calming": "Centella asiatica, oat extract, panthenol",
            "Exfoliation": "Chemical exfoliants (AHA/BHA) 2-3x weekly",
            "Barrier Repair": "Ceramides, cholesterol, fatty acids in moisturizer"
        }
        
        for focus in params['focus_areas']:
            if focus in focus_tips:
                routine += f"\n• **{focus}:** {focus_tips[focus]}"
        
        routine += """
        
### **📋 Product Recommendations:**
• **Cleanser:** Look for gentle, pH-balanced formulas
• **Moisturizer:** Match to your skin type and climate
• **Sunscreen:** SPF 30+ broad spectrum, daily use
• **Treatment:** Start slow, one active at a time
        
**Remember:** Consistency is more important than complexity. Stick with your routine for 6-8 weeks to see results."""
        
        return {
            "routine": routine,
            "created_at": datetime.now().isoformat(),
            "parameters": params
        }
    
    def display_routine(self, routine: Dict):
        """Display skincare routine"""
        st.markdown("### Your Personalized Routine")
        st.markdown(routine["routine"])
        
        # Save routine option
        if st.button("💾 Save This Routine", key="save_routine"):
            if 'saved_routines' not in st.session_state:
                st.session_state.saved_routines = []
            st.session_state.saved_routines.append(routine)
            st.success("Routine saved to your profile!")
    
    def render_routine_tab(self, profile: Dict):
        """Render skincare routine planner tab"""
        st.markdown('<h2 class="sub-header">📋 Skincare Routine Planner</h2>', unsafe_allow_html=True)
        
        if not profile.get('skin_type'):
            st.warning("Please set your skin type in the profile to create a personalized routine!")
            return
        
        # Routine creation
        col1, col2 = st.columns(2)
        
        with col1:
            routine_type = st.selectbox(
                "Routine Type",
                ["Morning", "Evening", "Weekly", "Complete Daily"]
            )
            
            complexity = st.select_slider(
                "Complexity",
                options=["Simple (3-4 steps)", "Moderate (5-6 steps)", "Advanced (7+ steps)"],
                value="Moderate (5-6 steps)"
            )
        
        with col2:
            focus_areas = st.multiselect(
                "Focus Areas",
                ["Hydration", "Anti-aging", "Acne Control", "Brightening", "Calming", "Exfoliation", "Barrier Repair"]
            )
            
            time_available = st.slider("Time Available (minutes)", 5, 60, 15)
        
        if st.button("✨ Create Personalized Routine", use_container_width=True):
            with st.spinner("Creating your personalized routine..."):
                params = {
                    "routine_type": routine_type,
                    "complexity": complexity,
                    "focus_areas": focus_areas,
                    "time_available": time_available
                }
                
                routine = self.create_skincare_routine(profile, params)
                self.display_routine(routine)
                
                # Update analytics
                st.session_state.analytics['routines_created'] += 1