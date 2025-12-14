"""Product recommendations module"""
import streamlit as st
from typing import List, Dict

class RecommendationManager:
    """Manages product recommendations"""
    
    def __init__(self):
        self.products = self._load_products()
    
    def _load_products(self) -> List[Dict]:
        """Load product database"""
        return [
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
    
    def get_recommendations(self, profile: Dict, filters: Dict = None) -> List[Dict]:
        """Get product recommendations based on profile and filters"""
        if filters is None:
            filters = {}
        
        skin_type = profile.get('skin_type', '').lower() if profile.get('skin_type') else ''
        budget = profile.get('budget', '$$')
        
        # Filter products
        filtered = []
        for product in self.products:
            # Check skin type compatibility
            if skin_type and skin_type not in ["select", ""] and skin_type not in product["skin_type"]:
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
    
    def display_recommendations(self, products: List[Dict], profile: Dict):
        """Display product recommendations"""
        if not products:
            st.info("No products found matching your criteria.")
            return
        
        st.write(f"**Found {len(products)} products for your {profile.get('skin_type', '')} skin:**")
        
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
                            if 'product_cart' not in st.session_state:
                                st.session_state.product_cart = []
                            st.session_state.product_cart.append(product)
                            st.success(f"Added {product['name']} to cart!")
                    
                    with col_act2:
                        if st.button("💾 Save", key=f"save_{product['name']}"):
                            st.info(f"Saved {product['name']} to your favorites!")
                
                st.divider()
    
    def render_recommendations_tab(self, profile: Dict):
        """Render product recommendations tab"""
        st.markdown('<h2 class="sub-header">🛍️ Personalized Recommendations</h2>', unsafe_allow_html=True)
        
        if not profile.get('skin_type'):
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
                filters = {
                    "category": category if category != "All" else None,
                    "price_range": price_range,
                    "min_rating": rating
                }
                
                recommendations = self.get_recommendations(profile, filters)
                self.display_recommendations(recommendations, profile)