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
    # splitting the paragraphs into blocks,
    # we'll decide block wise how to split/ merge/ put as it is
    blocks = text.split('\n\n')
    chunks = []

    buffer_text = ""
    buffer_start = 0
    
    for block in blocks:

        # para too big, split it
        if len(block) > W + stride:
            curr_buff = len(buffer_text)
            if buffer_text.strip() != "":
                # merge into the incoming block
                chunks.append(Chunk("", path, file_hash, buffer_text + block[0 : W + stride - curr_buff], buffer_start))
                buffer_start += W + stride - curr_buff
                buffer_text = ""

            for i in range(W + stride, len(block) - stride, W):
                chunks.append(Chunk("", path, file_hash, block[i : i + W + stride], buffer_start))
                buffer_start += i + W + stride
            
            buffer_text = block[buffer_start:]
        
        else:
            buffer_text += block

        if buffer_text >= W + stride:
            chunks.append(Chunk("", path, file_hash, buffer_text[0 : W + stride], buffer_start))
            buffer_text = buffer_text[W + stride:]
        
    if buffer_text.strip() == "":
        chunks.append(Chunk("", path, file_hash, buffer_text[0 : W + stride], buffer_start))
    
    
    return chunks
