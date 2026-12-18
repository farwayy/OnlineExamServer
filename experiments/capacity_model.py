"""Small analytical capacity calculator; values are estimates, not measurements."""
import argparse,json
p=argparse.ArgumentParser();p.add_argument('--clients',type=int,default=2000);p.add_argument('--arrival-seconds',type=float,default=60);p.add_argument('--service-time-ms',type=float,default=25);p.add_argument('--close-rate',type=float,default=20);p.add_argument('--time-wait-seconds',type=float,default=60);p.add_argument('--heartbeat-seconds',type=float,default=30);a=p.parse_args()
lam=a.clients/a.arrival_seconds; w=a.service_time_ms/1000
print(json.dumps({'arrival_rate_per_second':lam,'little_law_in_service_estimate':lam*w,'time_wait_sockets_estimate':a.close_rate*a.time_wait_seconds,'heartbeat_detection_bound_seconds':a.heartbeat_seconds*2,'note':'Idealized calculations; validate with measured queueing, kernel counters and client timings.'},indent=2))
