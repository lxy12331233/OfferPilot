import json, unittest
from skills.offerpilot.scripts.evidence import render
class EvidenceTest(unittest.TestCase):
 def test_render(self):
  s=render({'jobs':[{'company':'A','title':'AI产品','tier':'匹配','evidence':{'fit':[['评测','直接','44项测试']], 'skills':[], 'work':[]},'checks':{'met':['每周4天'],'failed':[],'unknown':[]}}]})
  self.assertIn('A · AI产品',s); self.assertIn('44项测试',s); self.assertIn('满足：每周4天',s)
if __name__=='__main__': unittest.main()
