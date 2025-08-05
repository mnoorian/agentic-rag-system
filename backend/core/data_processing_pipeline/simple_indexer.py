"""Simple document indexer without LlamaIndex dependencies."""

from typing import List, Dict, Any
import weaviate
from loguru import logger


class SimpleDocument:
    """Simple document class for testing."""
    def __init__(self, text: str, metadata: Dict[str, Any] = None):
        self.text = text
        self.metadata = metadata or {}


class SimpleIndexer:
    """Simple document indexer that stores documents directly in Weaviate."""
    
    def __init__(self, weaviate_url: str, weaviate_api_key: str = None):
        self.weaviate_url = weaviate_url
        self.weaviate_api_key = weaviate_api_key
        
        # Initialize Weaviate client
        auth_config = weaviate.Auth.api_key(weaviate_api_key) if weaviate_api_key else None
        self.client = weaviate.Client(
            url=weaviate_url,
            auth_client_secret=auth_config
        )
    
    async def index_documents(self, documents: List[SimpleDocument], 
                             collection_name: str = "documents") -> str:
        """Store documents directly in Weaviate."""
        try:
            logger.info(f"Storing {len(documents)} documents in Weaviate")
            
            # Create collection if it doesn't exist
            try:
                class_schema = {
                    "class": collection_name,
                    "description": f"Class for {collection_name}",
                    "properties": [
                        {"name": "content", "dataType": ["text"]},
                        {"name": "metadata", "dataType": ["text"]},
                        {"name": "document_id", "dataType": ["text"]},
                        {"name": "chunk_id", "dataType": ["int"]},
                        {"name": "original_filename", "dataType": ["text"]}
                    ],
                    "vectorizer": "none"
                }
                self.client.schema.create_class(class_schema)
                logger.info(f"Created collection: {collection_name}")
            except Exception as e:
                logger.info(f"Collection {collection_name} already exists or error: {e}")
            
            # Store documents
            for i, doc in enumerate(documents):
                data_object = {
                    "content": doc.text,
                    "metadata": str(doc.metadata),
                    "document_id": f"{collection_name}_{i}",
                    "chunk_id": i,
                    "original_filename": doc.metadata.get("filename", "unknown")
                }
                
                try:
                    self.client.data_object.create(
                        data_object=data_object,
                        class_name=collection_name
                    )
                except Exception as e:
                    logger.warning(f"Failed to store document {i}: {e}")
                    # Continue with other documents
            
            logger.info(f"Successfully stored {len(documents)} documents in collection: {collection_name}")
            return collection_name
            
        except Exception as e:
            logger.error(f"Error storing documents: {str(e)}")
            raise
    
    async def get_collection_info(self, collection_name: str) -> dict:
        """Get information about a collection."""
        try:
            result = self.client.query.aggregate(collection_name).with_meta_count().do()
            object_count = result.get('data', {}).get('Aggregate', {}).get(collection_name, [{}])[0].get('meta', {}).get('count', 0)
            return {
                "name": collection_name,
                "object_count": object_count
            }
        except Exception as e:
            logger.error(f"Error getting collection info: {str(e)}")
            raise 