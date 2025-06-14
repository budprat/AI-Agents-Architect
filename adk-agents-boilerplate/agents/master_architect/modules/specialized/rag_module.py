"""RAG (Retrieval Augmented Generation) Module."""

import logging
from typing import Dict, Any, List
from agents.master_architect.modules.base_module import BaseModule

logger = logging.getLogger(__name__)


class RAGModule(BaseModule):
    """Add vector search and retrieval capabilities to agents."""
    
    def __init__(self):
        super().__init__()
        self.name = "rag_module"
        self.description = "Vector search and retrieval augmented generation"
        self.dependencies = [
            "langchain>=0.1.0",
            "chromadb>=0.4.0",
            "sentence-transformers>=2.2.0",
            "faiss-cpu>=1.7.4",
            "tiktoken>=0.5.0"
        ]
        self.imports = ["numpy", "logging", "json", "os"]
    
    def generate_code(self, config: Dict[str, Any]) -> str:
        """Generate RAG module code."""
        vector_store = config.get('vector_store', 'chromadb')
        embedding_model = config.get('embedding_model', 'text-embedding-004')
        chunk_size = config.get('chunk_size', 1000)
        chunk_overlap = config.get('chunk_overlap', 200)
        top_k = config.get('top_k', 5)
        
        if vector_store == 'vertex_ai_search':
            return self._generate_vertex_ai_search_code(config)
        elif vector_store == 'chromadb':
            return self._generate_chromadb_code(config)
        else:
            return self._generate_faiss_code(config)
    
    def _generate_vertex_ai_search_code(self, config: Dict[str, Any]) -> str:
        """Generate code for Vertex AI Search integration."""
        return f'''
    # RAG Module - Vertex AI Search
    
    def _init_vertex_search(self):
        """Initialize Vertex AI Search client."""
        from google.cloud import discoveryengine_v1 as discoveryengine
        
        self.search_client = discoveryengine.SearchServiceClient()
        self.search_engine_id = os.getenv("VERTEX_SEARCH_ENGINE_ID")
        self.project_id = os.getenv("GCP_PROJECT_ID")
        
        if not self.search_engine_id:
            logger.warning("VERTEX_SEARCH_ENGINE_ID not set, RAG search disabled")
            self.rag_enabled = False
        else:
            self.rag_enabled = True
            self.search_parent = f"projects/{{self.project_id}}/locations/global/collections/default_collection/engines/{{self.search_engine_id}}"
    
    async def search_knowledge_base(self, query: str, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Search the knowledge base using Vertex AI Search.
        
        Args:
            query: Search query
            filters: Optional filters to apply
            
        Returns:
            List of relevant documents with metadata
        """
        if not self.rag_enabled:
            return []
        
        try:
            from google.cloud.discoveryengine_v1 import SearchRequest
            
            request = SearchRequest(
                serving_config=f"{{self.search_parent}}/servingConfigs/default_config",
                query=query,
                page_size={config.get('top_k', 5)},
                query_expansion_spec=SearchRequest.QueryExpansionSpec(
                    condition=SearchRequest.QueryExpansionSpec.Condition.AUTO
                ),
                spell_correction_spec=SearchRequest.SpellCorrectionSpec(
                    mode=SearchRequest.SpellCorrectionSpec.Mode.AUTO
                )
            )
            
            if filters:
                request.filter = self._build_filter_expression(filters)
            
            response = self.search_client.search(request=request)
            
            results = []
            for result in response.results:
                doc_data = result.document.struct_data
                results.append({{
                    "id": result.document.id,
                    "content": doc_data.get("content", ""),
                    "metadata": doc_data.get("metadata", {{}}),
                    "score": result.relevance_score
                }})
            
            return results
            
        except Exception as e:
            logger.error(f"Vertex AI Search error: {{str(e)}}")
            return []
    
    def _build_filter_expression(self, filters: Dict[str, Any]) -> str:
        """Build filter expression for Vertex AI Search."""
        expressions = []
        for key, value in filters.items():
            if isinstance(value, str):
                expressions.append(f'{{key}} = "{{value}}"')
            elif isinstance(value, (int, float)):
                expressions.append(f'{{key}} = {{value}}')
            elif isinstance(value, list):
                values = ", ".join(f'"{{v}}"' if isinstance(v, str) else str(v) for v in value)
                expressions.append(f'{{key}} IN ({{values}})')
        
        return " AND ".join(expressions)
'''
    
    def _generate_chromadb_code(self, config: Dict[str, Any]) -> str:
        """Generate code for ChromaDB integration."""
        return f'''
    # RAG Module - ChromaDB
    
    def _init_chromadb(self):
        """Initialize ChromaDB vector store."""
        import chromadb
        from chromadb.config import Settings
        
        # Initialize ChromaDB client
        self.chroma_client = chromadb.Client(Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory=os.getenv("CHROMA_PERSIST_DIR", "./chroma_db"),
            anonymized_telemetry=False
        ))
        
        # Get or create collection
        collection_name = "{config.get('collection_name', 'agent_knowledge')}"
        try:
            self.vector_collection = self.chroma_client.get_collection(collection_name)
        except:
            self.vector_collection = self.chroma_client.create_collection(
                name=collection_name,
                metadata={{"description": "Knowledge base for RAG"}}
            )
        
        # Initialize embeddings
        self._init_embeddings()
    
    def _init_embeddings(self):
        """Initialize embedding model."""
        embedding_model = "{config.get('embedding_model', 'all-MiniLM-L6-v2')}"
        
        if embedding_model.startswith("text-embedding"):
            # Google embeddings
            from vertexai.language_models import TextEmbeddingModel
            self.embedding_model = TextEmbeddingModel.from_pretrained(embedding_model)
            self.embed_function = lambda texts: [
                emb.values for emb in self.embedding_model.get_embeddings(texts)
            ]
        else:
            # Sentence transformers
            from sentence_transformers import SentenceTransformer
            self.embedding_model = SentenceTransformer(embedding_model)
            self.embed_function = lambda texts: self.embedding_model.encode(texts).tolist()
    
    async def add_documents(self, documents: List[Dict[str, Any]]) -> bool:
        """Add documents to the vector store.
        
        Args:
            documents: List of documents with 'content' and optional 'metadata'
            
        Returns:
            Success status
        """
        try:
            # Chunk documents
            chunks = []
            metadatas = []
            ids = []
            
            for doc in documents:
                doc_chunks = self._chunk_text(
                    doc["content"],
                    chunk_size={config.get('chunk_size', 1000)},
                    overlap={config.get('chunk_overlap', 200)}
                )
                
                for i, chunk in enumerate(doc_chunks):
                    chunk_id = f"{{doc.get('id', 'doc')}}_chunk_{{i}}"
                    chunks.append(chunk)
                    ids.append(chunk_id)
                    metadatas.append({{
                        **doc.get("metadata", {{}}),
                        "chunk_index": i,
                        "total_chunks": len(doc_chunks)
                    }})
            
            # Generate embeddings
            embeddings = self.embed_function(chunks)
            
            # Add to vector store
            self.vector_collection.add(
                embeddings=embeddings,
                documents=chunks,
                metadatas=metadatas,
                ids=ids
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Error adding documents to vector store: {{str(e)}}")
            return False
    
    async def search_knowledge_base(self, query: str, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Search the knowledge base using vector similarity.
        
        Args:
            query: Search query
            filters: Optional metadata filters
            
        Returns:
            List of relevant documents with metadata
        """
        try:
            # Generate query embedding
            query_embedding = self.embed_function([query])[0]
            
            # Search vector store
            results = self.vector_collection.query(
                query_embeddings=[query_embedding],
                n_results={config.get('top_k', 5)},
                where=filters
            )
            
            # Format results
            documents = []
            for i in range(len(results['documents'][0])):
                documents.append({{
                    "content": results['documents'][0][i],
                    "metadata": results['metadatas'][0][i],
                    "distance": results['distances'][0][i],
                    "id": results['ids'][0][i]
                }})
            
            return documents
            
        except Exception as e:
            logger.error(f"Vector search error: {{str(e)}}")
            return []
    
    def _chunk_text(self, text: str, chunk_size: int, overlap: int) -> List[str]:
        """Split text into overlapping chunks."""
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            
            # Try to end at a sentence boundary
            if end < len(text):
                last_period = chunk.rfind('.')
                if last_period > chunk_size * 0.8:
                    end = start + last_period + 1
                    chunk = text[start:end]
            
            chunks.append(chunk.strip())
            start = end - overlap
        
        return chunks
'''
    
    def _generate_faiss_code(self, config: Dict[str, Any]) -> str:
        """Generate code for FAISS integration."""
        return f'''
    # RAG Module - FAISS
    
    def _init_faiss(self):
        """Initialize FAISS vector store."""
        import faiss
        import numpy as np
        import pickle
        
        self.vector_dimension = {config.get('vector_dimension', 384)}
        self.index_path = os.getenv("FAISS_INDEX_PATH", "./faiss_index.pkl")
        
        # Initialize or load index
        if os.path.exists(self.index_path):
            with open(self.index_path, 'rb') as f:
                data = pickle.load(f)
                self.faiss_index = data['index']
                self.document_store = data['documents']
                self.metadata_store = data['metadata']
        else:
            # Create new index
            self.faiss_index = faiss.IndexFlatL2(self.vector_dimension)
            self.document_store = []
            self.metadata_store = []
        
        # Initialize embeddings
        self._init_embeddings()
    
    def _init_embeddings(self):
        """Initialize embedding model."""
        from sentence_transformers import SentenceTransformer
        
        model_name = "{config.get('embedding_model', 'all-MiniLM-L6-v2')}"
        self.embedding_model = SentenceTransformer(model_name)
    
    async def search_knowledge_base(self, query: str, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Search using FAISS."""
        try:
            # Generate query embedding
            query_vector = self.embedding_model.encode([query])
            
            # Search in FAISS
            k = min({config.get('top_k', 5)}, self.faiss_index.ntotal)
            if k == 0:
                return []
            
            distances, indices = self.faiss_index.search(query_vector, k)
            
            # Apply filters and format results
            results = []
            for i, idx in enumerate(indices[0]):
                if idx == -1:  # FAISS returns -1 for empty results
                    continue
                    
                metadata = self.metadata_store[idx]
                
                # Apply filters
                if filters:
                    match = all(
                        metadata.get(key) == value 
                        for key, value in filters.items()
                    )
                    if not match:
                        continue
                
                results.append({{
                    "content": self.document_store[idx],
                    "metadata": metadata,
                    "distance": float(distances[i]),
                    "id": f"doc_{{idx}}"
                }})
            
            return results
            
        except Exception as e:
            logger.error(f"FAISS search error: {{str(e)}}")
            return []
    
    def _save_faiss_index(self):
        """Save FAISS index to disk."""
        import pickle
        
        with open(self.index_path, 'wb') as f:
            pickle.dump({{
                'index': self.faiss_index,
                'documents': self.document_store,
                'metadata': self.metadata_store
            }}, f)
'''
    
    def generate_imports(self) -> List[str]:
        """Generate import statements."""
        base_imports = [
            "import numpy as np",
            "import logging",
            "import json",
            "import os",
            "from typing import Dict, Any, List"
        ]
        return base_imports
    
    def get_initialization_code(self, config: Dict[str, Any]) -> str:
        """Generate initialization code."""
        vector_store = config.get('vector_store', 'chromadb')
        
        if vector_store == 'vertex_ai_search':
            return """
        # Initialize Vertex AI Search
        self._init_vertex_search()"""
        elif vector_store == 'chromadb':
            return """
        # Initialize ChromaDB
        self._init_chromadb()"""
        else:
            return """
        # Initialize FAISS
        self._init_faiss()"""
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate RAG configuration."""
        vector_store = config.get('vector_store', 'chromadb')
        valid_stores = ['vertex_ai_search', 'chromadb', 'faiss']
        
        if vector_store not in valid_stores:
            logger.error(f"Invalid vector store: {vector_store}. Must be one of {valid_stores}")
            return False
        
        # Validate chunk size
        chunk_size = config.get('chunk_size', 1000)
        if not isinstance(chunk_size, int) or chunk_size < 100:
            logger.error("Chunk size must be an integer >= 100")
            return False
        
        return True