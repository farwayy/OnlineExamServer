"""Interactive reference client."""
import socket,json,argparse
from examserver.protocol import send_message,recv_message

def main():
 p=argparse.ArgumentParser(); p.add_argument('--host',default='127.0.0.1'); p.add_argument('--port',type=int,default=8765); p.add_argument('--student',default='student001'); a=p.parse_args()
 with socket.create_connection((a.host,a.port),timeout=10) as s:
  send_message(s,{'type':'LOGIN','student_id':a.student}); r=recv_message(s); print(json.dumps(r,indent=2)); token=r['token']
  for req in [{'type':'GET_PAPER','token':token},{'type':'SAVE','token':token,'question_id':'Q1','seq':1,'answer':'TCP is reliable and ordered.'},{'type':'HEARTBEAT','token':token}]:
   send_message(s,req); print(json.dumps(recv_message(s),indent=2))
  send_message(s,{'type':'SUBMIT','token':token,'answers':{'Q1':'TCP is reliable and ordered.'}}); print(json.dumps(recv_message(s),indent=2))
if __name__=='__main__':main()
