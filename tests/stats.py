"""Run against temporary data only. Requires PHP CLI and Python 3 on Linux."""
import json,os,signal,socket,subprocess,tempfile,time,urllib.request,urllib.error
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
 with socket.socket() as sock:
  sock.bind(('127.0.0.1',0))
  host='127.0.0.1:'+str(sock.getsockname()[1])
 proc=subprocess.Popen([os.getenv('PHP','php'),'-S',host,'-t',str(root)],start_new_session=True,
  env=dict(os.environ,PHP_CLI_SERVER_WORKERS='4',RELEVANT_STATS_DIR=tmp),stderr=subprocess.DEVNULL)
 def call(i=None,choices=None):
  body=None if i is None else json.dumps(dict(id=f'{i:032x}',choices=choices)).encode()
  req=urllib.request.Request('http://'+host+'/stats.php',body,{'Content-Type':'application/json'})
  with urllib.request.urlopen(req,timeout=6) as res:return json.load(res)
 try:
  time.sleep(.6)
  assert call()['count']==0
  with ThreadPoolExecutor(12) as pool:
   list(pool.map(lambda i:call(i,[0]*8),range(48)))
  assert call()['count']==48
  for _ in range(2):
   stats=call(5,[2,2,2,2,3,3,2,2])
   assert stats['count']==48 and stats['facts']==[1,0,1] and stats['totals'][5]==[47,0,0,1]
  for invalid in [[0]*7,[3]*8,[True]*8]:
   try:call(49,invalid)
   except urllib.error.HTTPError as e:assert e.code==400
   else:raise AssertionError('invalid vote accepted')
  assert call()==stats
  print('OK: 48 concurrent votes, replacement, duplicate, invalid values')
 finally:
  os.killpg(proc.pid,signal.SIGTERM)
  proc.wait()
