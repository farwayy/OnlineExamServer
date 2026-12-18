import threading,time,collections,json
class Metrics:
    def __init__(self): self.lock=threading.Lock(); self.counts=collections.Counter(); self.latencies=[]; self.started=time.time()
    def inc(self,key,n=1):
        with self.lock:self.counts[key]+=n
    def observe(self,seconds):
        with self.lock:self.latencies.append(seconds)
    def snapshot(self):
        with self.lock:
            vals=sorted(self.latencies); n=len(vals)
            pct=lambda p: vals[min(n-1,int((n-1)*p))] if n else 0
            return {"uptime_seconds":round(time.time()-self.started,2),"counters":dict(self.counts),"latency_seconds":{"count":n,"p50":pct(.50),"p95":pct(.95),"p99":pct(.99)}}
