import os
# Disable telemetry to prevent connection errors
os.environ["ANONYMIZED_TELEMETRY"] = "False"

import chromadb
from chromadb.utils import embedding_functions
import logging
from config import Config

class RAGService:
    def __init__(self):
        self.collection = None
        try:
            self.client = chromadb.PersistentClient(path=os.path.join(os.getcwd(), 'rag_db'))
            
            # buffer model loading to handle offline/network errors
            try:
                self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
            except Exception as e:
                logging.error(f"Failed to load embedding model: {e}")
                logging.warning("RAG Service will be disabled. Check internet connection or download model manually.")
                self.embedding_fn = None
            
            if self.embedding_fn:
                # Create or get collection
                self.collection = self.client.get_or_create_collection(
                    name="ai_lessons",
                    embedding_function=self.embedding_fn
                )
                
                # Seed with some initial data if empty
                if self.collection.count() == 0:
                    self._seed_data()
            else:
                 print("\n[WARNING] RAG Service initialized without embedding model (Disabled).\n")

        except Exception as e:
            logging.error(f"Failed to initialize RAG Service (likely network/HF timeout): {e}")
            print(f"\n[WARNING] RAG Service could not be initialized: {e}")
            print("[WARNING] The backend will run, but /api/rag endpoint will fail.\n")

    def _seed_data(self):
        if not self.collection: return
        logging.info("Seeding RAG Database with initial AI content...")
        documents = [
            "Neural Networks are a series of algorithms that mimic the operations of a human brain to recognize relationships between vast amounts of data.",
            "Gradient Descent is an optimization algorithm used to minimize some function by iteratively moving in the direction of steepest descent.",
            "Backpropagation is the essence of neural net training. It is the practice of fine-tuning the weights of a neural net based on the error rate obtained in the previous epoch.",
            "Convolutional Neural Networks (CNNs) are primarily used for image recognition and processing due to their ability to recognize patterns."
        ]
        ids = [f"doc_{i}" for i in range(len(documents))]
        self.collection.add(documents=documents, ids=ids)

    def query(self, text, n_results=2):
        """
        Semantic search for the given text.
        """
        if not self.collection:
            return "RAG Service is unavailable due to initialization error."

        results = self.collection.query(
            query_texts=[text],
            n_results=n_results
        )
        return results['documents'][0]

rag_service = RAGService()
