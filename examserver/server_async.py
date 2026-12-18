import asyncio,socket,logging,time
from config import Config
from .protocol import HEADER,decode_payload,encode,ProtocolError
from .core import ExamService
from .metrics import Metrics
logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s')
class AsyncExamServer:
    def __init__(self,config=None): self.cfg=config or Config(); self.service=ExamService(self.cfg.db_path,self.cfg.exam_seconds); self.metrics=Metrics(); self.active=0; self.lock=asyncio.Lock()
    async def client(self,reader,writer):
        peer=writer.get_extra_info('peername'); self.active+=1; self.metrics.inc('accepted')
        sock=writer.get_extra_info('socket')
        if sock:
            sock.setsockopt(socket.SOL_SOCKET,socket.SO_KEEPALIVE,1); sock.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
        try:
            while True:
                start=time.perf_counter()
                try:
                    head=await asyncio.wait_for(reader.readexactly(4),self.cfg.read_timeout)
                    size=HEADER.unpack(head)[0]
                    if size<2 or size>self.cfg.max_frame: raise ProtocolError('invalid frame length')
                    payload=await asyncio.wait_for(reader.readexactly(size),self.cfg.read_timeout)
                    msg=decode_payload(payload); self.metrics.inc('requests')
                    try: result=await asyncio.to_thread(self.service.handle,msg)
                    except (ValueError,KeyError,TypeError) as e: result={'type':'ERROR','error':str(e)}; self.metrics.inc('application_errors')
                    writer.write(encode(result,self.cfg.max_frame)); await writer.drain(); self.metrics.observe(time.perf_counter()-start)
                except asyncio.IncompleteReadError: self.metrics.inc('disconnects'); break
                except asyncio.TimeoutError: self.metrics.inc('read_timeouts'); break
                except ProtocolError: self.metrics.inc('protocol_errors'); break
        except (ConnectionError,OSError): self.metrics.inc('socket_errors')
        finally:
            self.active-=1; writer.close()
            try: await writer.wait_closed()
            except Exception: pass
    async def run(self):
        server=await asyncio.start_server(self.client,self.cfg.host,self.cfg.port,backlog=self.cfg.backlog,limit=self.cfg.max_frame+4)
        logging.info('async server listening on %s:%s',self.cfg.host,self.cfg.port)
        async with server: await server.serve_forever()
async def main(): await AsyncExamServer().run()
if __name__=='__main__': asyncio.run(main())
