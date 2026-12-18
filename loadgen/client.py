import asyncio,random,time,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from examserver.protocol import HEADER,encode,decode_payload
class SimClient:
 def __init__(self,host,port,student,seed,slow=False): self.host=host;self.port=port;self.student=student;self.r=random.Random(seed);self.slow=slow;self.token=None;self.seq=0;self.lat=[];self.errors=0
 async def req(self,msg):
  t=time.perf_counter(); self.w.write(encode(msg)); await self.w.drain(); h=await self.rdr.readexactly(4); n=HEADER.unpack(h)[0]; data=await self.rdr.readexactly(n); self.lat.append(time.perf_counter()-t); return decode_payload(data)
 async def connect(self):
  self.rdr,self.w=await asyncio.open_connection(self.host,self.port)
  if self.token: return await self.req({'type':'RESUME','token':self.token})
  r=await self.req({'type':'LOGIN','student_id':self.student}); self.token=r['token']; return r
 async def run(self,duration=20,disconnect_prob=.05):
  await self.connect(); end=time.monotonic()+duration
  try:
   await self.req({'type':'GET_PAPER','token':self.token})
   while time.monotonic()<end:
    await asyncio.sleep(self.r.uniform(2,4))
    if self.r.random()<disconnect_prob:
     self.w.close(); await self.w.wait_closed(); await self.connect()
    self.seq+=1
    await self.req({'type':'SAVE','token':self.token,'question_id':f'Q{self.r.randint(1,3)}','seq':self.seq,'answer':'simulated answer'})
    await self.req({'type':'HEARTBEAT','token':self.token})
   await self.req({'type':'SUBMIT','token':self.token,'answers':{'simulated':True}})
  except Exception: self.errors+=1
  finally:
   if getattr(self,'w',None): self.w.close(); await self.w.wait_closed()
