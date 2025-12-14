#!/usr/bin/env python3
"""
MCP Server for Beauty Tools
Provides tools for ingredient analysis, product compatibility, etc.
"""
import asyncio
from typing import List, Dict, Any
import json

from mcp.server import Server, NotificationOptions
from mcp.server.models import InitializationOptions
import mcp.server.stdio
from pydantic import BaseModel

# Initialize MCP server
app = Server("beauty-tools-server")

class IngredientAnalysisRequest(BaseModel):
    ingredients: List[str]

class ProductCompatibilityRequest(BaseModel):
    product_a: Dict[str, Any]
    product_b: Dict[str, Any]

@app.list_tools()
async def handle_list_tools() -> List[Dict]:
    """List available beauty tools"""
    return [
        {
            "name": "analyze_ingredients",
            "description": "Analyze skincare ingredients for safety, compatibility, and effectiveness",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "ingredients": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of ingredients to analyze"
                    }
                },
                "required": ["ingredients"]
            }
        },
        {
            "name": "check_product_compatibility",
            "description": "Check if two skincare products are compatible",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "product_a": {
                        "type": "object",
                        "description": "First product details"
                    },
                    "product_b": {
                        "type": "object",
                        "description": "Second product details"
                    }
                },
                "required": ["product_a", "product_b"]
            }
        },
        {
            "name": "suggest_routine_order",
            "description": "Suggest optimal application order for skincare products",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "products": {
                        "type": "array",
                        "items": {"type": "object"},
                        "description": "List of products to arrange in routine"
                    }
                },
                "required": ["products"]
            }
        },
        {
            "name": "get_ingredient_safety",
            "description": "Get safety information for specific ingredients",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "ingredient": {
                        "type": "string",
                        "description": "Ingredient name"
                    }
                },
                "required": ["ingredient"]
            }
        }
    ]

@app.call_tool()
async def handle_call_tool(name: str, arguments: Dict[str, Any]) -> Dict:
    """Handle tool execution requests"""
    
    if name == "analyze_ingredients":
        return await analyze_ingredients(arguments)
    
    elif name == "check_product_compatibility":
        return await check_product_compatibility(arguments)
    
    elif name == "suggest_routine_order":
        return await suggest_routine_order(arguments)
    
    elif name == "get_ingredient_safety":
        return await get_ingredient_safety(arguments)
    
    else:
        raise ValueError(f"Unknown tool: {name}")

async def analyze_ingredients(arguments: Dict) -> Dict:
    """Analyze list of ingredients"""
    ingredients = arguments.get("ingredients", [])
    
    # In production, this would query a real database
    # For demo, return simulated analysis
    
    analysis = {
        "safe_ingredients": [],
        "potential_irritants": [],
        "incompatible_pairs": [],
        "recommended_combinations": [],
        "overall_safety": "good",
        "notes": []
    }
    
    # Simple rule-based analysis for demo
    irritants = ["alcohol", "fragrance", "essential oils"]
    for ingredient in ingredients:
        ingredient_lower = ingredient.lower()
        
        if any(irritant in ingredient_lower for irritant in irritants):
            analysis["potential_irritants"].append(ingredient)
            analysis["notes"].append(f"{ingredient} may cause irritation for sensitive skin")
        else:
            analysis["safe_ingredients"].append(ingredient)
    
    # Check for incompatible pairs (simplified)
    if "retinol" in [i.lower() for i in ingredients] and "vitamin c" in [i.lower() for i in ingredients]:
        analysis["incompatible_pairs"].append(("retinol", "vitamin c"))
        analysis["notes"].append("Retinol and Vitamin C may cause irritation when used together")
    
    return {
        "content": [
            {
                "type": "text",
                "text": json.dumps(analysis, indent=2)
            }
        ]
    }

async def check_product_compatibility(arguments: Dict) -> Dict:
    """Check if two products are compatible"""
    product_a = arguments.get("product_a", {})
    product_b = arguments.get("product_b", {})
    
    # Simplified compatibility check
    compatible = True
    issues = []
    
    # Check pH compatibility
    ph_a = product_a.get("ph", 7)
    ph_b = product_b.get("ph", 7)
    
    if abs(ph_a - ph_b) > 2:
        compatible = False
        issues.append(f"pH mismatch: {ph_a} vs {ph_b}")
    
    # Check active ingredient conflicts
    actives_a = set(product_a.get("active_ingredients", []))
    actives_b = set(product_b.get("active_ingredients", []))
    
    conflicting_actives = {"retinol", "vitamin c", "aha", "bha"}
    conflict = actives_a.intersection(actives_b).intersection(conflicting_actives)
    if conflict:
        compatible = False
        issues.append(f"Conflicting active ingredients: {', '.join(conflict)}")
    
    return {
        "content": [
            {
                "type": "text",
                "text": json.dumps({
                    "compatible": compatible,
                    "issues": issues,
                    "recommendation": "Use at different times of day" if not compatible else "Safe to use together"
                }, indent=2)
            }
        ]
    }

async def suggest_routine_order(arguments: Dict) -> Dict:
    """Suggest optimal routine order"""
    products = arguments.get("products", [])
    
    # Sort by product type (simplified)
    product_types = {
        "cleanser": 1,
        "toner": 2,
        "serum": 3,
        "treatment": 4,
        "moisturizer": 5,
        "sunscreen": 6,
        "mask": 7
    }
    
    sorted_products = sorted(
        products,
        key=lambda p: product_types.get(p.get("type", "").lower(), 99)
    )
    
    return {
        "content": [
            {
                "type": "text",
                "text": f"Suggested application order:\n" + 
                       "\n".join([f"{i+1}. {p.get('name', 'Product')} ({p.get('type', 'unknown')})" 
                                 for i, p in enumerate(sorted_products)])
            }
        ]
    }

async def get_ingredient_safety(arguments: Dict) -> Dict:
    """Get safety information for ingredient"""
    ingredient = arguments.get("ingredient", "").lower()
    
    # Simplified safety database
    safety_db = {
        "hyaluronic acid": {
            "safety": "Excellent",
            "rating": 1,
            "concerns": "None",
            "usage": "Suitable for all skin types",
            "concentration": "0.1-2%"
        },
        "retinol": {
            "safety": "Good (with caution)",
            "rating": 2,
            "concerns": "Irritation, photosensitivity",
            "usage": "Start with low concentration, use at night",
            "concentration": "0.01-1%"
        },
        "niacinamide": {
            "safety": "Excellent",
            "rating": 1,
            "concerns": "None at appropriate concentrations",
            "usage": "Suitable for all skin types",
            "concentration": "2-10%"
        }
    }
    
    info = safety_db.get(ingredient, {
        "safety": "Unknown",
        "rating": 3,
        "concerns": "No data available",
        "usage": "Consult dermatologist",
        "concentration": "Unknown"
    })
    
    return {
        "content": [
            {
                "type": "text",
                "text": json.dumps(info, indent=2)
            }
        ]
    }

async def main():
    """Run the MCP server"""
    print("🚀 Starting Beauty Tools MCP Server...")
    print("📡 Server ready. Connect via stdio transport.")
    
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="beauty-tools",
                server_version="1.0.0"
            )
        )

if __name__ == "__main__":
    asyncio.run(main()) 