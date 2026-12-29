import sys
from playwright.sync_api import sync_playwright
pw=sync_playwright().start()
b=pw.webkit.launch()
p=b.new_page(**pw.devices['iPhone 11'],reduced_motion='reduce')
p.goto(sys.argv[1],timeout=80000)
p.wait_for_function('ready');p.click("#skipGuide")
p.evaluate("window.manual=true; enter();document.querySelector('#all').textContent='Вернуть выбор';document.querySelector('#all').classList.add('undo32')")
for w,h in [(320,568),(360,640),(375,620),(390,648),(430,932),(375,667),(414,715),(390,844),(414,896),(896,414),(812,340),(768,1024),(1280,686),(1440,900)]:
 p.set_viewport_size(dict(width=w,height=h));p.wait_for_timeout(520)
 p.evaluate("enter();layout()")
 for k in [0,1]:
  p.evaluate(f"tabs[{k}].click()")
  issues=p.evaluate("""()=>[...document.querySelectorAll('label, output, .actions button, #shake, nav button')].filter(e=>{let r=e.getBoundingClientRect();return r.width&&(r.left<-.1||r.right>innerWidth+.1||r.bottom>innerHeight+.1||r.top<0||e.scrollWidth>e.clientWidth+1)}).map(e=>[e.textContent,e.scrollWidth,e.clientWidth])""")
  assert not issues,(w,h,k,issues)
  if h>w:
   metrics=p.evaluate("""()=>{
    const rect=s=>document.querySelector(s).getBoundingClientRect()
    const values=[...document.querySelectorAll('#rows output')].map(e=>e.getBoundingClientRect().bottom)
    return [rect('#brand').left-rect('#how').right,rect('#radioToggle').left-rect('#brand').right,
            rect('#make').top-Math.max(...values),innerHeight-rect('#make').bottom]
   }""")
   assert min(metrics[:2])>=8 and metrics[2]>=12 and metrics[3]>=26,(w,h,k,metrics)
  print(w,h,k,"OK")
 if w in (320,812,1280,414):p.screenshot(path=f'qa{w}-{h}.jpg',scale="css",quality=90)
b.close()
