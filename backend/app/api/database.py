"""Database status and statistics API endpoints."""

from fastapi import APIRouter, HTTPException, status
import weaviate
from loguru import logger

from backend.app.config import settings

router = APIRouter()

def get_weaviate_client():
    """Get Weaviate client instance."""
    return weaviate.Client(
        url=settings.weaviate_url,
        auth_client_secret=weaviate.Auth.api_key(settings.weaviate_api_key) if settings.weaviate_api_key else None
    )

@router.get("/status")
async def get_database_status():
    """Get overall database status and health."""
    try:
        client = get_weaviate_client()
        
        # Get meta information
        meta = client.get_meta()
        
        # Get schema
        schema = client.schema.get()
        
        # Count collections
        collections = schema.get('classes', [])
        collection_count = len(collections)
        
        # Count total objects across all collections
        total_objects = 0
        collection_stats = []
        
        for collection in collections:
            collection_name = collection.get('class')
            try:
                # Get object count for this collection using the correct API
                result = client.query.aggregate(collection_name).with_meta_count().do()
                object_count = result.get('data', {}).get('Aggregate', {}).get(collection_name, [{}])[0].get('meta', {}).get('count', 0)
                total_objects += object_count
                
                collection_stats.append({
                    "name": collection_name,
                    "object_count": object_count,
                    "properties": len(collection.get('properties', [])),
                    "vectorizer": collection.get('vectorizer', 'none'),
                    "vector_index_type": collection.get('vectorIndexType', 'none')
                })
            except Exception as e:
                logger.warning(f"Could not get stats for collection {collection_name}: {e}")
                collection_stats.append({
                    "name": collection_name,
                    "object_count": 0,
                    "properties": len(collection.get('properties', [])),
                    "vectorizer": collection.get('vectorizer', 'none'),
                    "vector_index_type": collection.get('vectorIndexType', 'none'),
                    "error": str(e)
                })
        
        return {
            "status": "healthy",
            "version": meta.get('version', 'unknown'),
            "hostname": meta.get('hostname', 'unknown'),
            "statistics": {
                "total_collections": collection_count,
                "total_objects": total_objects,
                "collections": collection_stats
            },
            "modules": meta.get('modules', {}),
            "timestamp": "2025-08-04T19:45:00Z"
        }
        
    except Exception as e:
        logger.error(f"Error getting database status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get database status: {str(e)}"
        )

@router.get("/collections/explore")
async def explore_collections():
    """Get comprehensive collection information including embeddings status."""
    try:
        client = get_weaviate_client()
        schema = client.schema.get()
        collections = schema.get('classes', [])
        
        collection_list = []
        for collection in collections:
            collection_name = collection.get('class')
            try:
                # Get object count
                result = client.query.aggregate(collection_name).with_meta_count().do()
                object_count = result.get('data', {}).get('Aggregate', {}).get(collection_name, [{}])[0].get('meta', {}).get('count', 0)
                
                # Check if collection has embeddings by querying a sample
                has_embeddings = False
                processor = "Unknown"
                
                if object_count > 0:
                    try:
                        sample_result = client.query.get(
                            collection_name, 
                            ["content", "_additional {vector}"]
                        ).with_limit(1).do()
                        
                        sample_docs = sample_result.get('data', {}).get('Get', {}).get(collection_name, [])
                        if sample_docs:
                            doc = sample_docs[0]
                            additional = doc.get('_additional', {})
                            vector = additional.get('vector', [])
                            has_embeddings = len(vector) > 0
                            
                            # Determine processor type based on embeddings
                            if has_embeddings:
                                processor = "LlamaIndex with Sentence-Transformers"
                            else:
                                processor = "LlamaIndex Simple Storage"
                    except Exception as e:
                        logger.warning(f"Could not check embeddings for {collection_name}: {e}")
                
                collection_list.append({
                    "name": collection_name,
                    "object_count": object_count,
                    "properties": len(collection.get('properties', [])),
                    "vectorizer": collection.get('vectorizer', 'none'),
                    "vector_index_type": collection.get('vectorIndexType', 'none'),
                    "using_embeddings": has_embeddings,
                    "processor": processor
                })
                
            except Exception as e:
                logger.warning(f"Could not get stats for collection {collection_name}: {e}")
                collection_list.append({
                    "name": collection_name,
                    "object_count": 0,
                    "properties": len(collection.get('properties', [])),
                    "vectorizer": collection.get('vectorizer', 'none'),
                    "vector_index_type": collection.get('vectorIndexType', 'none'),
                    "using_embeddings": False,
                    "processor": "Unknown",
                    "error": str(e)
                })
        
        return {
            "collections": collection_list,
            "total_collections": len(collection_list)
        }
        
    except Exception as e:
        logger.error(f"Error exploring collections: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to explore collections: {str(e)}"
        )

@router.get("/collections")
async def get_collections():
    """Get list of all collections with basic info."""
    try:
        client = get_weaviate_client()
        schema = client.schema.get()
        collections = schema.get('classes', [])
        
        collection_list = []
        for collection in collections:
            collection_name = collection.get('class')
            try:
                result = client.query.aggregate(collection_name).with_meta_count().do()
                object_count = result.get('data', {}).get('Aggregate', {}).get(collection_name, [{}])[0].get('meta', {}).get('count', 0)
            except:
                object_count = 0
                
            collection_list.append({
                "name": collection_name,
                "description": collection.get('description', ''),
                "object_count": object_count,
                "properties_count": len(collection.get('properties', [])),
                "vectorizer": collection.get('vectorizer', 'none'),
                "vector_index_type": collection.get('vectorIndexType', 'none')
            })
        
        return {
            "collections": collection_list,
            "total_collections": len(collection_list)
        }
        
    except Exception as e:
        logger.error(f"Error getting collections: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get collections: {str(e)}"
        )

@router.get("/collections/{collection_name}")
async def get_collection_details(collection_name: str):
    """Get detailed information about a specific collection."""
    try:
        client = get_weaviate_client()
        
        # Get collection schema
        schema = client.schema.get()
        collection_info = None
        
        for collection in schema.get('classes', []):
            if collection.get('class') == collection_name:
                collection_info = collection
                break
        
        if not collection_info:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Collection '{collection_name}' not found"
            )
        
        # Get object count
        try:
            result = client.query.aggregate(collection_name).with_meta_count().do()
            object_count = result.get('data', {}).get('Aggregate', {}).get(collection_name, [{}])[0].get('meta', {}).get('count', 0)
        except:
            object_count = 0
        
        # Get sample objects (first 5)
        try:
            sample_objects = client.query.get(collection_name, ["content", "metadata"]).with_limit(5).do()
        except:
            sample_objects = []
        
        return {
            "name": collection_name,
            "description": collection_info.get('description', ''),
            "object_count": object_count,
            "properties": collection_info.get('properties', []),
            "vectorizer": collection_info.get('vectorizer', 'none'),
            "vector_index_type": collection_info.get('vectorIndexType', 'none'),
            "sample_objects": sample_objects,
            "schema": collection_info
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting collection details: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get collection details: {str(e)}"
        )

@router.delete("/collections/{collection_name}")
async def delete_collection(collection_name: str):
    """Delete a specific collection and all its documents."""
    try:
        client = get_weaviate_client()
        
        # Check if collection exists
        schema = client.schema.get()
        collection_exists = any(
            collection.get('class') == collection_name 
            for collection in schema.get('classes', [])
        )
        
        if not collection_exists:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Collection '{collection_name}' not found"
            )
        
        # Delete the collection
        client.schema.delete_class(collection_name)
        
        logger.info(f"Successfully deleted collection: {collection_name}")
        
        return {
            "message": f"Collection '{collection_name}' deleted successfully",
            "deleted_collection": collection_name
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting collection {collection_name}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete collection: {str(e)}"
        )

@router.delete("/collections")
async def delete_all_collections():
    """Delete all collections and documents (clean database)."""
    try:
        client = get_weaviate_client()
        
        # Get all collections
        schema = client.schema.get()
        collections = schema.get('classes', [])
        
        if not collections:
            return {
                "message": "No collections to delete",
                "deleted_count": 0
            }
        
        # Delete each collection
        deleted_collections = []
        for collection in collections:
            collection_name = collection.get('class')
            try:
                client.schema.delete_class(collection_name)
                deleted_collections.append(collection_name)
                logger.info(f"Deleted collection: {collection_name}")
            except Exception as e:
                logger.error(f"Failed to delete collection {collection_name}: {e}")
        
        logger.info(f"Database cleanup completed. Deleted {len(deleted_collections)} collections")
        
        return {
            "message": f"Database cleaned successfully. Deleted {len(deleted_collections)} collections",
            "deleted_count": len(deleted_collections),
            "deleted_collections": deleted_collections
        }
        
    except Exception as e:
        logger.error(f"Error cleaning database: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to clean database: {str(e)}"
        )

@router.post("/collections/{collection_name}/clear")
async def clear_collection_documents(collection_name: str):
    """Clear all documents from a collection but keep the collection structure."""
    try:
        client = get_weaviate_client()
        
        # Check if collection exists
        schema = client.schema.get()
        collection_exists = any(
            collection.get('class') == collection_name 
            for collection in schema.get('classes', [])
        )
        
        if not collection_exists:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Collection '{collection_name}' not found"
            )
        
        # Get current document count
        try:
            result = client.query.aggregate(collection_name).with_fields("totalCount").do()
            current_count = result.get('data', {}).get('Aggregate', {}).get(collection_name, [{}])[0].get('totalCount', 0)
        except:
            current_count = 0
        
        # Delete all objects in the collection
        # Note: Weaviate doesn't have a direct "clear" method, so we delete and recreate the class
        if current_count > 0:
            # Get the class schema
            class_schema = None
            for collection in schema.get('classes', []):
                if collection.get('class') == collection_name:
                    class_schema = collection
                    break
            
            if class_schema:
                # Delete the class
                client.schema.delete_class(collection_name)
                # Recreate the class with same schema
                client.schema.create_class(class_schema)
                logger.info(f"Cleared {current_count} documents from collection: {collection_name}")
        
        return {
            "message": f"Collection '{collection_name}' cleared successfully",
            "cleared_documents": current_count,
            "collection_name": collection_name
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error clearing collection {collection_name}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to clear collection: {str(e)}"
        )

@router.get("/collections/explore")
async def explore_collections():
    """Get comprehensive collection information including embeddings status."""
    try:
        client = get_weaviate_client()
        schema = client.schema.get()
        collections = schema.get('classes', [])
        
        collection_list = []
        for collection in collections:
            collection_name = collection.get('class')
            try:
                # Get object count
                result = client.query.aggregate(collection_name).with_meta_count().do()
                object_count = result.get('data', {}).get('Aggregate', {}).get(collection_name, [{}])[0].get('meta', {}).get('count', 0)
                
                # Check if collection has embeddings by querying a sample
                has_embeddings = False
                processor = "Unknown"
                
                if object_count > 0:
                    try:
                        sample_result = client.query.get(
                            collection_name, 
                            ["content", "_additional {vector}"]
                        ).with_limit(1).do()
                        
                        sample_docs = sample_result.get('data', {}).get('Get', {}).get(collection_name, [])
                        if sample_docs:
                            doc = sample_docs[0]
                            additional = doc.get('_additional', {})
                            vector = additional.get('vector', [])
                            has_embeddings = len(vector) > 0
                            
                            # Determine processor type based on embeddings
                            if has_embeddings:
                                processor = "LlamaIndex with Sentence-Transformers"
                            else:
                                processor = "LlamaIndex Simple Storage"
                    except Exception as e:
                        logger.warning(f"Could not check embeddings for {collection_name}: {e}")
                
                collection_list.append({
                    "name": collection_name,
                    "object_count": object_count,
                    "properties": len(collection.get('properties', [])),
                    "vectorizer": collection.get('vectorizer', 'none'),
                    "vector_index_type": collection.get('vectorIndexType', 'none'),
                    "using_embeddings": has_embeddings,
                    "processor": processor
                })
                
            except Exception as e:
                logger.warning(f"Could not get stats for collection {collection_name}: {e}")
                collection_list.append({
                    "name": collection_name,
                    "object_count": 0,
                    "properties": len(collection.get('properties', [])),
                    "vectorizer": collection.get('vectorizer', 'none'),
                    "vector_index_type": collection.get('vectorIndexType', 'none'),
                    "using_embeddings": False,
                    "processor": "Unknown",
                    "error": str(e)
                })
        
        return {
            "collections": collection_list,
            "total_collections": len(collection_list)
        }
        
    except Exception as e:
        logger.error(f"Error exploring collections: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to explore collections: {str(e)}"
        )

@router.get("/embeddings/info")
async def get_embeddings_info():
    """Get comprehensive embeddings information across all collections."""
    try:
        client = get_weaviate_client()
        schema = client.schema.get()
        collections = schema.get('classes', [])
        
        total_collections = len(collections)
        collections_with_embeddings = 0
        total_objects = 0
        collection_details = []
        
        for collection in collections:
            collection_name = collection.get('class')
            try:
                # Get object count
                result = client.query.aggregate(collection_name).with_meta_count().do()
                object_count = result.get('data', {}).get('Aggregate', {}).get(collection_name, [{}])[0].get('meta', {}).get('count', 0)
                total_objects += object_count
                
                # Check embeddings
                has_embeddings = False
                embedding_dimensions = 0
                vector_stats = {"min": 0, "max": 0, "mean": 0, "std": 0}
                vector_preview = []
                
                if object_count > 0:
                    try:
                        sample_result = client.query.get(
                            collection_name, 
                            ["content", "_additional {vector}"]
                        ).with_limit(1).do()
                        
                        sample_docs = sample_result.get('data', {}).get('Get', {}).get(collection_name, [])
                        if sample_docs:
                            doc = sample_docs[0]
                            additional = doc.get('_additional', {})
                            vector = additional.get('vector', [])
                            
                            if len(vector) > 0:
                                has_embeddings = True
                                collections_with_embeddings += 1
                                embedding_dimensions = len(vector)
                                
                                # Calculate vector statistics
                                import numpy as np
                                vector_array = np.array(vector)
                                vector_stats = {
                                    "min": float(vector_array.min()),
                                    "max": float(vector_array.max()),
                                    "mean": float(vector_array.mean()),
                                    "std": float(vector_array.std())
                                }
                                
                                # Get vector preview (first 5 values)
                                vector_preview = [float(v) for v in vector[:5]]
                                
                    except Exception as e:
                        logger.warning(f"Could not check embeddings for {collection_name}: {e}")
                
                collection_details.append({
                    "name": collection_name,
                    "object_count": object_count,
                    "using_embeddings": has_embeddings,
                    "embedding_dimensions": embedding_dimensions,
                    "vector_stats": vector_stats,
                    "vector_preview": vector_preview
                })
                
            except Exception as e:
                logger.warning(f"Could not get stats for collection {collection_name}: {e}")
                collection_details.append({
                    "name": collection_name,
                    "object_count": 0,
                    "using_embeddings": False,
                    "embedding_dimensions": 0,
                    "vector_stats": {"min": 0, "max": 0, "mean": 0, "std": 0},
                    "vector_preview": []
                })
        
        return {
            "summary": {
                "total_collections": total_collections,
                "collections_with_embeddings": collections_with_embeddings,
                "total_objects": total_objects
            },
            "collections": collection_details
        }
        
    except Exception as e:
        logger.error(f"Error getting embeddings info: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get embeddings info: {str(e)}"
        )

@router.get("/collections/{collection_name}/details")
async def get_collection_detailed_info(collection_name: str):
    """Get detailed information about a specific collection including sample documents and embeddings."""
    try:
        client = get_weaviate_client()
        
        # Get collection schema
        schema = client.schema.get()
        collection_info = None
        
        for collection in schema.get('classes', []):
            if collection.get('class') == collection_name:
                collection_info = collection
                break
        
        if not collection_info:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Collection '{collection_name}' not found"
            )
        
        # Get object count
        try:
            result = client.query.aggregate(collection_name).with_meta_count().do()
            object_count = result.get('data', {}).get('Aggregate', {}).get(collection_name, [{}])[0].get('meta', {}).get('count', 0)
        except:
            object_count = 0
        
        # Get sample documents with embeddings
        documents = []
        has_embeddings = False
        
        if object_count > 0:
            try:
                sample_result = client.query.get(
                    collection_name, 
                    ["content", "metadata", "document_id", "chunk_id", "original_filename", "_additional {vector}"]
                ).with_limit(5).do()
                
                sample_docs = sample_result.get('data', {}).get('Get', {}).get(collection_name, [])
                
                for doc in sample_docs:
                    content = doc.get('content', '')
                    metadata = doc.get('metadata', '')
                    document_id = doc.get('document_id', '')
                    chunk_id = doc.get('chunk_id', '')
                    original_filename = doc.get('original_filename', 'unknown')
                    
                    # Check for embeddings
                    additional = doc.get('_additional', {})
                    vector = additional.get('vector', [])
                    embedding_dimensions = len(vector)
                    
                    if embedding_dimensions > 0:
                        has_embeddings = True
                    
                    documents.append({
                        "content": content,
                        "metadata": metadata,
                        "document_id": document_id,
                        "chunk_id": chunk_id,
                        "original_filename": original_filename,
                        "embedding_dimensions": embedding_dimensions,
                        "vector_preview": [float(v) for v in vector[:5]] if vector else []
                    })
                    
            except Exception as e:
                logger.warning(f"Could not get sample documents for {collection_name}: {e}")
        
        return {
            "collection": {
                "name": collection_name,
                "object_count": object_count,
                "properties": len(collection_info.get('properties', [])),
                "using_embeddings": has_embeddings,
                "vectorizer": collection_info.get('vectorizer', 'none'),
                "vector_index_type": collection_info.get('vectorIndexType', 'none')
            },
            "documents": documents
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting collection details: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get collection details: {str(e)}"
        )

@router.post("/search/semantic")
async def perform_semantic_search(request: dict):
    """Perform semantic search across all collections."""
    try:
        query = request.get('query', '').strip()
        if not query:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Query is required"
            )
        
        client = get_weaviate_client()
        schema = client.schema.get()
        collections = schema.get('classes', [])
        
        all_results = []
        
        # Load embedding model for query
        from backend.core.data_processing_pipeline.simple_embeddings_indexer import SimpleEmbeddingsIndexer
        indexer = SimpleEmbeddingsIndexer(
            weaviate_url=settings.weaviate_url,
            weaviate_api_key=settings.weaviate_api_key
        )
        
        model = indexer._load_embedding_model()
        if not model:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Embedding model not available"
            )
        
        # Generate query embedding
        query_embedding = model.encode(query)
        
        # Search in each collection
        for collection in collections:
            collection_name = collection.get('class')
            
            try:
                # Check if collection has documents
                result = client.query.aggregate(collection_name).with_meta_count().do()
                object_count = result.get('data', {}).get('Aggregate', {}).get(collection_name, [{}])[0].get('meta', {}).get('count', 0)
                
                if object_count > 0:
                    # Perform semantic search
                    search_result = client.query.get(
                        collection_name, 
                        ["content", "document_id", "chunk_id", "original_filename", "_additional {distance}"]
                    ).with_near_vector({
                        "vector": query_embedding.tolist()
                    }).with_limit(3).do()
                    
                    search_docs = search_result.get('data', {}).get('Get', {}).get(collection_name, [])
                    
                    for doc in search_docs:
                        all_results.append({
                            "content": doc.get('content', ''),
                            "document_id": doc.get('document_id', ''),
                            "chunk_id": doc.get('chunk_id', ''),
                            "original_filename": doc.get('original_filename', 'unknown'),
                            "collection": collection_name,
                            "distance": doc.get('_additional', {}).get('distance', 'N/A')
                        })
                        
            except Exception as e:
                logger.warning(f"Could not search in collection {collection_name}: {e}")
        
        # Sort results by distance (lower is better)
        all_results.sort(key=lambda x: x.get('distance', float('inf')) if isinstance(x.get('distance'), (int, float)) else float('inf'))
        
        return {
            "query": query,
            "results": all_results[:10]  # Return top 10 results
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error performing semantic search: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to perform semantic search: {str(e)}"
        ) 