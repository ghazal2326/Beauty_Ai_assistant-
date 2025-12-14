import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import json
import os
from typing import List, Dict
from loguru import logger

from config import settings

class ChromaManager:
    """Manage ChromaDB vector database for beauty knowledge"""
    
    def __init__(self):
        self.client = None
        self.collection = None
        self.embedding_model = None
        self.initialize_chroma()
    
    def initialize_chroma(self):
        """Initialize ChromaDB client and collection"""
        try:
            # Create persistent client
            self.client = chromadb.PersistentClient(
                path=settings.CHROMA_PERSIST_DIR,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            logger.info(f"ChromaDB initialized at {settings.CHROMA_PERSIST_DIR}")
            
            # Load embedding model
            self.embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
            logger.info(f"Loaded embedding model: {settings.EMBEDDING_MODEL}")
            
            # Get or create collection
            self.get_or_create_collection()
            
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {str(e)}")
            raise
    
    def get_or_create_collection(self):
        """Get existing collection or create new one"""
        try:
            self.collection = self.client.get_collection(settings.CHROMA_COLLECTION_NAME)
            logger.info(f"Loaded existing collection: {settings.CHROMA_COLLECTION_NAME}")
        except Exception as e:
            logger.info(f"Creating new collection: {settings.CHROMA_COLLECTION_NAME}")
            self.collection = self.client.create_collection(
                name=settings.CHROMA_COLLECTION_NAME,
                embedding_function=self.custom_embedding_fn,
                metadata={"hnsw:space": "cosine"}
            )
    
    def custom_embedding_fn(self, texts: List[str]) -> List[List[float]]:
        """Custom embedding function using sentence-transformers"""
        try:
            embeddings = self.embedding_model.encode(texts)
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"Embedding generation failed: {str(e)}")
            # Fallback to Chroma's default embedding
            return None
    
    def load_beauty_data(self):
        """Load all beauty data into ChromaDB"""
        logger.info("Loading beauty data into ChromaDB...")
        
        # Load data files
        products = self._load_json_file("./data/beauty_products.json")
        ingredients = self._load_json_file("./data/ingredients_knowledge_base.json")
        skin_types = self._load_json_file("./data/skin_types_profiles.json")
        
        # Prepare documents
        documents = []
        metadatas = []
        ids = []
        
        # Add products
        for i, product in enumerate(products):
            doc_text = f"""
            PRODUCT: {product['name']}
            Brand: {product['brand']}
            Category: {product['category']}
            Skin Types: {', '.join(product['skin_type'])}
            Key Ingredients: {', '.join(product['ingredients'])}
            Benefits: {product['benefits']}
            Price: ${product['price']} ({product['size']})
            Rating: {product['rating']}/5 ({product['reviews']} reviews)
            Best For: {', '.join(product['best_for'])}
            """
            documents.append(doc_text.strip())
            metadatas.append({
                "type": "product",
                "category": product["category"],
                "brand": product["brand"],
                "skin_type": product["skin_type"][0],
                "price_range": self._get_price_range(product["price"])
            })
            ids.append(f"product_{i}")
        
        # Add ingredients
        for i, ingredient in enumerate(ingredients):
            doc_text = f"""
            INGREDIENT: {ingredient['name'].title()}
            Type: {ingredient['type']}
            Function: {ingredient['function']}
            Benefits: {', '.join(ingredient['benefits'])}
            Suitable Skin Types: {ingredient['skin_types']}
            Recommended Concentration: {ingredient['concentration']}
            Compatible With: {', '.join(ingredient['compatibility'])}
            Avoid With: {', '.join(ingredient['avoid_with'])}
            Safety: {ingredient['safety']}
            Common In: {', '.join(ingredient['products'])}
            """
            documents.append(doc_text.strip())
            metadatas.append({
                "type": "ingredient",
                "name": ingredient["name"],
                "category": "ingredient"
            })
            ids.append(f"ingredient_{i}")
        
        # Add skin type profiles
        for i, skin_type in enumerate(skin_types):
            doc_text = f"""
            SKIN TYPE: {skin_type['type'].title()}
            Characteristics: {skin_type['characteristics']}
            Common Concerns: {', '.join(skin_type['concerns'])}
            Recommended Ingredients: {', '.join(skin_type['recommended_ingredients'])}
            Avoid Ingredients: {', '.join(skin_type['avoid_ingredients'])}
            Routine Tips: {skin_type['routine_tips']}
            Product Recommendations: {', '.join(skin_type['product_recommendations'])}
            """
            documents.append(doc_text.strip())
            metadatas.append({
                "type": "skin_profile",
                "skin_type": skin_type["type"],
                "category": "education"
            })
            ids.append(f"skin_type_{i}")
        
        # Add to collection
        if documents:
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            logger.success(f"Added {len(documents)} documents to ChromaDB")
            
            # Verify
            count = self.collection.count()
            logger.info(f"Collection now has {count} documents")
        else:
            logger.warning("No documents to add")
    
    def search(self, query: str, n_results: int = 5, filters: Dict = None):
        """Search the knowledge base"""
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results,
                where=filters,
                include=["documents", "metadatas", "distances"]
            )
            
            # Format results
            formatted_results = []
            for i in range(len(results['documents'][0])):
                formatted_results.append({
                    "content": results['documents'][0][i],
                    "metadata": results['metadatas'][0][i],
                    "distance": results['distances'][0][i] if results['distances'] else None,
                    "id": results['ids'][0][i]
                })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Search failed: {str(e)}")
            return []
    
    def _load_json_file(self, filepath: str) -> List[Dict]:
        """Load JSON file"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load {filepath}: {str(e)}")
            return []
    
    def _get_price_range(self, price: float) -> str:
        """Convert price to range category"""
        if price < 15:
            return "budget"
        elif price < 50:
            return "mid-range"
        elif price < 100:
            return "premium"
        else:
            return "luxury"
    
    def get_collection_info(self):
        """Get information about the collection"""
        try:
            count = self.collection.count()
            return {
                "name": settings.CHROMA_COLLECTION_NAME,
                "document_count": count,
                "path": settings.CHROMA_PERSIST_DIR
            }
        except Exception as e:
            logger.error(f"Failed to get collection info: {str(e)}")
            return {}

def main():
    """Main function to initialize and load data"""
    print("🧴 Beauty AI Assistant - Knowledge Base Setup")
    print("=" * 50)
    
    try:
        # Initialize ChromaDB
        chroma_manager = ChromaManager()
        
        # Load data
        chroma_manager.load_beauty_data()
        
        # Test search
        print("\n🔍 Testing search functionality...")
        test_results = chroma_manager.search("best serum for oily skin", n_results=2)
        
        if test_results:
            print(f"✅ Found {len(test_results)} results")
            for i, result in enumerate(test_results[:2], 1):
                print(f"\nResult {i}:")
                print(f"Type: {result['metadata'].get('type', 'N/A')}")
                print(f"Content preview: {result['content'][:100]}...")
        else:
            print("⚠️  No test results found")
        
        print("\n🎉 Knowledge base setup complete!")
        print(f"📚 Documents loaded: {chroma_manager.collection.count()}")
        
    except Exception as e:
        print(f"❌ Setup failed: {str(e)}")
        raise

if __name__ == "__main__":
    main()  