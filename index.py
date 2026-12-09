
from dotenv import load_dotenv
from pinecone import Pinecone
import os

# .env file se API key load karein
load_dotenv()

# Pinecone connection
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

# Index create karein
pc.indexes.create(
    name="pdf-qa-index",
    dimension=3072,
    metric="cosine",
    deployment={
        "deployment_type": "managed",
        "cloud": "aws",
        "region": "us-east-1"
    }
)

print("Pinecone index created successfully!")
