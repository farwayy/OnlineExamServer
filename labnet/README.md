# Isolated transport experiments
Run only in a private lab/VM/Docker network with no route to the public Internet. Do not run SYN flood tools or other denial-of-service traffic against campus, public, or third-party systems.

`bash linux_tcp_snapshot.sh` captures kernel counters. For packet analysis, capture only your own test traffic with Wireshark/tcpdump. `tc netem` changes should be applied only to a disposable lab interface and reverted immediately. Record before/after sysctl values and restore them after each experiment.

This package intentionally does not include an attack generator. E7 should use a controlled, instructor-approved traffic profile or a provided isolated-lab harness.
