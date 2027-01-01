# 4P3X AI™ · Kyzel Kreates™ · SPDX-License-Identifier: MIT
"""Check viewer modes, element selection, angle readouts and storage compatibility."""

import os
from pathlib import Path

from playwright.sync_api import sync_playwright

with sync_playwright() as driver:
    b = driver.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    p = b.new_page(
        offline=True,
        is_mobile=True,
        has_touch=True,
        viewport=dict(width=360, height=720),
    )
    url = Path(__file__).with_name("index.html").resolve().as_uri()
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on(
        "request",
        lambda r: errors.append(r.url) if not r.url.startswith("file:") else None,
    )
    p.goto(url)
    js = p.evaluate
    js(
        'localStorage.setItem("uk.4p3x.chemquest.community.v1",JSON.stringify({index:17,done:[0,1,15,29]}))'
    )
    p.reload()
    assert js("index===17 && done.size===4 && done.has(29)")
    print("PASS existing v1 progress fixture")
    expected = {
        "water": "104.5°",
        "ozone": "116.8°",
        "ammonia": "106.7°",
        "methane": "109.5°",
        "dioxide": "180°",
        "ethane": "109.5°",
        "ethene": "120°",
        "ethyne": "180°",
        "ether": "111.2°",
    }
    for name in js("Object.keys(models)"):
        js("id=>showModel(id)", name)
        angle = js('$("angleCard").hidden?null:$("degrees").textContent')
        assert angle == expected.get(name), (name, angle)
        assert js(
            "points.every((q,i)=>owners[Math.floor(q.y)*surface.width+Math.floor(q.x)]===i)"
        ), name
        assert js("""()=>{
          const snapshot=canvas.toDataURL();
          $('labels').click();if(snapshot===canvas.toDataURL())return false;
          $('labels').click();$('viewStyle').click();
          if(!packed||canvas.toDataURL()===snapshot)return false;
          $('viewStyle').click();return snapshot===canvas.toDataURL()
        }"""), name
        assert js("""()=>{
          for(let v=0;v<6;v++){
            yaw+=.57;pitch+=.28;draw();
            if(!points.every(({x,y,r})=>[x-r,y-r,surface.width-x-r,surface.height-y-r].every(n=>n>0)))return false;
          }
          resetView();return true
        }"""), name
    print(
        "PASS 17 default atom centre visibility checks, both display modes and labels, 102 rotation bounds and 9 angles"
    )
    js("go(0)")
    x, y = js(
        """()=>{let r=canvas.getBoundingClientRect();return [r.left+points[0].x*r.width/surface.width,r.top+points[0].y*r.height/surface.height]}"""
    )
    p.touchscreen.tap(x, y)
    assert js('selection===0 && $("inspect").textContent.includes("Oxygen")')
    p.locator("canvas").press("Enter")
    assert js('selection===1 && $("inspect").textContent.includes("Hydrogen")')
    p.locator("#expand").tap()
    for w, h in [(390, 844), (320, 568), (844, 390), (568, 320), (1280, 800)]:
        p.set_viewport_size(dict(width=w, height=h))
        p.wait_for_timeout(100)
        assert js(
            'document.body.classList.contains("expanded") && $("lab").scrollWidth<=$("lab").clientWidth+1 && $("lab").scrollHeight<=$("lab").clientHeight+1'
        ), (w, h)
    p.keyboard.press("Escape")
    assert js('!document.body.classList.contains("expanded")')
    print(
        "PASS touch atom selection, keyboard atom cycling and expanded viewer at 5 sizes"
    )
    p.add_init_script("HTMLCanvasElement.prototype.getContext=()=>null;")
    p.reload()
    assert js(
        'canvas.hidden && $("description").parentElement.open && $("description").textContent.includes("Water")'
    )
    js('$("next").click()')
    assert js('index===1 && $("description").textContent.includes("Oxygen")')
    assert not errors, errors
    print("PASS text-only viewer fallback with canvas disabled")
    b.close()
