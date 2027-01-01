from dataclasses import dataclass
from pathlib import Path
from hashlib import sha256

@dataclass
class Chunk:
    chunk_id : str
    file_path : Path
    file_hash : str
    text : str
    char_offset : int

ALLOWED_EXTS = {'.txt', '.md', '.py', '.cpp', '.h', '.c', '.rst', '.csh', '.sh', '.fish'}

# appends files into chunks, the text is chunked by chunk_text
def ingest_directory(root_path : Path, W = 1000, O = 150):
    # W is window size, O is overlap, S is the total steps one takes for index is stride
    stride = W - O
    if stride <= 0: raise ValueError("O > W not possible")

    all_chunks = []

    for path in root_path.rglob("*"):
        # rsplit(separator, total_splits) returns an array, splits from the end of the string
        # path.name.rsplit('.', 1)[1]
        # path.suffix is better, directly gives the extension
        if not path.is_file() or path.suffix.lower() not in ALLOWED_EXTS:
            continue

        # discard null byte/ empty file
        raw_bytes = path.read_bytes()
        if not raw_bytes or b"\x00" in raw_bytes:
            continue
        
        # try decoding, if invalid byte in file, continue
        try:
            text = raw_bytes.decode("utf-8", errors="strict")
        except UnicodeDecodeError:
            continue
        
        file_hash = sha256(raw_bytes).hexdigest() # hexdigest returns the string that u need
        file_chunks = chunk_text(text, path, file_hash, W, stride)
        all_chunks.extend(file_chunks)

    return all_chunks

def chunk_text(text, path : Path, file_hash : str, W, stride):
    # splitting the paragraphs into blocks,
    # we'll decide block wise how to split/ merge/ put as it is
    blocks = text.split('\n\n')
    chunks = []

    buffer_text = ""
    buffer_start = 0
    cursor = 0

    # this is how ids are made f
    def make_id(offset):
        return sha256(f"{path}:{offset}".encode()).hexdigest()[:16]

    for block in blocks:
        block_offset = cursor
        cursor += len(block) + 2

        # para too big, split it
        if len(block) > W:
            if buffer_text.strip() != "":
                # merge into the incoming block
                chunks.append(Chunk(make_id(buffer_start), path, file_hash, buffer_text, buffer_start))
                buffer_text = ""

            # dealing with the remaining block
            pos = 0
            while pos + W < len(block):
                chunks.append(Chunk(make_id(block_offset + pos), path, file_hash, block[pos : pos + W], block_offset + pos))
                pos += stride

            if pos < len(block):
                buffer_text = block[pos:] + "\n\n"
                buffer_start = block_offset + pos
        
        elif block.strip():
            if buffer_text == "":
                buffer_start = block_offset
            buffer_text += block + '\n\n'

        while len(buffer_text) >= W:
            chunks.append(Chunk(make_id(buffer_start), path, file_hash, buffer_text[0 : W], buffer_start))
            buffer_text = buffer_text[stride:]
            buffer_start += stride
        
    if buffer_text.strip() != "":
        chunks.append(Chunk(make_id(buffer_start), path, file_hash, buffer_text, buffer_start))    
    
    return chunks
