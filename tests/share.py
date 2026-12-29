"""Exercise the browser share integration with a substitute for the OS share sheet."""
from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as pw:
 b=pw.webkit.launch()
 p=b.new_page(**pw.devices['iPhone 11'],reduced_motion='reduce')
 p.set_default_timeout(90000)
 p.add_init_script("""Object.defineProperties(navigator,{
  canShare:{value:d=>d.files[0] instanceof File},
  share:{value:async d=>{let f=d.files[0];window.meta=[f.name,f.type,f.size];throw new DOMException('cancel','AbortError')}}
 })""")
 p.goto(sys.argv[1]);p.wait_for_function('ready');p.click("#skipGuide")
 p.tap('#enter');p.tap('#make');p.wait_for_function('!!pngURL')
 p.tap('#share')
 assert p.evaluate("meta[0]==='Relevant-2027.png' && meta[1]==='image/png' && meta[2]>100000 && final && !$('status').textContent")
 print('File and cancellation OK',p.evaluate('meta'))
 for w,h in [(320,568),(375,667),(414,715),(896,414)]:
  p.set_viewport_size(dict(width=w,height=h));p.wait_for_timeout(600)
  print(w,p.evaluate("Array.from(document.querySelectorAll('footer button'),b=>b.getBoundingClientRect().width)"))
  assert p.evaluate("Array.from(document.querySelectorAll('footer button')).every(b=>{let r=b.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.bottom<=innerHeight&&r.height>=44})")
 print('OK')
 b.close()
