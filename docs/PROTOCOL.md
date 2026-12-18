# Application protocol v1
TCP is a byte stream. Every message is a 4-byte unsigned big-endian payload length followed by UTF-8 JSON object bytes. Maximum frame defaults to 1 MiB. A connection can carry multiple requests. The server responds with one JSON frame per request.

Requests: `LOGIN {student_id}`, `GET_PAPER {token}`, `SAVE {token,seq,question_id,answer}`, `HEARTBEAT {token}`, `RESUME {token}`, `SUBMIT {token,answers}`, `PING {token}`. Replies are `ACK` with `server_time` and `remaining_seconds`, or `ERROR` with an error description. Client sequence numbers make SAVE retries idempotent. The token is a 256-bit URL-safe random bearer credential; protect it as a password. The server clock/deadline is authoritative.

SAVE and SUBMIT use SQLite WAL with `synchronous=FULL`; success is returned only after the transaction commits. This favors durability over peak throughput. Group commit is not enabled in this reference implementation.
