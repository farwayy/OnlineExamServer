import secrets, time
from . import protocol
from .store import Store
PAPER={"exam_id":"DEMO-CS-01","title":"Computer Science Fundamentals","duration_seconds":3600,"questions":[{"id":"Q1","text":"What does TCP provide?","marks":2},{"id":"Q2","text":"Define process scheduling.","marks":3},{"id":"Q3","text":"Explain database normalization.","marks":5}]}
class ExamService:
    def __init__(self,db_path,exam_seconds=3600): self.store=Store(db_path); self.exam_seconds=exam_seconds
    def handle(self,m):
        op=m.get('type','').upper()
        if op=='LOGIN':
            student=str(m.get('student_id','')).strip()
            if not student or len(student)>80: raise ValueError('valid student_id required')
            token=secrets.token_urlsafe(32); s=self.store.create_session(token,student,self.exam_seconds)
            return self.ack(s,token=token,action='LOGIN')
        if op=='RESUME':
            token=m.get('token',''); s=self.store.session(token)
            if not s: raise ValueError('invalid session token')
            return self.ack(s,action='RESUME',saved_answers=self.store.answers(token))
        token=m.get('token',''); s=self.store.session(token)
        if not s: raise ValueError('invalid session token')
        if op=='GET_PAPER': return self.ack(s,action='GET_PAPER',paper=PAPER)
        if op=='HEARTBEAT': return self.ack(s,action='HEARTBEAT')
        if op=='SAVE':
            qid=str(m.get('question_id','')); seq=m.get('seq'); answer=m.get('answer','')
            if not qid or not isinstance(seq,int) or seq<1: raise ValueError('question_id and positive integer seq required')
            result=self.store.save(token,qid,seq,answer)
            return self.ack(s,action='SAVE',**result)
        if op=='SUBMIT':
            result=self.store.submit(token,m.get('answers',{}))
            return self.ack(s,action='SUBMIT',**result)
        if op=='PING': return self.ack(s,action='PING')
        raise ValueError(f'unsupported request type: {op}')
    @staticmethod
    def ack(s,**extra):
        return {"type":"ACK","server_time":time.time(),"remaining_seconds":max(0,int(s['deadline']-time.time())),**extra}
