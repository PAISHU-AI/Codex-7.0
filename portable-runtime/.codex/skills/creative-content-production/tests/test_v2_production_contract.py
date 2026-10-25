from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]

class V2ProductionContractTests(unittest.TestCase):
    def read(self, rel): return (ROOT/rel).read_text(encoding='utf-8')
    def test_version_2(self): self.assertIn('version: "2.0.0"', self.read('SKILL.md'))
    def test_creative_dna_wired(self):
        self.assertTrue((ROOT/'references/creative-dna.md').exists())
        self.assertIn('Creative DNA', self.read('SKILL.md'))
    def test_orchestrator_wired(self):
        self.assertTrue((ROOT/'references/production-orchestrator.md').exists())
        self.assertIn('production-orchestrator.md', self.read('SKILL.md'))
    def test_image_at_asset_protocol(self):
        t=self.read('references/image-prompt.md')
        self.assertIn('@素材1',t); self.assertIn('锁定',t); self.assertIn('允许变化',t)
    def test_script_visual_tests(self):
        t=self.read('references/video-script.md')
        for x in ('无旁白','镜头必要性','时间变化'): self.assertIn(x,t)
    def test_video_motion_grammar(self):
        t=self.read('references/video-prompt.md')
        for x in ('主体运动','环境运动','摄影机运动','时间变化'): self.assertIn(x,t)
    def test_duration_contract(self):
        t=self.read('SKILL.md')+self.read('references/video-script.md')
        self.assertIn('10秒',t); self.assertIn('30秒',t)

if __name__=='__main__': unittest.main()
