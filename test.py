# 4P3X AI™ · Kyzel Kreates™ · SPDX-License-Identifier: MIT
"""Offline regression checks. Run with Python 3 and Playwright Chromium."""

import os
from pathlib import Path

from playwright.sync_api import sync_playwright

url = Path(__file__).with_name("index.html").resolve().as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    context = browser.new_context(
        offline=True, has_touch=True, viewport={"width": 360, "height": 760}
    )
    p = context.new_page()
    issues = []
    p.on("pageerror", lambda e: issues.append(str(e)))
    p.on(
        "request",
        lambda r: issues.append(r.url) if not r.url.startswith("file:") else None,
    )
    p.goto(url)
    js = p.evaluate
    rows = js("course")
    assert len(rows) == len(set(r["title"] for r in rows)) == 30
    assert len(set(check["question"] for r in rows for check in r["checks"])) == 60
    models = js("models")
    assert len(models) == 17
    for name, m in models.items():
        counts = {}
        valence = [0] * len(m["atoms"])
        for i, j, n in m["edges"]:
            valence[i] += n
            valence[j] += n
        for i, (a, *xyz) in enumerate(m["atoms"]):
            counts[a] = counts.get(a, 0) + 1
            if name != "ozone":
                assert valence[i] == dict(C=4, N=3, O=2, H=1, Cl=1)[a], name
        formula = m["formula"]
        for a in sorted(counts, key=len, reverse=True):
            fragment = a + ("" if counts[a] == 1 else "₀₁₂₃₄₅₆"[counts[a]])
            assert fragment in formula, name
            formula = formula.replace(fragment, "", 1)
        assert formula == "", name
    print("PASS 17 atom inventories, conventional valences except delocalised ozone")
    for i, r in enumerate(rows):
        assert all(r.values()) and len(set(r["compare"])) == 2 and len(r["checks"]) == 2
        assert js("index") == i
        for j, model_id in enumerate(r["compare"]):
            assert (
                js(
                    'j=>{document.querySelectorAll("#switch button")[j].click();return model.name}',
                    j,
                )
                == models[model_id]["name"]
            )
            assert js(
                '()=>{let a=canvas.toDataURL();$("turn").click();$("tilt").click();let b=canvas.toDataURL();$("reset").click();return a!==b&&a===canvas.toDataURL()}'
            )
        for number, check in enumerate(r["checks"]):
            assert js('$("question").textContent') == check["question"]
            choices = [check["answer"], *check["distractors"]]
            assert len(set(choices)) == 3
            for choice in choices[1:] + choices[:1]:
                js(
                    'v=>Array.from($("answers").children).find(b=>b.textContent===v).click()',
                    choice,
                )
                assert js("locked") == (choice == choices[0])
                assert js("done.size") == i + int(number == 1 and choice == choices[0])
            js('$("advance").click()')
    print(
        "PASS 30 lessons, 60 model comparisons/views, 120 wrong choices and 60 correct choices"
    )
    assert js('$("catalog").open')
    p.reload()
    assert js("index===29 && done.size===30")
    for w, h in [(320, 568), (390, 844), (844, 390), (768, 1024), (1280, 800)]:
        p.set_viewport_size(dict(width=w, height=h))
        assert js(
            "()=>course.every((r,i)=>{go(i);return document.documentElement.scrollWidth<=innerWidth})"
        ), w
    print("PASS reload and 150 layout width checks")
    p.on("dialog", lambda d: d.accept())
    js('localStorage.setItem("other","keep");$("clear").click()')
    assert js('!done.size && !index && localStorage.other==="keep"')
    for bad in [
        "{",
        "null",
        '{"index":-1,"done":[999]}',
        '{"index":3,"done":["<img>"]}',
    ]:
        js("v=>localStorage.setItem(key,v)", bad)
        p.reload()
        assert js('!index && !done.size && !!$("notice").textContent')
    js("Storage.prototype.setItem=()=>{throw Error()};go(1)")
    assert js('index===1 && $("notice").textContent.includes("blocked")')
    p.reload()
    js(
        'Object.defineProperty(window,"speechSynthesis",{value:{getVoices:()=>[{localService:false,lang:"en-GB"}]}});$("listen").click()'
    )
    assert js('!!$("speechStatus").textContent && !speaking')
    p.reload()
    js(
        'window.LocalReader={read:(s,t)=>window.spoken=s,stop:()=>window.stopped=true};$("listen").click();$("listen").click()'
    )
    assert js("spoken.includes(course[0].title) && stopped && !speaking")
    assert not issues, issues
    print(
        "PASS isolated reset, corrupt and blocked storage, remote voice rejection, simulated speech start/stop, zero remote requests or JS exceptions"
    )
    browser.close()
