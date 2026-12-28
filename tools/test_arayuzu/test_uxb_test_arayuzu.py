"""Isolated test-centre checks; uses temporary fake compiler, not uXBasic.
Run: python tools/test_arayuzu/test_uxb_test_arayuzu.py
"""
import importlib.util, os, sys, tempfile, unittest, json, threading, time
from pathlib import Path
from unittest.mock import patch
p=Path(__file__).with_name('uxb_test_arayuzu.py').resolve()
spec=importlib.util.spec_from_file_location('ui',p); ui=importlib.util.module_from_spec(spec); spec.loader.exec_module(ui)
class Test(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name); eski=ui.REPO;ui.REPO=str(self.root);self.addCleanup(setattr,ui,'REPO',eski)
  self.src=self.root/'tests'/'grp'/'one.uxb';self.src.parent.mkdir(parents=True);self.src.write_text('ok')
  self.exp=self.src.parent/'expected';self.exp.mkdir()
  self.exe=self.root/'fake_uxb';self.exe.write_text("""#!/usr/bin/env python3
import sys,pathlib,os
a=sys.argv[1:]; op=a[0]; text=pathlib.Path(a[1]).read_text()
if text=='bad': print('FAILED');sys.exit(7)
if text=='empty': sys.exit(0)
if op=='bld':
 p=pathlib.Path(a[a.index('-o')+1]);p.write_text('#!/usr/bin/env python3\\nprint("OK")\\n');p.chmod(0o755)
elif op=='jsw':
 pathlib.Path(a[a.index('--js-out')+1]).write_text('OK')
elif op=='wat':
 p=pathlib.Path(a[a.index('--wasm-out')+1]);p.write_text('WASM');(p.parent/'run_wasm.js').write_text('OK')
else: print('OK')
""");self.exe.chmod(0o755)
  self.node=self.root/'node';self.node.write_text('#!/usr/bin/env python3\nprint("OK")\n');self.node.chmod(0o755)
  self.w2w=self.root/'tools'/'wabt'/'bin'/'wat2wasm.exe';self.w2w.parent.mkdir(parents=True);self.w2w.touch()
  # The fixtures are Python scripts, not real Windows PE binaries.
  # Keep the real subprocess/cancellation path, route only fixture executables to Python.
  original_kos=ui.kos
  def portable_kos(args,*a,**kw):
   target=Path(args[0])
   if target in (self.exe,self.node) or (target.name.startswith('out_') and target.suffix=='.exe'):
    if target.is_file(): args=[sys.executable,*args]
    else: return 'BASLATILAMADI: fixture missing',-2,False
   return original_kos(args,*a,**kw)
  mock=patch.object(ui,'kos',side_effect=portable_kos);mock.start();self.addCleanup(mock.stop)
 def tearDown(self):self.t.cleanup()
 def expect(self, s='OK'):
  (self.exp/'one.txt').write_text(s)
 def run_test(self,m='AST'):
  return ui.test_sonucu(str(self.src),m,ui.beklenti(str(self.src)),str(self.exe),'')
 def test_six_motors(self):
  self.expect()
  with patch.object(ui,'node_yolu',return_value=str(self.node)):
   r=ui.matris_kos(str(self.root/'tests'),ui.MOTORLAR,str(self.exe),'',2,recursive=True)
  self.assertEqual(len(r),6);self.assertTrue(all(x['durum']=='GECTI' for x in r),r)
  self.assertTrue(all(x['ham'] and x['kaynak_sha256'] for x in r))
 def test_no_expected_empty_not_pass(self):
  self.src.write_text('empty');self.assertEqual(self.run_test()['durum'],'YOK')
 def test_explicit_empty_pass(self):
  self.src.write_text('empty');self.expect('');self.assertEqual(self.run_test()['durum'],'GECTI')
 def test_rc_without_expectation_fails_positive(self):
  self.src.write_text('bad');self.expect('FAILED');self.assertEqual(self.run_test()['durum'],'KALDI')
 def test_explicit_negative(self):
  self.src.write_text('bad');(self.exp/'one.contains.txt').write_text('ALL=FAILED');(self.exp/'one.rc.txt').write_text('ALL=7');self.assertEqual(self.run_test()['durum'],'GECTI')
 def test_missing_compiler_not_negative_pass(self):
  (self.exp/'one.rc.txt').write_text('ALL=-2');self.exe.unlink();self.assertEqual(self.run_test()['durum'],'BLOKE')
 def test_excluded_engine(self):
  self.expect();(self.exp/'one.engines.txt').write_text('MIR');r=self.run_test();self.assertEqual(r['durum'],'YOK');self.assertEqual(r['ham'],[])
 def test_missing_node(self):
  self.expect()
  with patch.object(ui,'node_yolu',return_value=''): self.assertEqual(self.run_test('JS')['durum'],'BLOKE')
 def test_recursive_distinct(self):
  p=self.root/'xtestx'/'grp';p.mkdir(parents=True);(p/'one.uxb').write_text('ok');(p/'one.bas').write_text('ok')
  (p/'expected').mkdir();(p/'expected'/'fake.uxb').touch()
  self.assertEqual(len(ui.klasor_programlari(self.root/'xtestx','',True)),2)
  self.assertEqual(ui.klasor_programlari(self.root/'xtestx'),[])
  self.assertEqual(len(ui.klasor_programlari(self.root/'xtestx','grp/one.bas',True)),1)
 def test_same_basename_different_paths(self):
  self.expect();q=self.root/'tests'/'other';q.mkdir();(q/'one.uxb').write_text('ok')
  r=ui.matris_kos(str(self.root/'tests'),['AST'],str(self.exe),'',recursive=True)
  self.assertEqual(len({x['program'] for x in r}),2)
 def test_cancel_before_start(self):
  e=threading.Event();e.set();r=ui.matris_kos(str(self.src.parent),['AST'],str(self.exe),'',durdur=e)
  self.assertEqual(r[0]['durum'],'IPTAL')
 def test_terminate_silent(self):
  e=threading.Event();threading.Timer(.25,e.set).start();r=ui.komut_kos([sys.executable,'-c','import time;time.sleep(30)'],dict(os.environ),durdur=e);self.assertEqual(r['durum'],'IPTAL');self.assertLess(r['sure_sn'],5)
 def test_timeout(self):
  o,rc,timeout=ui.kos([sys.executable,'-c','import time;time.sleep(30)'],str(self.root),dict(os.environ),sure=.1)
  self.assertTrue(timeout);self.assertEqual(rc,-1)
 def test_tool_exit_nonzero(self):
  r=ui.komut_kos([sys.executable,'-c','print("tool");raise SystemExit(3)'],dict(os.environ))
  self.assertEqual(r['rc'],3);self.assertEqual(r['durum'],'HATA');self.assertIn('tool',r['log'])
 def test_tool_missing(self):
  self.assertEqual(ui.komut_kos([str(self.root/'absent')],dict(os.environ))['durum'],'BLOKE')
 def test_pkg_manifest_discovery(self):
  x=self.root/'xtestx';(x/'_runners').mkdir(parents=True);(x/'_meta').mkdir();(x/'_runners'/'run_xtestx_source_tests.py').touch()
  self.assertFalse(ui.paketler())
  (x/'_meta'/'active_tests.json').write_text('[]')
  (x/'generated_expected_surface'/'_expected').mkdir(parents=True);(x/'generated_expected_surface'/'_expected'/'expected_manifest.json').write_text('{}')
  (self.root/'run_xtestx_expected_tests.py').touch();self.assertEqual(len(ui.paketler()),3)
 def test_pkg_reported(self):
  p=self.root/'r.py';p.write_text('print("Toplam: 10 PASS: 10 FAIL: 0")')
  r=ui.paket_kos(str(p),[],str(self.exe),'');self.assertEqual(r['durum'],'BILDIRILDI');self.assertEqual(r['gecti'],10)
 def test_pkg_zero(self):
  p=self.root/'r.py';p.write_text('print("Toplam: 0 PASS: 0 FAIL: 0")')
  self.assertEqual(ui.paket_kos(str(p),[],str(self.exe),'')['durum'],'DOGRULANMADI')
 def test_native_csv(self):
  d=self.root/'reports'/'native';d.mkdir(parents=True);csv=d/'expected_results.csv';csv.write_text('source,phase,status,rc,detail\nx.uxb,run,PASS_NEGATIVE,124,TIMEOUT\n')
  p=self.root/'r.py';p.write_text('print('+repr(json.dumps({'schema':'uxb-expected-run-summary-1','total':1,'pass':1,'fail':0,'results_csv':str(csv)}))+')')
  r=ui.paket_kos(str(p),[],str(self.exe),'');self.assertEqual(r['durum'],'DOGRULANMADI');self.assertEqual(len(r['satirlar']),1)
 def test_history_diff(self):
  self.expect();a=self.run_test();b=dict(a,durum='KALDI',cikti='BAD')
  m=ui.kosu_bilgisi(str(self.exe),'');x=ui.gecmis_kaydet('matris',m,[a]);y=ui.gecmis_kaydet('matris',m,[b])
  self.assertNotEqual(x,y);diff=ui.karsilastir(ui.rapor_oku(x),ui.rapor_oku(y));self.assertIn('GECTI -> KALDI',diff);self.assertIn('+BAD',diff)
 def test_legacy_report(self):
  p=self.root/'old.json';p.write_text(json.dumps({'bilgi':{},'sonuc':[]}))
  self.assertEqual(ui.rapor_oku(p)['tur'],'matris')
 def test_atomic_save_and_stale(self):
  h=ui.sha(self.src);ui.dosya_kaydet(self.src,'DIM x\n',h,True,'\r\n')
  self.assertTrue(self.src.read_bytes().startswith(b'\xef\xbb\xbf'));self.assertIn(b'\r\n',self.src.read_bytes())
  with self.assertRaises(ValueError):ui.dosya_kaydet(self.src,'bad',h)
 def test_tools_discovery_and_args(self):
  p=self.root/'tool_py'/'my tool.py';p.parent.mkdir();p.touch();q=self.root/'tools'/'third_party';q.mkdir();(q/'skip.py').touch()
  self.assertIn('tool_py/my tool.py',ui.araclar());self.assertNotIn('tools/third_party/skip.py',ui.araclar())
  self.assertEqual(ui.arac_komutu(p,['--name','a b']),[sys.executable,str(p),'--name','a b'])
 def test_cli_unknown_expectation_exit_one(self):
  rc=ui.cli(['--uxb',str(self.exe),'matris',str(self.src.parent),'--motorlar','AST'])
  self.assertEqual(rc,1);self.assertEqual(len(list(ui.gecmis_dizini().glob('*.json'))),1)
if __name__=='__main__':unittest.main(verbosity=2)
