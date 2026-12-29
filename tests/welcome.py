"""First visit, reload, nested help and preserved audio on mobile Safari's engine."""
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as w:
 b=w.webkit.launch()
 p=b.new_page(**w.devices['iPhone 11'],reduced_motion='reduce')
 p.set_default_timeout(90000)
 p.on('pageerror',lambda e:print(str(e)[:200]))
 p.goto(sys.argv[1])
 def tap(id):p.tap('#'+id)
 def check():
  assert p.locator('#steps li').count()==4 and 'Статистика шаров' in p.inner_text('#steps li:last-child')
  assert p.locator('#welcome').is_visible()
  assert p.evaluate("welcome.scrollWidth<=welcome.clientWidth+1 && welcome.scrollHeight<=welcome.clientHeight+1")
 p.wait_for_function('ready')
 check()
 tap('skipGuide')
 assert p.evaluate('hero&&sound.paused')
 p.reload()
 p.wait_for_function('ready')
 for width,height in [(320,568),(812,340),(414,715)]:
  p.set_viewport_size(dict(width=width,height=height));p.wait_for_timeout(450)
  check()
  print(width,'ok')
 tap('beginYear')
 p.wait_for_timeout(320)
 assert p.evaluate('hero && scrollY===0 && sound.paused')
 tap('enter')
 p.wait_for_function("!$('controls').inert && sound.currentTime>0")
 tap('all')
 def help_test():
  before=p.evaluate('[levels.join(),track,sound.paused,final,mode13,scrollY]')
  pos=p.locator("#radioToggle").bounding_box()
  tap('how');check()
  assert p.locator("#radioToggle").bounding_box()==pos
  assert p.inner_text('#beginYear')=='Вернуться'
  tap('beginYear')
  assert p.evaluate('[levels.join(),track,sound.paused,final,mode13,scrollY]')==before
 help_test()
 tap('make');p.wait_for_function('!!pngURL')
 help_test()
 tap('paper');help_test();tap('close')
 tap('statsLink');help_test();tap('showGlobe');help_test();tap('leave')
 with p.expect_download() as down:tap('save')
 assert down.value.suggested_filename=='Relevant-2027.png'
 print('OK')
 b.close()
