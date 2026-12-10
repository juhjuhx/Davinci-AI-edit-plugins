import json
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import Mock
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]/'scripts'))
import bridge as b


def rt(v,r=60): return {'value':v,'rate':r}
def span(s,d): return {'start_time':rt(s),'duration':rt(d)}
def fixture(path):
    def clip(s,d): return {'OTIO_SCHEMA':'Clip.2','source_range':span(s,d),'active_media_reference_key':'DEFAULT_MEDIA','media_references':{'DEFAULT_MEDIA':{'OTIO_SCHEMA':'ExternalReference.1','target_url':path.as_uri(),'available_range':span(0,600)}}}
    return {'OTIO_SCHEMA':'Timeline.1','metadata':{'moy':{'removed_gaps_ms':[{'start':2000,'end':3000}]}},'tracks':{'children':[{'kind':k,'children':[clip(0,120),clip(180,420)]} for k in ['Video','Audio']]}}
class BridgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.tmp.name);self.media=self.root/'中文 test.mp4';self.media.write_bytes(b'original')
        self.job=b.new_job(self.root/'jobs',self.media); self.otio=self.job/'cut.otio';self.srt=self.job/'cut.srt';self.otio.write_text(json.dumps(fixture(self.media)),encoding='utf-8');self.srt.write_text('1\n00:00:00,000 --> 00:00:09,000\n測試\n',encoding='utf-8');(self.job/'project.mosp').write_text('{}',encoding='utf-8')
    def tearDown(self): self.tmp.cleanup()
    def test_good(self): self.assertEqual(b.validate(self.job,self.otio,self.srt)['duration_seconds'],9)
    def test_source_change(self):
        self.media.write_bytes(b'changed')
        with self.assertRaises(ValueError): b.validate(self.job,self.otio,self.srt)
    def test_wrong_reference(self):
        self.otio.write_text(json.dumps(fixture(self.root/'other.mp4')))
        with self.assertRaises(ValueError): b.validate(self.job,self.otio,self.srt)
    def test_out_of_bounds(self):
        x=fixture(self.media);x['tracks']['children'][0]['children'][1]['source_range']=span(180,601);self.otio.write_text(json.dumps(x))
        with self.assertRaises(ValueError): b.validate(self.job,self.otio,self.srt)
    def test_overlap(self):
        x=fixture(self.media);x['tracks']['children'][0]['children'][1]['source_range']=span(60,420);self.otio.write_text(json.dumps(x))
        with self.assertRaises(ValueError): b.validate(self.job,self.otio,self.srt)
    def test_audio_mismatch(self):
        x=fixture(self.media);x['tracks']['children'][1]['children'][1]['source_range']=span(180,419);self.otio.write_text(json.dumps(x))
        with self.assertRaises(ValueError): b.validate(self.job,self.otio,self.srt)
    def test_subtitle_bounds(self):
        self.srt.write_text('1\n00:00:00,000 --> 00:00:10,000\nX\n')
        with self.assertRaises(ValueError): b.validate(self.job,self.otio,self.srt)
    def test_import_success(self):
        pool=Mock();pool.ImportTimelineFromFile.return_value=Mock();project=Mock();project.GetMediaPool.return_value=pool
        b.import_job(project,self.job,self.otio,self.srt);pool.ImportTimelineFromFile.assert_called_once();self.assertTrue((self.job/'import_receipt.json').exists())
    def test_import_failure(self):
        pool=Mock();pool.ImportTimelineFromFile.return_value=None;project=Mock();project.GetMediaPool.return_value=pool
        with self.assertRaises(RuntimeError): b.import_job(project,self.job,self.otio,self.srt)
        self.assertFalse((self.job/'import_receipt.json').exists())
    def test_no_overwrite(self): self.assertNotEqual(self.job,b.new_job(self.root/'jobs',self.media))
    def test_unapproved_export(self):
        x=fixture(self.media);x['metadata']={};self.otio.write_text(json.dumps(x))
        with self.assertRaises(ValueError): b.validate(self.job,self.otio,self.srt)
    def test_no_second_import(self):
        pool=Mock();project=Mock();project.GetMediaPool.return_value=pool;b.import_job(project,self.job,self.otio,self.srt)
        with self.assertRaises(ValueError): b.import_job(project,self.job,self.otio,self.srt)
    def test_cloud_opt_in(self):
        with self.assertRaises(ValueError): b.transcribe_args(self.media,self.job,'/app/MAW',provider='openai')
    def test_local_command(self):
        cmd=b.transcribe_args(self.media,self.job,'/app/MAW',source='/src/maw');self.assertIn('firered',cmd);self.assertIn('cpu',cmd);self.assertNotIn('--provider',cmd)
if __name__=='__main__': unittest.main()
