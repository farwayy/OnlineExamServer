"""NAT-aware connection and rate limiting for the Online Exam Server.

Design rationale (Requirement F8 / Experiment E7):
- Campus labs place hundreds of students behind a shared public IP (NAT).
- Pre-login limits per IP are deliberately loose so legitimate lab cohorts can connect.
- Post-login limits are enforced per session token using a sliding window / token bucket
  so one misbehaving student cannot starve others on the same IP.
- A global hard active-connection cap protects the server from file-descriptor exhaustion.
"""
import threading
import time
from collections import defaultdict, deque


class NATRateLimiter:
    def __init__(
        self,
        max_connections: int = 2500,
        pre_login_ip_conn_limit: int = 500,
        pre_login_ip_rate_per_min: int = 600,
        per_session_rate_per_min: int = 60,
    ):
        self.max_connections = max_connections
        self.pre_login_ip_conn_limit = pre_login_ip_conn_limit
        self.pre_login_ip_rate_per_min = pre_login_ip_rate_per_min
        self.per_session_rate_per_min = per_session_rate_per_min

        self._lock = threading.Lock()
        self._active_total = 0
        self._active_by_ip: dict[str, int] = defaultdict(int)
        self._ip_login_hits: dict[str, deque[float]] = defaultdict(deque)
        self._session_hits: dict[str, deque[float]] = defaultdict(deque)

    def acquire_connection(self, client_ip: str) -> tuple[bool, str]:
        """Try to admit a new TCP connection from client_ip."""
        with self._lock:
            if self._active_total >= self.max_connections:
                return False, "server_max_connections_reached"
            if self._active_by_ip[client_ip] >= self.pre_login_ip_conn_limit:
                return False, "ip_connection_limit_reached"
            self._active_total += 1
            self._active_by_ip[client_ip] += 1
            return True, "ok"

    def release_connection(self, client_ip: str) -> None:
        """Release a previously admitted TCP connection."""
        with self._lock:
            if self._active_total > 0:
                self._active_total -= 1
            if self._active_by_ip[client_ip] > 0:
                self._active_by_ip[client_ip] -= 1
            if self._active_by_ip[client_ip] == 0:
                self._active_by_ip.pop(client_ip, None)

    def allow_pre_login(self, client_ip: str) -> bool:
        """Loose per-IP sliding-window rate limit for LOGIN attempts (NAT-friendly)."""
        now = time.monotonic()
        cutoff = now - 60.0
        with self._lock:
            q = self._ip_login_hits[client_ip]
            while q and q[0] < cutoff:
                q.popleft()
            if len(q) >= self.pre_login_ip_rate_per_min:
                return False
            q.append(now)
            return True

    def allow_session_request(self, token: str) -> bool:
        """Strict per-session-token sliding-window rate limit after login."""
        now = time.monotonic()
        cutoff = now - 60.0
        with self._lock:
            q = self._session_hits[token]
            while q and q[0] < cutoff:
                q.popleft()
            if len(q) >= self.per_session_rate_per_min:
                return False
            q.append(now)
            return True

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "active_total": self._active_total,
                "active_ips": len(self._active_by_ip),
                "max_connections": self.max_connections,
            }
