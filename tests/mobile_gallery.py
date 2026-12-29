"""Check fixed mobile controls, scrollable results and interactive card in WebKit."""
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.webkit.launch()
 p=b.new_page(**pw.devices['iPhone 11'],reduced_motion='reduce')
 p.set_default_timeout(65000)
 p.goto(sys.argv[1])
 p.wait_for_function("ready")
 p.tap('#beginYear')
 p.wait_for_timeout(320)
 assert p.evaluate('hero && scrollY===0 && sound.paused')
 p.tap('#enter')
 p.wait_for_function("!$('controls').inert")
 p.tap('#all')
 p.tap('#make')
 p.wait_for_function('!!pngURL')
 for w,h in [(320,568),(390,648),(414,896)]:
  p.set_viewport_size(dict(width=w,height=h))
  p.wait_for_timeout(400)
  def check(page):
   y=p.evaluate("""id=>{
    const r=document.querySelector(id+' .pageTurns').getBoundingClientRect()
    const logo=$('galleryHome').getBoundingClientRect()
    if(Math.abs(logo.left+logo.width/2-innerWidth/2)>1 || !logo.height || r.bottom>innerHeight+1)throw Error('header/footer')
    return r.y
   }""",page)
   return y
  y=check('#finish')
  assert not p.is_visible('#verse')
  p.tap('#paper')
  p.wait_for_selector('#detail #fx')
  p.tap('#detail')
  p.evaluate("$('reader').scrollTop=9999")
  p.wait_for_timeout(150)
  p.tap('#close')
  p.wait_for_selector('#ball #fx',state='attached')
  for link in ['statsLink','showGlobe','compare']:
   p.tap('#'+link)
   p.wait_for_timeout(350)
   assert abs(check('#survey')-y)<1
   assert p.locator('#breakdown details:visible').count()==8
   p.locator('#breakdown summary').last.tap()
   assert p.evaluate("$('sBody').scrollTop>0 && $('breakdown').lastElementChild.lastElementChild.open")
   assert abs(check('#survey')-y)<1
  p.tap('#leave')
  p.wait_for_function('!survey.open && !pageTurning')
  print(w,h,'OK')
 p.tap('#statsLink')
 p.tap('#galleryHome')
 p.wait_for_function('!final&&!survey.open&&hero&&scrollY===0')
 print('home OK')
 b.close()
