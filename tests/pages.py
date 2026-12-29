"""Check arrow buttons, keys, swipes and persistence of the generated card."""
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 mobile='--mobile' in sys.argv
 browser=(pw.webkit if mobile else pw.chromium).launch()
 p=browser.new_page(**(pw.devices['iPhone 11'] if mobile else dict(viewport=dict(width=1440,height=900),has_touch=True)))
 p.set_default_timeout(70000)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(sys.argv[1])
 p.wait_for_function('ready')
 go=p.tap if mobile else p.click
 go('#beginYear')
 p.wait_for_timeout(320)
 assert p.evaluate('hero && scrollY===0 && sound.paused')
 go('#enter')
 p.wait_for_function("!$('controls').inert && scrollY>=innerHeight-1")
 go('#all');go('#make')
 p.wait_for_function('!!pngURL')
 url=p.evaluate('pngURL')
 def at(page):
  p.wait_for_function("!pageTurning && (survey.open ? mode13 : 'card') === '"+page+"'")
  assert p.evaluate("pngURL") == url
  controls=p.locator(('#finish' if page=='card' else '#survey')+' .pageTurns button:visible')
  expected={'card':['Народный шар','Статистика шаров'],'stats':['Моя открытка','Народный шар'],'popular':['Статистика шаров','Моя открытка']}
  assert controls.all_inner_texts()==expected.get(page,expected['popular'])
  assert controls.evaluate_all("""buttons=>buttons.every(b=>{
   const r=b.getBoundingClientRect()
   return r.left>=0 && r.top>=0 && r.right<=innerWidth+1 && r.bottom<=innerHeight+1 && b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))
  })""")
  print(page,flush=True)
 go('#statsLink');at('stats')
 go('#showGlobe');at('popular')
 go('#leave');at('card')
 go('#direct13');at('popular')
 go('#goStats');at('stats')
 go('#leave');at('card')
 go('#direct13');at('popular')
 go('#compare');at('mine')
 go('#leave');at('card')
 go('#statsLink');at('stats')
 go('#showGlobe');at('popular')
 go('#goStats');at('stats')
 go('#leave');at('card')
 p.keyboard.press('ArrowRight');at('stats')
 p.keyboard.press('ArrowLeft');at('card')
 if not mobile:
  p.set_viewport_size(dict(width=390,height=844))
  p.wait_for_timeout(500)
  client=p.context.new_cdp_session(p)
  def swipe(start,end):
   for i in range(11):
    client.send('Input.dispatchTouchEvent',dict(type='touchMove' if i else 'touchStart',touchPoints=[dict(x=start+(end-start)*i/10,y=200)]))
   client.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
  swipe(80,310);at('popular')
  swipe(310,80);at('card')
  swipe(310,80);at('stats')
  swipe(80,310);at('card')
 with p.expect_download() as d:go('#save')
 assert d.value.suggested_filename=='Relevant-2027.png'
 assert not errors,errors
 print('OK')
 browser.close()
