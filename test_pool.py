import json, unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from skills.offerpilot.scripts.pool import run

class PoolTest(unittest.TestCase):
 def test_ingest_deduplicates_and_next(self):
  with TemporaryDirectory() as d:
   db=Path(d)/'jobs.db'; f=Path(d)/'cards.json'
   cards=[{'job_id':'boss:1','source':'boss','company':'A','title':'AI产品','status':'new'}, {'job_id':'boss:1','source':'boss','company':'A2','title':'AI产品更新','status':'new'}, {'job_id':'boss:2','source':'boss','company':'B','title':'运营','status':'skipped'}]
   f.write_text(json.dumps(cards),encoding='utf8')
   self.assertEqual(run(db,'ingest',f)['ingested'],3)
   self.assertEqual(len(run(db,'next')),1)
   self.assertEqual(run(db,'update',status='eligible',job_id='boss:1')['status'],'eligible')
   self.assertEqual(len(run(db,'next')),0)
   self.assertEqual(run(db,'list')[0]['job_id'],'boss:1')

 def test_expire_only_stale_jobs_from_requested_platform(self):
  with TemporaryDirectory() as d:
   db=Path(d)/'jobs.db'; f=Path(d)/'cards.json'
   f.write_text(json.dumps([
    {'job_id':'boss:old','source':'boss','company':'A','title':'旧岗位','status':'new'},
    {'job_id':'demo:old','source':'demo','company':'B','title':'其他平台','status':'new'},
   ]),encoding='utf8')
   run(db,'ingest',f)
   import sqlite3
   con=sqlite3.connect(db)
   con.execute("UPDATE jobs SET last_seen_utc='2026-01-01 00:00:00'")
   con.commit(); con.close()
   self.assertEqual(run(db,'expire',source='boss',expire_before='2026-02-01 00:00:00')['expired'],1)
   rows={r['job_id']:r['status'] for r in run(db,'list')}
   self.assertEqual(rows['boss:old'],'expired')
   self.assertEqual(rows['demo:old'],'new')

if __name__=='__main__': unittest.main()
