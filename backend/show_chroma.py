import os
import sys
import json

# Ensure the correct path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.embedding_service import collection

def export_chroma_data_to_json():
    print(f"Total documents in collection: {collection.count()}")
    
    # Get all items (let's export the first 10 for viewing)
    results = collection.get(include=['embeddings', 'metadatas', 'documents'], limit=10)
    
    if not results or not results['ids']:
        print("Collection is empty.")
        return

    export_data = []

    for i in range(len(results['ids'])):
        entry = {
            "id": results['ids'][i],
            "metadata": results['metadatas'][i],
            "document": results['documents'][i],
        }
        
        if results['embeddings'] is not None and len(results['embeddings']) > i:
            emb = results['embeddings'][i]
            # Convert embedding to list to make it JSON serializable
            entry["embedding"] = [float(x) for x in emb]
            
        export_data.append(entry)

    out_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chroma_data_view.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(export_data, f, indent=4, ensure_ascii=False)
        
    print(f"Data successfully saved to {out_file}.")
    print("You can now open 'chroma_data_view.json' to view the embeddings, vectors, and metadata cleanly.")

if __name__ == "__main__":
    export_chroma_data_to_json()
