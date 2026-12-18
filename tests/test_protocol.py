import unittest,socket,threading
from examserver.protocol import encode,recv_message,ProtocolError
class ProtocolTests(unittest.TestCase):
 def test_partial_delivery(self):
  a,b=socket.socketpair(); data=encode({'type':'PING'})
  def writer():
   for byte in data: a.send(bytes([byte]))
   a.close()
  t=threading.Thread(target=writer);t.start();self.assertEqual(recv_message(b),{'type':'PING'});b.close();t.join()
 def test_bad_frame(self):
  a,b=socket.socketpair();a.sendall(b'\x00\x20\x00\x00');
  with self.assertRaises(ProtocolError):recv_message(b,100)
  a.close();b.close()
if __name__=='__main__':unittest.main()
