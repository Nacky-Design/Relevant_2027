from playwright.sync_api import sync_playwright
import sys
url=sys.argv[1]
with sync_playwright() as w:
 mobile='--mobile' in sys.argv
 browser=w.webkit if mobile else w.chromium
 b=browser.launch()
 p=b.new_page(**(w.devices['iPhone 11'] if mobile else dict(viewport=dict(width=1440,height=900))),reduced_motion='reduce')
 p.set_default_timeout(90000)
 p.on('pageerror',lambda e:print('ERROR',str(e)[:150]))
 p.on('console',lambda m:print(m.text[:130]) if m.type=='error' else None)
 p.goto(url)
 p.wait_for_function('ready')
 order=p.evaluate("tracks.map(t=>t.src)")
 assert len(set(order))==len(order)==6
 p.reload()
 p.wait_for_function('ready')
 shuffled=p.evaluate("tracks.map(t=>t.src)")
 assert sorted(order)==sorted(shuffled) and order[0]!=shuffled[0]
 assert p.evaluate("tracks.every((t,i)=>$('playlist14').children[i].textContent.includes(t.title))")
 def go(id):
  (p.tap if mobile else p.click)('#'+id)
 def status():
  print(p.evaluate("[$('song').textContent,sound.paused,sound.currentTime,sound.duration,sound.error?.message,$('notice14').innerText]"),flush=True)
 def playing():
  p.wait_for_timeout(500)
  p.wait_for_function('!sound.paused && sound.currentTime>0.14');status()
 assert p.evaluate("track===0 && sound.paused && !sound.hasAttribute('src')")
 assert p.locator('#listen17').count()==0
 print('Before any gesture',p.evaluate('[sound.paused,sound.currentTime]'))
 go("enter");playing();go("radioToggle")
 playing()
 name='mob' if mobile else 'desk'
 p.screenshot(path=name+'14.jpg',scale='css')
 for i in range(1,6):
  go('next');playing()
  assert p.evaluate("track") == i and p.evaluate("Math.abs(sound.duration-tracks[track].seconds)<1.5")
 p.evaluate("sound.currentTime=sound.duration-.4")
 p.wait_for_function("track===0")
 playing()
 go('prev');playing()
 go('play');assert p.evaluate('sound.paused')
 go('prev');assert p.evaluate("track===4")
 go('play');playing()
 p.evaluate("sound.currentTime=sound.duration-.4")
 p.wait_for_function("track===5")
 playing()
 go("hideDeck");go("logo");p.wait_for_function("hero");go("total13");go('showGlobe')
 assert p.evaluate("winners.join('')==='22213122' && rows13.length===1247")
 original=p.evaluate("track")
 go("next23");playing();assert p.evaluate("track")==(original+1)%6
 go("prev23");playing();assert p.evaluate("track")==original
 assert p.inner_text("#title23")==p.inner_text("#song")
 go('compact14');assert p.evaluate('sound.paused')
 go('compact14');playing()
 go('leave');go('enter');p.wait_for_function("!$('controls').inert")
 go('all');go('make');p.wait_for_function('!!pngURL')
 status()
 assert p.evaluate("rows13.length===1248 && !sound.paused")
 with p.expect_download() as dl:go('save')
 print(dl.value.suggested_filename)
 go('radioToggle');go('play')
 assert p.evaluate("sound.paused")
 print('OK')
 b.close()
