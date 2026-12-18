# Test and experiment plan
Run unit tests first. Then run each server separately and use `loadgen/run_load.py` against it. Start with 10, 100, 500, 1000, then 2000 clients; increase gradually while monitoring CPU, memory, file descriptors and kernel queues. Use at least five runs per setting with recorded seeds and identical host/runtime conditions.

| Experiment | Procedure | Measurements |
|---|---|---|
| E1 concurrency | compare threaded and asyncio at 100–2000 clients | throughput, p50/p95/p99, CPU, RAM, FDs, errors |
| E2 accept/SYN queues | vary backlog and OS queue settings in isolated Linux VM | setup latency, ListenOverflows, ListenDrops, SYN retransmits |
| E3 submit burst | schedule clients to submit together; compare TCP_NODELAY and durability policy | ACK latency, fairness, commit time, loss |
| E4 connection reuse | persistent protocol vs reconnect-per-action test client | TIME_WAIT, ephemeral ports, failures |
| E5 recovery | disconnect/reconnect and kill/restart server after ACKed saves | restored answers, duplicates, recovery time |
| E6 path classes | use controlled delay/loss profiles for broadband/mobile-like clients | per-group latency, Jain fairness, heartbeat detection |
| E7 overload hardening | instructor-approved isolated test only | legitimate-client success, rejection rate, queue pressure |
| E8 socket tuning | compare NODELAY/buffers with packet capture | packetization, RTT, throughput, fairness |

For each configuration: minimum five repetitions with different seeds; report mean and 95% confidence interval. Save raw JSON outputs, OS/kernel details, `ss -s`, `/proc/net/sockstat`, `nstat`, and packet captures. Do not invent or extrapolate benchmark results.
