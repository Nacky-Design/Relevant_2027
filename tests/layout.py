"""Check card bounds with Web Share visible, including the enlarged desktop card."""
import sys
from playwright.sync_api import sync_playwright

desktop = [(1331,956), (1280,686), (1366,768), (1440,900), (1024,768),
           (1920,1080), (1152,550)]
mobile = [(390,648), (375,620), (414,715), (414,896), (320,568), (375,667), (390,844), (430,932),
          (896,414), (812,340), (667,375), (768,1024)]
check = """() => {
 const radio = document.querySelector('#radioToggle').getBoundingClientRect()
 const bad = []
 for (const node of document.querySelectorAll('#paper,#verse,footer button,#personal13,#direct13,#statsLink')) {
  const r = node.getBoundingClientRect()
  if (!r.width && node.id === 'verse') continue
  if (!r.width || r.left < -.5 || r.right > innerWidth+.5 || r.top < -.5 || r.bottom > innerHeight+.5)
   bad.push(node.id+' clipped')
  if (r.left < radio.right && r.right > radio.left && r.top < radio.bottom && r.bottom > radio.top)
   bad.push(node.id+' overlaps radio')
 }
 return bad
}"""

with sync_playwright() as w:
 for engine, sizes in [(w.chromium, desktop), (w.webkit, mobile)]:
  browser = engine.launch()
  page = browser.new_page(reduced_motion='reduce', **(w.devices['iPhone 11'] if engine == w.webkit else {}))
  page.set_default_timeout(90000)
  page.add_init_script("Object.defineProperties(navigator,{canShare:{value:()=>true},share:{value:async()=>{}}})")
  page.goto(sys.argv[1])
  page.wait_for_function('ready');page.click("#skipGuide")
  page.click('#enter')
  page.click('#all')
  page.click('#make')
  page.wait_for_function('!!pngURL')
  page.wait_for_timeout(900)
  for wide in ([False,True] if engine == w.chromium else [False]):
   if wide:
    page.click('#paper')
    page.wait_for_selector('#paper.big')
   for width, height in sizes:
    page.set_viewport_size(dict(width=width,height=height))
    page.wait_for_timeout(400)
    errors = page.evaluate(check)
    assert not errors, (engine.name, width, height, wide, errors)
    print(engine.name, width, height, wide, 'OK')
  browser.close()
