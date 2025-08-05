"""Simple embeddings indexer using sentence-transformers directly."""

from typing import List, Optional
from pathlib import Path
import weaviate
from loguru import logger

from llama_index.core import Document
from llama_index.core.node_parser import SentenceSplitter
from llama_index.readers.file import PDFReader, DocxReader
from backend.core.data_processing_pipeline.simple_indexer import SimpleIndexer, SimpleDocument


class SimpleEmbeddingsIndexer:
    """Simple embeddings indexer using sentence-transformers directly."""
    
    def __init__(self, weaviate_url: str, weaviate_api_key: str = None,
                 chunk_size: int = 1024, chunk_overlap: int = 200):
        self.weaviate_url = weaviate_url
        self.weaviate_api_key = weaviate_api_key
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self._embedding_model = None
        
        # Initialize Weaviate client
        auth_config = (weaviate.Auth.api_key(weaviate_api_key)
                       if weaviate_api_key else None)
        self.client = weaviate.Client(
            url=weaviate_url,
            auth_client_secret=auth_config
        )
        
        # Initialize node parser
        self.node_parser = SentenceSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
        
        # Initialize simple indexer as fallback
        self.simple_indexer = SimpleIndexer(weaviate_url, weaviate_api_key)
    
    def _load_embedding_model(self) -> Optional[object]:
        """Load sentence-transformers model directly."""
        if self._embedding_model is not None:
            return self._embedding_model
            
        try:
            logger.info("Loading sentence-transformers model...")
            from sentence_transformers import SentenceTransformer
            self._embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            
            # Test the model
            self._embedding_model.encode("test")
            logger.info("Successfully loaded sentence-transformers model")
            return self._embedding_model
            
        except Exception as e:
            logger.error(f"Failed to load sentence-transformers model: {e}")
            return None
    
    async def parse_and_chunk_file(self, file_path: str, filename: str) -> List[Document]:
        """Parse and chunk a file using LlamaIndex readers and parsers."""
        try:
            logger.info(f"Parsing and chunking file: {filename}")
            
            # Parse file based on type
            file_extension = Path(filename).suffix.lower()
            
            if file_extension == '.pdf':
                reader = PDFReader()
                documents = reader.load_data(file_path)
            elif file_extension in ['.docx', '.doc']:
                reader = DocxReader()
                documents = reader.load_data(file_path)
            else:
                # For other file types, read as text
                with open(file_path, 'r', encoding='utf-8') as f:
                    text_content = f.read()
                documents = [Document(text=text_content)]
            
            # Add metadata to documents
            for doc in documents:
                doc.metadata.update({
                    "filename": filename,
                    "file_path": file_path,
                    "file_type": file_extension
                })
            
            # Chunk documents using LlamaIndex node parser
            all_nodes = []
            for doc in documents:
                nodes = self.node_parser.get_nodes_from_documents([doc])
                all_nodes.extend(nodes)
            
            # Convert nodes back to documents for consistency
            chunked_documents = []
            for i, node in enumerate(all_nodes):
                chunk_doc = Document(
                    text=node.text,
                    metadata={
                        **node.metadata,
                        "filename": filename,
                        "chunk_id": i,
                        "chunk_size": len(node.text),
                        "node_id": node.node_id
                    }
                )
                chunked_documents.append(chunk_doc)
            
            logger.info(f"Created {len(chunked_documents)} chunks from {filename}")
            return chunked_documents
            
        except Exception as e:
            logger.error(f"Error parsing and chunking file {filename}: {e}")
            raise
    
    async def index_documents_with_embeddings(self, documents: List[Document], 
                                            collection_name: str = "documents") -> str:
        """Index documents with embeddings using sentence-transformers."""
        try:
            logger.info(f"Indexing {len(documents)} documents with embeddings")
            
            # Load embedding model
            embedding_model = self._load_embedding_model()
            
            if embedding_model is None:
                logger.warning("No embedding model available, falling back to simple storage")
                return await self._fallback_to_simple_storage(documents, collection_name)
            
            # Create collection with vectorizer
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
            
            # Generate embeddings and store documents
            for i, doc in enumerate(documents):
                # Generate embedding
                embedding = embedding_model.encode(doc.text)
                
                # Create data object
                data_object = {
                    "content": doc.text,
                    "metadata": str(doc.metadata),
                    "document_id": f"{collection_name}_{i}",
                    "chunk_id": i,
                    "original_filename": doc.metadata.get("filename", "unknown")
                }
                
                try:
                    # Store with vector
                    self.client.data_object.create(
                        data_object=data_object,
                        class_name=collection_name,
                        vector=embedding.tolist()
                    )
                except Exception as e:
                    logger.warning(f"Failed to store document {i}: {e}")
                    continue
            
            logger.info(f"Successfully indexed {len(documents)} documents with embeddings: "
                       f"{collection_name}")
            return collection_name
            
        except Exception as e:
            logger.error(f"Error indexing with embeddings: {e}")
            logger.info("Falling back to simple storage")
            return await self._fallback_to_simple_storage(documents, collection_name)
    
    async def _fallback_to_simple_storage(self, documents: List[Document], 
                                        collection_name: str) -> str:
        """Fallback to simple storage when embeddings fail."""
        try:
            # Convert to SimpleDocument format
            simple_documents = []
            for doc in documents:
                simple_doc = SimpleDocument(
                    text=doc.text,
                    metadata=doc.metadata
                )
                simple_documents.append(simple_doc)
            
            # Use simple indexer
            return await self.simple_indexer.index_documents(simple_documents, collection_name)
            
        except Exception as e:
            logger.error(f"Fallback storage also failed: {e}")
            raise
    
    async def process_and_index_file(self, file_path: str, filename: str, 
                                   collection_name: str = "documents") -> str:
        """Complete pipeline: parse, chunk, and index a file."""
        try:
            # Step 1: Parse and chunk the file
            documents = await self.parse_and_chunk_file(file_path, filename)
            
            # Step 2: Index with embeddings (with fallback)
            collection_name = await self.index_documents_with_embeddings(documents, collection_name)
            
            return collection_name
            
        except Exception as e:
            logger.error(f"Error in complete pipeline for {filename}: {e}")
            raise
    
    async def get_collection_info(self, collection_name: str) -> dict:
        """Get information about a collection."""
        try:
            # Try to get info from Weaviate
            result = self.client.query.aggregate(collection_name).with_meta_count().do()
            object_count = result.get('data', {}).get('Aggregate', {}).get(collection_name, [{}])[0].get('meta', {}).get('count', 0)
            
            return {
                "name": collection_name,
                "object_count": object_count,
                "using_embeddings": self._embedding_model is not None,
                "processor": "LlamaIndex with Sentence-Transformers" if self._embedding_model else "LlamaIndex Simple Storage"
            }
        except Exception as e:
            logger.error(f"Error getting collection info: {str(e)}")
            raise 