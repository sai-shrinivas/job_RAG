# To convert the text into vectors

def get_embedding(text, model):
    vec = model.encode(text, normalize_embeddings=True).tolist()
    # Return as pgvector-compatible string '[x,y,...]' for %s::vector cast
    return "[" + ",".join(str(v) for v in vec) + "]"
