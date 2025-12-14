"""Helper functions and utilities"""
import streamlit as st
from typing import List, Dict, Any

def format_price_range(min_price: float, max_price: float) -> str:
    """Format price range for display"""
    if min_price == max_price:
        return f"${min_price:.2f}"
    return f"${min_price:.2f} - ${max_price:.2f}"

def get_budget_level(budget: str) -> int:
    """Convert budget string to level"""
    budget_levels = {"$": 1, "$$": 2, "$$$": 3, "$$$$": 4}
    return budget_levels.get(budget, 2)

def validate_skin_type(skin_type: str) -> bool:
    """Validate if skin type is valid"""
    valid_types = ["dry", "oily", "combination", "normal", "sensitive"]
    return skin_type.lower() in valid_types if skin_type else False

def calculate_routine_time(steps: List[str]) -> int:
    """Calculate approximate time for routine in minutes"""
    # Base time per step
    step_times = {
        "cleanse": 1,
        "double cleanse": 2,
        "tone": 0.5,
        "serum": 0.5,
        "moisturize": 0.5,
        "sunscreen": 0.5,
        "mask": 15,
        "exfoliate": 2,
        "treatment": 1
    }
    
    total = 0
    for step in steps:
        step_lower = step.lower()
        for key, time in step_times.items():
            if key in step_lower:
                total += time
                break
    
    return max(5, total)  # Minimum 5 minutes