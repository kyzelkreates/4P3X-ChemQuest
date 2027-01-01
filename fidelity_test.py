# 4P3X AI™ · Kyzel Kreates™ · SPDX-License-Identifier: MIT
"""Exercise the offline viewer with Chromium. Requires Python Playwright.
Run python fidelity_test.py after installing Chromium, or set CHROMIUM.
Touch and viewport tests are browser emulation. Human review is still needed.
"""

import os
from pathlib import Path

from playwright.sync_api import sync_playwright

PAGE = Path(__file__).with_name("index.html").resolve().as_uri()
# Compare a downsampled image in memory. Avoid encoding full-size PNGs on each frame.
SAMPLE = """() => {
  const source = document.querySelector('canvas');
  const sample = document.createElement('canvas');
  sample.width=96; sample.height=64;
  const c = sample.getContext('2d');
  c.drawImage(source,0,0,96,64);
  const bytes=c.getImageData(0,0,96,64).data;
  let signature=0, changes=0;
  for(let i=0;i<bytes.length;i+=4){
    const rgba=(bytes[i]<<24)|(bytes[i+1]<<16)|(bytes[i+2]<<8)|bytes[i+3];
    signature = Math.imul(signature ^ rgba, 16777619);
    if(bytes[i+3] && (bytes[i]!==bytes[0] || bytes[i+1]!==bytes[1] ||
       bytes[i+2]!==bytes[2] || bytes[i+3]!==bytes[3]))changes++;
  }
  if(changes<12)throw Error("Blank or nearly blank viewer");
  return signature;
}"""
# Measure layout boxes, horizontal clipping and the centre hit target after scrolling.
LAYOUT = """() => {
  const failures=[];
  if(document.documentElement.scrollWidth>innerWidth+1) failures.push("page overflow");
  for(const node of document.querySelectorAll(
    'canvas, #turn, #tilt, #reset, #switch button, #menu, #answers button, #prev, #next')){
    const rect=node.getBoundingClientRect();
    if(!rect.width || !rect.height) continue;
    const id=node.id||node.textContent||node.tagName;
    if(rect.left < -1 || rect.right>innerWidth+1) failures.push([id,"off screen"]);
    if(node.matches("button")){
      if(!node.textContent.trim() && !node.getAttribute("aria-label") &&
         !node.getAttribute("aria-labelledby")) failures.push([id,"missing label"]);
      if(rect.width<24 || rect.height<24) failures.push([id,"small target"]);
      if(node.scrollWidth>node.clientWidth+2 || node.scrollHeight>node.clientHeight+2)
        failures.push([id,"overflow"]);
    }
    for(let box=node.parentElement;box && box!==document.body;box=box.parentElement){
      const style=getComputedStyle(box), outer=box.getBoundingClientRect();
      if(['hidden','clip'].includes(style.overflowX) &&
         (rect.left<outer.left-1 || rect.right>outer.right+1)) failures.push([id,"clipped X"]);
      if(['hidden','clip'].includes(style.overflowY) &&
         (rect.top<outer.top-1 || rect.bottom>outer.bottom+1)) failures.push([id,"clipped Y"]);
    }
  }
  return failures;
}"""


def settle(page):
    page.evaluate(
        "() => new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok(true))))"
    )


def coords(page):
    canvas = page.locator("canvas").first
    canvas.evaluate("c=>c.scrollIntoView({block:'center',behavior:'instant'})")
    settle(page)
    box = canvas.bounding_box()
    assert box and min(box["width"], box["height"]) >= 100, box
    x = box["x"] + box["width"] * 0.5
    y = box["y"] + box["height"] * 0.50
    assert page.evaluate(
        "([x,y])=>document.elementFromPoint(x,y)===document.querySelector('canvas')",
        [x, y],
    ), (x, y)
    return x, y, min(box["width"], box["height"]) * 0.19


def desktop(page):
    js = page.evaluate
    names = js("Object.keys(models)")
    assert len(names) == 17
    for name in names:
        js("id=>showModel(id)", name)
        x, y, d = coords(page)
        assert js(
            """id=>{
          const c=document.querySelector("canvas");
          return c.tabIndex>=0 && c.getAttribute("aria-label")?.includes(models[id].name)
            && c.width>=c.clientWidth*.7 && c.height>=c.clientHeight*.7;
        }""",
            name,
        ), name
        layout = js(LAYOUT)
        assert not layout, (name, layout)
        initial = js(SAMPLE)
        for dx, dy in [(d, -0.45 * d), (-0.75 * d, 0.82 * d)]:
            page.mouse.move(x, y)
            page.mouse.down()
            page.mouse.move(x + dx, y + dy, steps=4)
            page.mouse.up()
            settle(page)
            assert js(SAMPLE) != initial, ("drag", name)
            js("document.getElementById('reset').click()")
            settle(page)
            assert js(SAMPLE) == initial, ("drag reset", name)
        for _ in range(2):
            js(
                "document.getElementById('turn').click();document.getElementById('tilt').click()"
            )
            settle(page)
            assert js(SAMPLE) != initial, ("turn and tilt", name)
            js("document.getElementById('reset').click()")
            settle(page)
            assert js(SAMPLE) == initial, ("button reset", name)
    print(
        "PASS 17 viewer labels and initial layouts, 34 mouse drags, 34 turn/tilt cycles and 68 resets"
    )
    js("go(0)")
    coords(page)
    c = page.locator("canvas").first
    for arrow in ("ArrowRight", "ArrowLeft", "ArrowUp", "ArrowDown"):
        c.focus()
        initial = js(SAMPLE)
        c.press(arrow)
        settle(page)
        assert js(SAMPLE) != initial, arrow
        page.locator("#reset").click()
        settle(page)
        assert js(SAMPLE) == initial, ("key reset", arrow)
    print("PASS four keyboard rotations and resets")


def mobile(page):
    js = page.evaluate
    session = page.context.new_cdp_session(page)
    x, y, d = coords(page)
    initial = js(SAMPLE)
    for event, t in [
        ("touchStart", 0),
        ("touchMove", 0.5),
        ("touchMove", 1),
        ("touchEnd", None),
    ]:
        points = [] if t is None else [{"x": x + t * d, "y": y + t * d * 0.55, "id": 1}]
        session.send("Input.dispatchTouchEvent", {"type": event, "touchPoints": points})
    settle(page)
    assert js(SAMPLE) != initial, "touch drag"
    page.locator("#reset").tap()
    settle(page)
    assert js(SAMPLE) == initial, "touch reset"
    page.locator("#menu").tap()
    page.locator("#list button").nth(4).tap()
    page.locator("#switch button").nth(1).tap()
    assert js("index===4 && model===models[course[4].compare[1]]")
    assert js(
        "document.querySelectorAll('#switch button')[1].getAttribute('aria-pressed')==='true'"
    )
    page.locator("#next").tap()
    assert js("index===5")
    page.locator("#prev").tap()
    assert js("index===4")
    page.locator("#switch button").nth(1).tap()
    current = js("course[index].checks[step].answer")
    page.get_by_text(current, exact=True).and_(page.locator("#answers button")).tap()
    page.locator("#advance").tap()
    state = "() => [index,model.name,step,document.querySelector('#question').textContent,[...done]]"
    saved = js(state)
    assert saved[0] == 4 and saved[2] == 1, saved
    for w, h in ((844, 390), (320, 568), (768, 1024), (390, 844)):
        page.set_viewport_size({"width": w, "height": h})
        settle(page)
        assert saved == js(state), (w, h, "state lost")
        failures = js(LAYOUT)
        assert not failures, (w, h, failures)
        coords(page)
        js(SAMPLE)
    for w, h in ((320, 568), (844, 390)):
        page.set_viewport_size({"width": w, "height": h})
        settle(page)
        for i in range(30):
            js("i=>go(i)", i)
            failures = js(LAYOUT)
            assert not failures, (w, h, i, failures)
    print(
        "PASS touch drag/reset, menu, comparison, next/previous, in-progress check across four resizes and 60 phone layouts"
    )


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        for run, w, h, touch in [(desktop, 1366, 900, False), (mobile, 390, 844, True)]:
            issues = []
            context = browser.new_context(
                offline=True,
                has_touch=touch,
                is_mobile=touch,
                device_scale_factor=2 if touch else 1,
                viewport={"width": w, "height": h},
                reduced_motion="reduce",
            )
            page = context.new_page()
            page.set_default_timeout(6000)
            page.on("pageerror", lambda err: issues.append(str(err)))
            page.on(
                "request",
                lambda req: issues.append(req.url)
                if not req.url.startswith("file:")
                else None,
            )
            page.goto(PAGE)
            run(page)
            assert not issues, issues
            context.close()
        browser.close()
        print("PASS no remote requests or uncaught script errors")
