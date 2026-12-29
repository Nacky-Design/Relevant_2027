"""Desktop home link stays visible on every gallery page and returns to the intro."""
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as w:
 b=w.chromium.launch()
 p=b.new_page(reduced_motion='reduce',viewport=dict(width=1440,height=900))
 p.goto(sys.argv[1])
 p.wait_for_function('ready')
 p.click('#beginYear')
 p.wait_for_timeout(320)
 assert p.evaluate('hero && scrollY===0 && sound.paused')
 p.click('#enter')
 p.wait_for_function("!$('controls').inert")
 for link in ['statsLink','direct13',None]:
  p.click('#make')
  p.wait_for_function('!!pngURL')
  if link:p.click('#'+link)
  else:p.click('#paper')
  for width,height in [(1440,900),(1280,686),(1920,1080),(1152,550),(1024,768)]:
   p.set_viewport_size(dict(width=width,height=height))
   p.wait_for_timeout(350)
   assert p.evaluate("""()=>{
    const logo=$('galleryHome'),r=logo.getBoundingClientRect()
    const body=$(survey.open?'sBody':'paper').getBoundingClientRect()
    return r.width>100 && r.top>=0 && r.bottom<=body.top && Math.abs(r.x+r.width/2-body.x-body.width/2)<1 &&
      logo.contains(document.elementFromPoint(innerWidth/2,r.y+r.height/2))
   }"""),(link,width,height)
  p.click('#galleryHome')
  p.wait_for_function('!survey.open&&!final&&hero&&scrollY===0')
  print(link,'OK')
  p.click('#enter')
  p.wait_for_function("!$('controls').inert")
 b.close()
