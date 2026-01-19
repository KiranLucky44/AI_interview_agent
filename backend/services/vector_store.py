import chromadb
from chromadb.config import Settings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings

from typing import List, Optional
from pathlib import Path

class VectorStore:
    """Vector store for RAG using ChromaDB"""
    
    _embeddings = None
    
    @classmethod
    def get_embeddings(cls):
        if cls._embeddings is None:
            print("Initializing local HuggingFace embeddings... this might take a moment first time.")
            cls._embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        return cls._embeddings

    def __init__(self, session_id: str):
        self.session_id = session_id
        # Ensure directory exists
        persist_dir = Path(f"./chroma_db/{session_id}")
        persist_dir.mkdir(parents=True, exist_ok=True)
        
        self.client = chromadb.PersistentClient(path=str(persist_dir))
        
        # Initialize embeddings (Local)
        self.embeddings = self.get_embeddings()
        
        # Create or get collection
        self.collection = self.client.get_or_create_collection(
            name=f"interview_{session_id}",
            metadata={"session_id": session_id}
        )
        
        # Text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len
        )
    
    def add_document(self, text: str, doc_type: str):
        """Add document to vector store"""
        # Split text into chunks
        chunks = self.text_splitter.split_text(text)
        
        # Generate embeddings and add to collection
        ids = []
        documents = []
        metadatas = []
        
        for i, chunk in enumerate(chunks):
            chunk_id = f"{doc_type}_{i}"
            ids.append(chunk_id)
            documents.append(chunk)
            metadatas.append({"type": doc_type, "chunk_index": i})
        
        # Get embeddings
        embeddings_list = self.embeddings.embed_documents(documents)
        
        # Add to ChromaDB
        self.collection.add(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
            embeddings=embeddings_list
        )
    
    def retrieve_relevant_context(self, query: str, top_k: int = 5, doc_type: Optional[str] = None) -> List[str]:
        """Retrieve relevant context from vector store"""
        # Generate query embedding
        query_embedding = self.embeddings.embed_query(query)
        
        # Build where clause if doc_type specified
        where = {"type": doc_type} if doc_type else None
        
        # Query collection
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where
        )
        
        if results['documents'] and len(results['documents']) > 0:
            return results['documents'][0]
        return []
    
    def retrieve_resume_context(self, query: str, top_k: int = 3) -> str:
        """Retrieve relevant resume context"""
        contexts = self.retrieve_relevant_context(query, top_k, "resume")
        return "\n\n".join(contexts) if contexts else ""
    
    def retrieve_jd_context(self, query: str, top_k: int = 3) -> str:
        """Retrieve relevant job description context"""
        contexts = self.retrieve_relevant_context(query, top_k, "job_description")
        return "\n\n".join(contexts) if contexts else ""

