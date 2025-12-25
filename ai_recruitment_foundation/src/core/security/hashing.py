import hashlib

def generate_file_hash(file_bytes: bytes) -> str:
    """Generates a unique signature for a file to prevent duplicate processing."""
    return hashlib.sha256(file_bytes).hexdigest()