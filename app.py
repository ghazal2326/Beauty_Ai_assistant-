import streamlit as st
import asyncio
import random
from datetime import datetime
from typing import Dict, List
from PIL import Image

# Set page config
st.set_page_config(
    page_title="💄 AI Beauty Assistant",
    page_icon="💅",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.8rem;
        background: linear-gradient(45deg, #FF6B8B, #FFA8B8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .sub-header {
        color: #4A4A4A;
        border-left: 4px solid #FF6B8B;
        padding-left: 1rem;
        margin: 1.5rem 0;
    }
    .stButton button {
        background: linear-gradient(45deg, #FF6B8B, #FFA8B8);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1.5rem;
        font-weight: 600;
    }
    .product-card {
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #E0E0E0;
        margin-bottom: 1rem;
        background: white;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    .agent-response {
        background: #F8F9FA;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #FF6B8B;
        margin: 1rem 0;
    }
    .beauty-tip {
        background: linear-gradient(135deg, #FFEFF2 0%, #FFD6E0 100%);
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #FF6B8B;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

class BeautyAIAssistant:
    def __init__(self):
        self.initialize_session_state()
        self.initialize_beauty_knowledge()
    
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
    
    def initialize_beauty_knowledge(self):
        """Initialize beauty knowledge base"""
        self.beauty_knowledge = {
            "skin_types": {
                "dry": {
                    "description": "Skin feels tight, may have flakiness or rough texture",
                    "recommended_ingredients": ["Hyaluronic Acid", "Ceramides", "Squalane", "Glycerin"],
                    "avoid": ["Alcohol", "Fragrance", "Strong detergents"],
                    "routine_tips": "Use cream cleansers, layer hydration, avoid hot water"
                },
                "oily": {
                    "description": "Shiny appearance, enlarged pores, prone to acne",
                    "recommended_ingredients": ["Niacinamide", "Salicylic Acid", "Zinc", "Retinol"],
                    "avoid": ["Heavy oils", "Comedogenic ingredients"],
                    "routine_tips": "Use gel cleansers, oil-free products, regular exfoliation"
                },
                "combination": {
                    "description": "Oily T-zone, dry cheeks",
                    "recommended_ingredients": ["Hyaluronic Acid", "Niacinamide", "AHA", "Centella Asiatica"],
                    "avoid": ["Extremely drying or heavy products"],
                    "routine_tips": "Zone treatment, use different products for different areas"
                },
                "sensitive": {
                    "description": "Prone to redness, irritation, reacts easily",
                    "recommended_ingredients": ["Ceramides", "Centella Asiatica", "Oat Extract", "Panthenol"],
                    "avoid": ["Fragrance", "Alcohol", "Essential oils", "Strong acids"],
                    "routine_tips": "Patch test everything, keep routine simple, avoid frequent changes"
                },
                "normal": {
                    "description": "Well-balanced, not too oily or dry",
                    "recommended_ingredients": ["Vitamin C", "Retinol", "Peptides", "Antioxidants"],
                    "avoid": ["Over-exfoliation", "Harsh products"],
                    "routine_tips": "Maintain with consistent routine, focus on prevention"
                }
            },
            "ingredients": {
                "hyaluronic acid": {"function": "Hydration", "benefits": ["Plumping", "Moisture retention"], "skin_types": ["All"]},
                "niacinamide": {"function": "Barrier repair", "benefits": ["Oil control", "Pore refinement", "Redness reduction"], "skin_types": ["All"]},
                "retinol": {"function": "Anti-aging", "benefits": ["Wrinkle reduction", "Cell turnover", "Texture improvement"], "skin_types": ["Oily", "Combination", "Normal"]},
                "vitamin c": {"function": "Brightening", "benefits": ["Dark spot reduction", "Antioxidant protection", "Collagen production"], "skin_types": ["All"]},
                "salicylic acid": {"function": "Exfoliation", "benefits": ["Acne treatment", "Pore cleansing", "Blackhead removal"], "skin_types": ["Oily", "Combination", "Acne-prone"]},
                "ceramides": {"function": "Barrier repair", "benefits": ["Moisture retention", "Skin protection", "Redness reduction"], "skin_types": ["Dry", "Sensitive", "All"]}
            },
            "common_queries": {
                "best serum for dry skin": "For dry skin, look for serums with hyaluronic acid, ceramides, and squalane. These ingredients attract and retain moisture. Apply to damp skin for better absorption.",
                "morning routine": "A basic morning routine: 1. Gentle cleanser 2. Vitamin C serum 3. Moisturizer 4. Sunscreen SPF 30+",
                "retinol safe for sensitive skin": "Retinol can be used on sensitive skin but start with low concentration (0.01-0.03%) and use only 2-3 times per week. Always buffer with moisturizer.",
                "affordable moisturizer": "Affordable moisturizers: CeraVe PM Facial Moisturizing Lotion, The Ordinary Natural Moisturizing Factors, Vanicream Moisturizing Skin Cream.",
                "skincare routine analysis": "To analyze your routine: 1. List all products 2. Check for ingredient conflicts 3. Ensure proper order (thinnest to thickest) 4. Note frequency of use"
            }
        }
    
    def render_sidebar(self):
        """Render sidebar with user profile and tools"""
        with st.sidebar:
            st.title("👤 Your Beauty Profile")
            
            # Profile Editor
            with st.expander("✏️ Edit Profile", expanded=True):
                self.render_profile_editor()
            
            # Quick Tools
            st.title("🛠️ Quick Tools")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("📸 Analyze Skin", use_container_width=True):
                    self.analyze_skin_image()
            
            with col2:
                if st.button("🧪 Check Ingredients", use_container_width=True):
                    self.check_ingredients()
            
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
    
    def render_profile_editor(self):
        """Render profile editing interface - FIXED VERSION"""
        profile = st.session_state.user_profile
        
        # Skin Type
        skin_types = ["Dry", "Oily", "Combination", "Normal", "Sensitive"]
        
        # Handle the case where skin_type might be None or invalid
        current_value = profile['skin_type']
        
        # Check if current value is in the list of valid skin types
        if current_value and current_value in skin_types:
            # It's a valid skin type, find its index
            current_index = skin_types.index(current_value)
            # Add 1 because the first option in selectbox will be "Select"
            select_index = current_index + 1
        else:
            # Current value is None, "Select", or invalid
            # Set to "Select" option (index 0)
            select_index = 0
        
        # Show the selectbox
        new_selection = st.selectbox(
            "Skin Type",
            ["Select"] + skin_types,
            index=select_index
        )
        
        # Only update the profile if a valid skin type is selected (not "Select")
        if new_selection != "Select":
            profile['skin_type'] = new_selection
        else:
            # If "Select" is chosen, set to None
            profile['skin_type'] = None
        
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
            st.success("Profile saved! Now you'll get personalized advice.")
            st.rerun()
    
    def render_main_chat(self):
        """Render main chat interface"""
        st.markdown('<h1 class="main-header">💄 AI Beauty Assistant</h1>', unsafe_allow_html=True)
        
        # Create tabs for different functionalities
        tab1, tab2, tab3, tab4 = st.tabs([
            "💬 Chat Assistant", 
            "🛍️ Recommendations", 
            "📋 Routine Planner",
            "📊 Analytics"
        ])
        
        with tab1:
            self.render_chat_tab()
        
        with tab2:
            self.render_recommendations_tab()
        
        with tab3:
            self.render_routine_tab()
        
        with tab4:
            self.render_analytics_tab()
    
    def render_chat_tab(self):
        """Render chat tab"""
        col1, col2 = st.columns([3, 1])
        
        with col1:
            # Chat container
            chat_container = st.container(height=500)
            
            with chat_container:
                for i, message in enumerate(st.session_state.messages):
                    if message["role"] == "user":
                        st.chat_message("user").write(message["content"])
                    else:
                        with st.chat_message("assistant"):
                            st.write(message["content"])
            
            # Chat input
            user_input = st.chat_input("Ask about beauty products, routines, or skin care...")
            
            if user_input:
                self.process_user_message(user_input)
        
        with col2:
            # Quick prompts
            st.subheader("💡 Try These:")
            
            quick_prompts = [
                "Best serum for my skin?",
                "Create a morning routine",
                "Is retinol safe for me?",
                "Affordable moisturizer recommendations",
                "Analyze my skincare routine"
            ]
            
            for prompt in quick_prompts:
                if st.button(prompt, key=f"quick_{prompt}", use_container_width=True):
                    self.process_user_message(prompt)
    
    async def process_user_message_async(self, user_input: str):
        """Process user message asynchronously"""
        # Track analytics
        st.session_state.analytics['queries_processed'] += 1
        
        # Add user message to UI
        st.session_state.messages.append({"role": "user", "content": user_input})
        
        # Show typing indicator
        with st.spinner("🧠 Analyzing your query..."):
            # Get actual beauty advice
            response = self.get_beauty_advice(user_input)
            
            # Add agent response
            response_data = {
                "role": "assistant",
                "content": response,
                "agent_used": ["beauty_expert"],
                "timestamp": datetime.now().isoformat()
            }
            
            st.session_state.messages.append(response_data)
            
            # Update analytics
            if any(word in user_input.lower() for word in ["product", "serum", "moisturizer", "cleanser", "sunscreen"]):
                st.session_state.analytics['products_recommended'] += 1
        
        return {"response": response, "agent_used": ["beauty_expert"]}
    
    def process_user_message(self, user_input: str):
        """Wrapper for async message processing"""
        result = asyncio.run(self.process_user_message_async(user_input))
        st.rerun()
    
    def get_beauty_advice(self, query: str) -> str:
        """Get beauty advice based on query"""
        query_lower = query.lower()
        profile = st.session_state.user_profile
        skin_type = profile.get('skin_type', '').lower() if profile.get('skin_type') else ''
        
        # Check for common queries
        for key, advice in self.beauty_knowledge["common_queries"].items():
            if key in query_lower:
                return advice
        
        # Personalized advice based on skin type
        if skin_type and skin_type in self.beauty_knowledge["skin_types"]:
            skin_info = self.beauty_knowledge["skin_types"][skin_type]
            
            if "serum" in query_lower:
                return f"""For {skin_type} skin, I recommend serums with: {', '.join(skin_info['recommended_ingredients'][:3])}.
                
**Why these work:**
- Hydrating ingredients help retain moisture
- Barrier repair ingredients strengthen skin
- Active ingredients target specific concerns

**Application tip:** Apply serum to damp skin, wait 30 seconds, then layer moisturizer on top."""

            elif "routine" in query_lower:
                return f"""For {skin_type} skin, here's a basic routine:

**Morning:**
1. Gentle cleanser (cream-based for dry, gel for oily)
2. Antioxidant serum (Vitamin C for brightening)
3. Moisturizer (lightweight for day)
4. Sunscreen SPF 30+ (non-negotiable!)

**Evening:**
1. Double cleanse (oil then water-based)
2. Treatment serum (based on your concerns)
3. Moisturizer (richer for night)
4. Optional: Eye cream

**Skin type tips:** {skin_info['routine_tips']}"""

            elif "moisturizer" in query_lower:
                budget = profile.get('budget', '$$')
                price_ranges = {
                    "$": ["CeraVe Moisturizing Cream ($15)", "The Ordinary NMF ($8)", "Vanicream ($13)"],
                    "$$": ["La Roche-Posay Toleriane ($35)", "Kiehl's Ultra Facial Cream ($32)", "First Aid Beauty Ultra Repair ($36)"],
                    "$$$": ["SkinCeuticals Triple Lipid ($130)", "Augustinus Bader The Cream ($265)", "La Mer Moisturizing Cream ($185)"]
                }
                recommendations = price_ranges.get(budget, price_ranges["$$"])
                
                return f"""For {skin_type} skin ({budget} budget), consider:
{chr(10).join(['• ' + rec for rec in recommendations])}

**Look for:** {', '.join(skin_info['recommended_ingredients'][:2])}
**Avoid:** {', '.join(skin_info['avoid'][:2])}"""

            elif "safe" in query_lower and "sensitive" in query_lower:
                return """For sensitive skin safety:
1. **Patch test:** Apply product behind ear for 48 hours
2. **Introduce slowly:** Add one new product every 2 weeks
3. **Read labels:** Avoid fragrance, alcohol, essential oils
4. **Simplify:** 3-4 product routine is often enough
5. **Listen to skin:** If it stings/burns, wash off immediately

**Safest ingredients:** Ceramides, Centella Asiatica, Oat Extract, Panthenol"""

        # General beauty advice
        advice_map = {
            "acne": "For acne: Use salicylic acid or benzoyl peroxide spot treatments. Don't pick! Consistency is key - give products 6-8 weeks.",
            "aging": "Anti-aging essentials: 1. Sunscreen daily 2. Retinol at night 3. Vitamin C in morning 4. Peptides for collagen",
            "dark spots": "For dark spots: Vitamin C in AM, niacinamide or azelaic acid. Always use SPF 30+ to prevent worsening.",
            "redness": "For redness: Centella asiatica, azelaic acid, green tea. Avoid hot water, fragrances, and over-exfoliation.",
            "pores": "For large pores: Niacinamide, salicylic acid, retinol. Use clay masks 1-2x weekly. Pore size is genetic but can appear smaller.",
            "dull": "For dull skin: Chemical exfoliation (AHA) 2-3x weekly, vitamin C daily, regular facial massage for circulation."
        }
        
        for keyword, advice in advice_map.items():
            if keyword in query_lower:
                return advice
        
        # Default response with personalized tips
        if skin_type:
            skin_info = self.beauty_knowledge["skin_types"].get(skin_type, {})
            concerns = profile.get('concerns', [])
            
            response = f"""**Beauty Advice for {skin_type.title()} Skin:**
            
Based on your profile, here are personalized recommendations:

**Key Ingredients to Look For:**
{chr(10).join(['• ' + ing for ing in skin_info.get('recommended_ingredients', [])[:3]])}

**General Tips:**
{skin_info.get('routine_tips', 'Maintain a consistent routine and listen to your skin.')}

**For your concerns ({', '.join(concerns) if concerns else 'general care'}):**
1. **Cleanse gently** - don't strip natural oils
2. **Moisturize consistently** - even oily skin needs hydration
3. **Sunscreen daily** - SPF 30+ is non-negotiable
4. **Patch test** new products before full application

What specific product or routine question do you have?"""
        else:
            response = """**General Beauty Advice:**

1. **Cleansing:** Cleanse twice daily with a gentle formula
2. **Moisturizing:** Moisturize while skin is still damp
3. **Sun Protection:** SPF 30+ every single day
4. **Consistency:** Stick with a routine for 6-8 weeks
5. **Hydration:** Drink plenty of water
6. **Patience:** Results take time

**Quick Tips:**
- Apply products from thinnest to thickest consistency
- Wait 1-2 minutes between layers
- Use separate AM and PM routines
- Listen to your skin - it will tell you what it needs

Please set up your skin profile in the sidebar for personalized advice!"""
        
        return response
    
    def render_recommendations_tab(self):
        """Render product recommendations tab"""
        st.markdown('<h2 class="sub-header">🛍️ Personalized Recommendations</h2>', unsafe_allow_html=True)
        
        if not st.session_state.user_profile['skin_type']:
            st.warning("Please set your skin type in the profile to get personalized recommendations!")
            return
        
        # Recommendation filters
        col1, col2, col3 = st.columns(3)
        with col1:
            category = st.selectbox("Category", ["All", "Cleanser", "Serum", "Moisturizer", "Sunscreen", "Mask", "Treatment"])
        with col2:
            price_range = st.slider("Price Range ($)", 0, 500, (20, 100))
        with col3:
            rating = st.slider("Minimum Rating", 3.0, 5.0, 4.0, 0.1)
        
        # Get recommendations
        if st.button("🔍 Find Recommendations", use_container_width=True):
            with st.spinner("Finding perfect products for your skin..."):
                recommendations = self.get_product_recommendations(
                    category=category if category != "All" else None,
                    price_range=price_range,
                    min_rating=rating
                )
                
                if recommendations:
                    self.display_recommendations(recommendations)
                else:
                    st.info("No products found matching your criteria.")
    
    def get_product_recommendations(self, **filters):
        """Get product recommendations"""
        skin_type = st.session_state.user_profile['skin_type'].lower()
        budget = st.session_state.user_profile['budget']
        
        # Product database
        all_products = [
            {
                "name": "CeraVe Hydrating Facial Cleanser",
                "brand": "CeraVe",
                "price": 14.99,
                "rating": 4.7,
                "category": "Cleanser",
                "skin_type": ["dry", "sensitive", "normal"],
                "key_ingredients": ["Ceramides", "Hyaluronic Acid", "Glycerin"],
                "description": "Gentle cleanser that hydrates and restores skin barrier without stripping",
                "budget": "$"
            },
            {
                "name": "The Ordinary Niacinamide 10% + Zinc 1%",
                "brand": "The Ordinary",
                "price": 5.90,
                "rating": 4.5,
                "category": "Serum",
                "skin_type": ["oily", "combination", "acne-prone"],
                "key_ingredients": ["Niacinamide", "Zinc PCA"],
                "description": "Oil control and blemish-reducing serum that refines pores",
                "budget": "$"
            },
            {
                "name": "La Roche-Posay Anthelios Melt-in Milk Sunscreen SPF 60",
                "brand": "La Roche-Posay",
                "price": 36.99,
                "rating": 4.6,
                "category": "Sunscreen",
                "skin_type": ["all"],
                "key_ingredients": ["Mexoryl XL", "Tinosorb S", "Cell-Ox Shield"],
                "description": "Broad spectrum protection, water resistant, non-greasy formula",
                "budget": "$$"
            },
            {
                "name": "SkinCeuticals C E Ferulic",
                "brand": "SkinCeuticals",
                "price": 166.00,
                "rating": 4.8,
                "category": "Serum",
                "skin_type": ["normal", "dry", "combination"],
                "key_ingredients": ["Vitamin C", "Vitamin E", "Ferulic Acid"],
                "description": "Antioxidant serum that protects against environmental damage",
                "budget": "$$$"
            },
            {
                "name": "Paula's Choice 2% BHA Liquid Exfoliant",
                "brand": "Paula's Choice",
                "price": 34.00,
                "rating": 4.7,
                "category": "Treatment",
                "skin_type": ["oily", "combination", "acne-prone"],
                "key_ingredients": ["Salicylic Acid", "Green Tea Extract"],
                "description": "Gentle exfoliant that unclogs pores and smooths skin texture",
                "budget": "$$"
            },
            {
                "name": "Kiehl's Ultra Facial Cream",
                "brand": "Kiehl's",
                "price": 32.00,
                "rating": 4.5,
                "category": "Moisturizer",
                "skin_type": ["dry", "normal", "sensitive"],
                "key_ingredients": ["Squalane", "Glacial Glycoprotein"],
                "description": "24-hour hydration that strengthens skin barrier",
                "budget": "$$"
            }
        ]
        
        # Filter products
        filtered = []
        for product in all_products:
            # Check skin type compatibility
            if skin_type not in ["select", ""] and skin_type not in product["skin_type"]:
                continue
            
            # Check category
            if filters.get("category") and filters["category"].lower() != product["category"].lower():
                continue
            
            # Check price range
            price = product["price"]
            min_price, max_price = filters.get("price_range", (0, 500))
            if not (min_price <= price <= max_price):
                continue
            
            # Check rating
            if product["rating"] < filters.get("min_rating", 0):
                continue
            
            # Check budget
            budget_levels = {"$": 1, "$$": 2, "$$$": 3, "$$$$": 4}
            product_budget = product.get("budget", "$$")
            user_budget_level = budget_levels.get(budget, 2)
            product_budget_level = budget_levels.get(product_budget, 2)
            
            # Allow products within user's budget or one level above
            if product_budget_level > user_budget_level + 1:
                continue
            
            filtered.append(product)
        
        return filtered[:6]  # Return top 6 results
    
    def display_recommendations(self, products):
        """Display product recommendations"""
        st.write(f"**Found {len(products)} products for your {st.session_state.user_profile['skin_type']} skin:**")
        
        for product in products:
            with st.container():
                col1, col2 = st.columns([1, 3])
                
                with col1:
                    # Product image placeholder with color based on category
                    colors = {
                        "Cleanser": "#FFD6E0",
                        "Serum": "#FFEFF2", 
                        "Moisturizer": "#FFD6E0",
                        "Sunscreen": "#FFEFF2",
                        "Treatment": "#FFD6E0",
                        "Mask": "#FFEFF2"
                    }
                    bg_color = colors.get(product["category"], "#FFEFF2")
                    st.markdown(f'<div style="background-color:{bg_color}; padding:20px; border-radius:10px; text-align:center;">', unsafe_allow_html=True)
                    st.write(f"**{product['category']}**")
                    st.markdown('</div>', unsafe_allow_html=True)
                
                with col2:
                    st.subheader(product["name"])
                    st.caption(f"By {product['brand']} • ${product['price']}")
                    
                    # Rating stars
                    stars = "⭐" * int(product["rating"])
                    st.write(f"{stars} ({product['rating']}/5)")
                    
                    # Key info
                    st.write(f"**Best for:** {', '.join([s.title() for s in product['skin_type']])}")
                    st.write(f"**Key Ingredients:** {', '.join(product['key_ingredients'])}")
                    st.write(f"**Description:** {product['description']}")
                    
                    # Actions
                    col_act1, col_act2 = st.columns(2)
                    with col_act1:
                        if st.button("🛒 Add to Cart", key=f"cart_{product['name']}"):
                            st.session_state.product_cart.append(product)
                            st.success(f"Added {product['name']} to cart!")
                    
                    with col_act2:
                        if st.button("💾 Save", key=f"save_{product['name']}"):
                            st.info(f"Saved {product['name']} to your favorites!")
                
                st.divider()
    
    def render_routine_tab(self):
        """Render skincare routine planner"""
        st.markdown('<h2 class="sub-header">📋 Skincare Routine Planner</h2>', unsafe_allow_html=True)
        
        if not st.session_state.user_profile['skin_type']:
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
                routine = self.create_skincare_routine(
                    routine_type=routine_type,
                    complexity=complexity,
                    focus_areas=focus_areas,
                    time_available=time_available
                )
                
                if routine:
                    self.display_routine(routine)
                    st.session_state.analytics['routines_created'] += 1
    
    def create_skincare_routine(self, **params):
        """Create personalized skincare routine"""
        profile = st.session_state.user_profile
        skin_type = profile['skin_type'].lower()
        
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
        routine = f"""## **{routine_type} Skincare Routine for {profile['skin_type']} Skin**
        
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
        
### **💡 Personalized Tips for {profile['skin_type']} Skin:**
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
    
    def display_routine(self, routine):
        """Display skincare routine"""
        st.markdown("### Your Personalized Routine")
        st.markdown(routine["routine"])
        
        # Save routine option
        if st.button("💾 Save This Routine", key="save_routine"):
            st.session_state.saved_routines.append(routine)
            st.success("Routine saved to your profile!")
    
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
            cart_count = len(st.session_state.product_cart)
            st.metric("Products in Cart", cart_count)
        
        # User Profile Summary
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
            st.write(f"**Saved Routines:** {len(st.session_state.saved_routines)}")
            st.write(f"**Chat History:** {len(st.session_state.messages)} messages")
        
        # Activity Log
        st.subheader("📝 Recent Activity")
        if st.session_state.messages:
            for i, msg in enumerate(st.session_state.messages[-5:]):
                role = "👤 You" if msg["role"] == "user" else "🤖 AI"
                st.write(f"{role}: {msg['content'][:100]}...")
        else:
            st.info("No activity yet. Start chatting!")
    
    def analyze_skin_image(self):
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
    
    def check_ingredients(self):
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

# Run the application
if __name__ == "__main__":
    # Initialize app
    app = BeautyAIAssistant()
    
    # Run app
    app.run()