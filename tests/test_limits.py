import unittest
from examserver.limits import NATRateLimiter


class LimitsTests(unittest.TestCase):
    def test_global_max_connections(self):
        lim = NATRateLimiter(max_connections=2, pre_login_ip_conn_limit=5)
        self.assertEqual(lim.acquire_connection("10.0.0.1"), (True, "ok"))
        self.assertEqual(lim.acquire_connection("10.0.0.2"), (True, "ok"))
        self.assertEqual(lim.acquire_connection("10.0.0.3"), (False, "server_max_connections_reached"))
        lim.release_connection("10.0.0.1")
        self.assertEqual(lim.acquire_connection("10.0.0.3"), (True, "ok"))

    def test_nat_ip_connection_limit(self):
        lim = NATRateLimiter(max_connections=10, pre_login_ip_conn_limit=2)
        self.assertEqual(lim.acquire_connection("192.168.1.10"), (True, "ok"))
        self.assertEqual(lim.acquire_connection("192.168.1.10"), (True, "ok"))
        self.assertEqual(lim.acquire_connection("192.168.1.10"), (False, "ip_connection_limit_reached"))
        # Different IP is unaffected
        self.assertEqual(lim.acquire_connection("192.168.1.11"), (True, "ok"))

    def test_per_session_rate_limit(self):
        lim = NATRateLimiter(per_session_rate_per_min=2)
        self.assertTrue(lim.allow_session_request("tok1"))
        self.assertTrue(lim.allow_session_request("tok1"))
        self.assertFalse(lim.allow_session_request("tok1"))
        # Another student behind the same NAT IP with a different token is unaffected
        self.assertTrue(lim.allow_session_request("tok2"))


if __name__ == "__main__":
    unittest.main()
