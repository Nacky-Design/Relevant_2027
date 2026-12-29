"""python smoke.py https://example.org/folder/"""
import sys, pathlib
from playwright.sync_api import sync_playwright
from PIL import Image
url=sys.argv[1]
with sync_playwright() as pw:
 b=pw.webkit.launch()
 p=b.new_page(**pw.devices['iPhone 11'],accept_downloads=True)
 p.set_default_timeout(90000)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('response',lambda r:print(r.status,r.url[:100],flush=True))
 r=p.goto(url)
 assert r.ok
 def snap(name):
  if '--shots' in sys.argv:p.screenshot(path=name+'.jpg',scale='css',quality=92)
 def tap(id):p.tap('#'+id)
 p.wait_for_function('ready');p.click("#skipGuide")
 print(p.evaluate("Array.from(document.fonts,f=>[f.family,f.status])"))
 snap('hero12');tap('enter');p.wait_for_function("!document.querySelector('#controls').inert && scrollY>=innerHeight-1");p.wait_for_function("getComputedStyle(document.querySelector('#controls')).opacity==='1'")
 snap('settings12')
 def save(name):
  tap('make');p.wait_for_function('!!pngURL')
  with p.expect_download() as down:tap('save')
  path=name+'.png';down.value.save_as(path)
  im=Image.open(path);im.load();assert im.size==(2400,1600) and im.format=='PNG'
  print(name,pathlib.Path(path).stat().st_size,p.inner_text('#verse'),flush=True)
  snap(name);tap('paper');assert p.locator('#reader').is_visible()
  snap(name+'detail');tap('close');tap('back')
 for i in range(8):
  if i==4:p.locator('nav button').last.tap()
  box=p.locator('input').nth(i).bounding_box()
  p.touchscreen.tap(box['x']+box['width']-11,box['y']+box['height']/2)
 assert p.evaluate('levels.join("")')=='22223322'
 snap('work12');tap('shake');tap('all');assert p.evaluate('levels.join("")')=='22223322'
 print('undo ok')
 tap('shake');assert p.evaluate('levels.every(v=>!v)')
 save('clear12')
 tap('all');p.wait_for_timeout(2550)
 save('full12')
 assert p.evaluate('levels.join("")')=='22223322'
 assert not errors,errors
 print('OK',flush=True)
 b.close()
