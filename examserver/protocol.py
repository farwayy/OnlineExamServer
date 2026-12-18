"""Length-prefixed JSON protocol over TCP (4-byte unsigned network-order length)."""
import json, struct
HEADER = struct.Struct("!I")
class ProtocolError(Exception): pass

def encode(message: dict, max_frame=1_048_576) -> bytes:
    if not isinstance(message, dict): raise ProtocolError("message must be a JSON object")
    payload=json.dumps(message,separators=(",",":"),ensure_ascii=False).encode("utf-8")
    if not payload or len(payload)>max_frame: raise ProtocolError("frame size outside allowed range")
    return HEADER.pack(len(payload))+payload

def decode_payload(payload: bytes) -> dict:
    try: obj=json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError,json.JSONDecodeError) as e: raise ProtocolError("invalid JSON frame") from e
    if not isinstance(obj,dict): raise ProtocolError("JSON frame must contain an object")
    return obj

def recv_exact(sock, n):
    chunks=[]; remaining=n
    while remaining:
        part=sock.recv(remaining)
        if not part: raise EOFError("peer closed connection")
        chunks.append(part); remaining-=len(part)
    return b"".join(chunks)

def recv_message(sock, max_frame=1_048_576):
    size=HEADER.unpack(recv_exact(sock,HEADER.size))[0]
    if size<2 or size>max_frame: raise ProtocolError(f"invalid frame length: {size}")
    return decode_payload(recv_exact(sock,size))

def send_message(sock, message, max_frame=1_048_576): sock.sendall(encode(message,max_frame))
