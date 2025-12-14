"""Beauty knowledge base module"""

class BeautyKnowledgeBase:
    """Knowledge base for beauty and skincare information"""
    
    def __init__(self):
        self.initialize_knowledge()
    
    def initialize_knowledge(self):
        """Initialize beauty knowledge base"""
        self.skin_types = {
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
        }
        
        self.ingredients = {
            "hyaluronic acid": {"function": "Hydration", "benefits": ["Plumping", "Moisture retention"], "skin_types": ["All"]},
            "niacinamide": {"function": "Barrier repair", "benefits": ["Oil control", "Pore refinement", "Redness reduction"], "skin_types": ["All"]},
            "retinol": {"function": "Anti-aging", "benefits": ["Wrinkle reduction", "Cell turnover", "Texture improvement"], "skin_types": ["Oily", "Combination", "Normal"]},
            "vitamin c": {"function": "Brightening", "benefits": ["Dark spot reduction", "Antioxidant protection", "Collagen production"], "skin_types": ["All"]},
            "salicylic acid": {"function": "Exfoliation", "benefits": ["Acne treatment", "Pore cleansing", "Blackhead removal"], "skin_types": ["Oily", "Combination", "Acne-prone"]},
            "ceramides": {"function": "Barrier repair", "benefits": ["Moisture retention", "Skin protection", "Redness reduction"], "skin_types": ["Dry", "Sensitive", "All"]}
        }
        
        self.common_queries = {
            "best serum for dry skin": "For dry skin, look for serums with hyaluronic acid, ceramides, and squalane. These ingredients attract and retain moisture. Apply to damp skin for better absorption.",
            "morning routine": "A basic morning routine: 1. Gentle cleanser 2. Vitamin C serum 3. Moisturizer 4. Sunscreen SPF 30+",
            "retinol safe for sensitive skin": "Retinol can be used on sensitive skin but start with low concentration (0.01-0.03%) and use only 2-3 times per week. Always buffer with moisturizer.",
            "affordable moisturizer": "Affordable moisturizers: CeraVe PM Facial Moisturizing Lotion, The Ordinary Natural Moisturizing Factors, Vanicream Moisturizing Skin Cream.",
            "skincare routine analysis": "To analyze your routine: 1. List all products 2. Check for ingredient conflicts 3. Ensure proper order (thinnest to thickest) 4. Note frequency of use"
        }
        
        self.general_advice = {
            "acne": "For acne: Use salicylic acid or benzoyl peroxide spot treatments. Don't pick! Consistency is key - give products 6-8 weeks.",
            "aging": "Anti-aging essentials: 1. Sunscreen daily 2. Retinol at night 3. Vitamin C in morning 4. Peptides for collagen",
            "dark spots": "For dark spots: Vitamin C in AM, niacinamide or azelaic acid. Always use SPF 30+ to prevent worsening.",
            "redness": "For redness: Centella asiatica, azelaic acid, green tea. Avoid hot water, fragrances, and over-exfoliation.",
            "pores": "For large pores: Niacinamide, salicylic acid, retinol. Use clay masks 1-2x weekly. Pore size is genetic but can appear smaller.",
            "dull": "For dull skin: Chemical exfoliation (AHA) 2-3x weekly, vitamin C daily, regular facial massage for circulation."
        }
    
    def get_skin_type_info(self, skin_type: str) -> dict:
        """Get information about a specific skin type"""
        skin_type = skin_type.lower()
        return self.skin_types.get(skin_type, {})
    
    def get_ingredient_info(self, ingredient: str) -> dict:
        """Get information about a specific ingredient"""
        ingredient = ingredient.lower()
        return self.ingredients.get(ingredient, {})
    
    def get_common_query_response(self, query: str) -> str:
        """Get response for common queries"""
        query = query.lower()
        for key, response in self.common_queries.items():
            if key in query:
                return response
        return None