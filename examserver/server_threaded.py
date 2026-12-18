import socketserver,socket,time,json,logging,threading
from config import Config
from .protocol import recv_message,send_message,ProtocolError
from .core import ExamService
from .metrics import Metrics
logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s')
class ThreadedExamServer:
    def __init__(self,config=None):
        self.cfg=config or Config(); self.service=ExamService(self.cfg.db_path,self.cfg.exam_seconds); self.metrics=Metrics(); self.sem=threading.BoundedSemaphore(self.cfg.max_connections)
        outer=self
        class Handler(socketserver.BaseRequestHandler):
            def handle(self):
                sock=self.request; sock.settimeout(outer.cfg.read_timeout); sock.setsockopt(socket.SOL_SOCKET,socket.SO_KEEPALIVE,1); sock.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
                outer.metrics.inc('accepted')
                while True:
                    start=time.perf_counter()
                    try:
                        m=recv_message(sock,outer.cfg.max_frame); outer.metrics.inc('requests')
                        try: response=outer.service.handle(m)
                        except (ValueError,KeyError,TypeError) as e: response={"type":"ERROR","error":str(e)}; outer.metrics.inc('application_errors')
                        send_message(sock,response,outer.cfg.max_frame); outer.metrics.observe(time.perf_counter()-start)
                    except (EOFError,ConnectionError): outer.metrics.inc('disconnects'); break
                    except socket.timeout: outer.metrics.inc('read_timeouts'); break
                    except ProtocolError as e: outer.metrics.inc('protocol_errors'); logging.warning('protocol error: %s',e); break
                    except OSError: outer.metrics.inc('socket_errors'); break
        class TCP(socketserver.ThreadingTCPServer):
            allow_reuse_address=True; daemon_threads=True; request_queue_size=outer.cfg.backlog
            def process_request(self,request,client_address):
                if not outer.sem.acquire(False):
                    outer.metrics.inc('connection_rejections'); request.close(); return
                try: super().process_request(request,client_address)
                except: outer.sem.release(); raise
            def process_request_thread(self,request,client_address):
                try: super().process_request_thread(request,client_address)
                finally: outer.sem.release()
        self.server=TCP((self.cfg.host,self.cfg.port),Handler)
    def serve_forever(self):
        logging.info('threaded server listening on %s:%s',*self.server.server_address); self.server.serve_forever()
    def shutdown(self): self.server.shutdown(); self.server.server_close()
if __name__=='__main__': ThreadedExamServer().serve_forever()
