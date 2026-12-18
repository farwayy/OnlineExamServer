import unittest,tempfile,os
from examserver.store import Store
class StoreTests(unittest.TestCase):
 def setUp(self): self.tmp=tempfile.TemporaryDirectory();self.s=Store(os.path.join(self.tmp.name,'x.db'));self.s.create_session('tok','s1',1000)
 def tearDown(self):self.tmp.cleanup()
 def test_save_idempotent(self):
  self.assertFalse(self.s.save('tok','Q1',1,'A')['duplicate']);self.assertTrue(self.s.save('tok','Q1',1,'A')['duplicate']);self.assertEqual(len(self.s.answers('tok')),1)
 def test_submit_idempotent(self):
  self.assertFalse(self.s.submit('tok',{})['duplicate']);self.assertTrue(self.s.submit('tok',{})['duplicate'])
 def test_restart_persistence(self):
  self.s.save('tok','Q2',2,'persist'); s2=Store(self.s.path);self.assertEqual(s2.answers('tok')[0]['answer'],'persist')
if __name__=='__main__':unittest.main()
