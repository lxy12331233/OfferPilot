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

if __name__=='__main__': unittest.main()
