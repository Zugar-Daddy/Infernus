from dataclasses import dataclass
from pathlib import Path
from hashlib import sha256

@dataclass
class Chunk:
    chunk_id : str
    file_path : Path
    file_hash : str
    text : str
    char_offset : str

ALLOWED_EXTS = {'.txt', '.md', '.py', '.cpp', '.h', '.c', '.rst', '.csh', '.sh', '.fish'}

# appends files into chunks, the text is chunked by chunk_text
def ingest_directory(root_path : Path, W = 800, S = 150):
    stride = W - S
    if stride <= 0: raise Exception("S > W not possible")

    all_chunks = []

    for path in root_path.rglob("*"):
        # rsplit(separator, total_splits) returns an array, splits from the end of the string
        # path.name.rsplit('.', 1)[1]
        # path.suffix is better, directly gives the extension
        if not path.is_file() or path.suffix not in ALLOWED_EXTS:
            continue

        # discard null byte/ empty file
        raw_bytes = path.read_bytes()
        if raw_bytes == NULL or raw_bytes == 0:
            continue
        
        # try decoding, if invalid byte in file, continue
        try:
            text = raw_bytes.decode("utf-8", errors="strict")
        except UnicodeDecodeError:
            continue
        
        file_hash = sha256(raw_bytes)
        file_chunks = chunk_text(text, path, file_hash, W, stride)
        all_chunks.append(file_chunks)

    return all_chunks

def chunk_text(text, path : Path, file_hash : sha256, W, stride):
    print("chonky")