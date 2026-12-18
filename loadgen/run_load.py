"""Configurable async load generator. Use only against your own lab server."""
import argparse,asyncio,csv,json,random,time,statistics
from client import SimClient
async def main_async(a):
 clients=[SimClient(a.host,a.port,f'student{i+1:05}',a.seed+i,a.slow_clients>i) for i in range(a.clients)]
 start=time.perf_counter()
 async def launch(i,c):
  if a.ramp_seconds: await asyncio.sleep(i*a.ramp_seconds/max(1,a.clients-1))
  await c.run(a.duration,a.disconnect_probability)
 await asyncio.gather(*(launch(i,c) for i,c in enumerate(clients)))
 elapsed=time.perf_counter()-start; vals=sorted(x for c in clients for x in c.lat); count=len(vals)
 pct=lambda p: vals[min(count-1,int((count-1)*p))] if count else 0
 out={'clients':a.clients,'elapsed_seconds':elapsed,'requests':count,'errors':sum(c.errors for c in clients),'throughput_rps':count/elapsed,'latency_seconds':{'p50':pct(.5),'p95':pct(.95),'p99':pct(.99)}}
 print(json.dumps(out,indent=2));
 with open(a.output,'w') as f: json.dump(out,f,indent=2)
def main():
 p=argparse.ArgumentParser();p.add_argument('--host',default='127.0.0.1');p.add_argument('--port',type=int,default=8765);p.add_argument('--clients',type=int,default=100);p.add_argument('--duration',type=int,default=20);p.add_argument('--ramp-seconds',type=int,default=10);p.add_argument('--disconnect-probability',type=float,default=.05);p.add_argument('--slow-clients',type=int,default=0);p.add_argument('--seed',type=int,default=42);p.add_argument('--output',default='load-result.json');p.add_argument('--slow',action='store_true');a=p.parse_args();asyncio.run(main_async(a))
if __name__=='__main__':main()
