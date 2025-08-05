"""Document processor component for chunking and text processing."""

from typing import List
from llama_index.core import Document
from llama_index.core.node_parser import SentenceSplitter
from loguru import logger


class DocumentProcessor:
    """Handles document parsing and chunking using LlamaIndex."""
    
    def __init__(self, chunk_size: int = 1024, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.node_parser = SentenceSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
    
    async def process_documents(self, documents: List[Document]) -> List[Document]:
        """Process documents by chunking them into smaller pieces."""
        try:
            logger.info(f"Processing {len(documents)} documents")
            
            processed_docs = []
            for doc in documents:
                # Parse document into nodes
                nodes = self.node_parser.get_nodes_from_documents([doc])
                
                # Convert nodes back to documents for consistency
                for node in nodes:
                    processed_doc = Document(
                        text=node.text,
                        metadata={
                            **doc.metadata,
                            "chunk_id": node.node_id,
                            "chunk_size": len(node.text)
                        }
                    )
                    processed_docs.append(processed_doc)
            
            logger.info(f"Created {len(processed_docs)} chunks")
            return processed_docs
            
        except Exception as e:
            logger.error(f"Error processing documents: {str(e)}")
            raise 