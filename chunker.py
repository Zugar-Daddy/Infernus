import dataclasses
from pathlib import Path

@dataclasses.dataclass
class Chunk:
    chunk_id, file_path, file_hash, text, char_offset

ALLOWED_EXTS = {'.txt', '.md', '.py', '.cpp', '.h', '.c', '.rst', '.csh', '.sh', '.fish'}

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

        
        