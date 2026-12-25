import json, unittest
from skills.offerpilot.scripts.evidence import render
class EvidenceTest(unittest.TestCase):
 def test_render(self):
  s=render({'jobs':[{'company':'A','title':'AI产品','tier':'匹配','evidence':{'fit':[['评测','直接','44项测试']], 'skills':[], 'work':[]},'checks':{'met':['每周4天'],'failed':[],'unknown':[]}}]})
  self.assertIn('A · AI产品',s); self.assertIn('44项测试',s); self.assertIn('满足：每周4天',s)

 def test_render_keeps_source_anchor(self):
  s=render({'jobs':[{'company':'A','title':'AI产品','evidence':{
   'fit':[['评测','直接',{'text':'完成离线测试','source_id':'experience:offerpilot','anchor':'project-result'}]],
   'skills':[], 'work':[]}, 'checks':{}}]})
  self.assertIn('来源：experience:offerpilot#project-result',s)

 def test_source_object_requires_stable_id(self):
  with self.assertRaises(ValueError):
   render({'jobs':[{'evidence':{'fit':[['评测','直接',{'text':'无编号'}]]}}]})
if __name__=='__main__': unittest.main()
