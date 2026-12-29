"""Measure the visible desktop globe on a large wheel step and arrow navigation."""
import sys
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1440,'height':900})
    page.goto(sys.argv[1])
    page.wait_for_function("ready")
    page.click('#skipGuide')
    for action in ['enter','logo','wheel','logo']:
        page.evaluate("""()=>{
          window.positions=[]
          window.watch=true
          requestAnimationFrame(function measure(){
            positions.push($('stage').getBoundingClientRect().top)
            if(watch)requestAnimationFrame(measure)
          })
        }""")
        if action=='wheel':
            page.mouse.wheel(0,700)
        else:
            page.click('#'+action)
        page.wait_for_function("!frame && progress==="+('0' if action=='logo' else '1'))
        page.wait_for_timeout(100)
        points=page.evaluate('watch=false;positions')
        distance=points[-1]-points[0]
        assert abs(distance)>200
        steps=[(b-a)/distance for a,b in zip(points,points[1:])]
        print(action, 'largest frame', round(max(steps)*abs(distance)), 'px')
        assert min(steps)>-.002 and max(steps)<.16
    page.emulate_media(reduced_motion="reduce")
    page.click('#enter')
    page.wait_for_function("progress===1 && !frame")
    page.set_viewport_size(dict(width=414,height=896))
    page.wait_for_timeout(500)
    assert page.evaluate('!desktopScene.matches && !frame')
    browser.close()
