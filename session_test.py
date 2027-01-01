# 4P3X AI™ · Kyzel Kreates™ · SPDX-License-Identifier: MIT
"""Additional offline regression tests for ChemQuest.
Run python session_test.py. Set CHROMIUM to override the browser.
The speech bridge is simulated and the local-file origin is shared between tabs.
"""

import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = Path(__file__).with_name("index.html").resolve(strict=True).as_uri()
KEY = "uk.4p3x.chemquest.community.v1"
FAILURES = []


def complete(page):
    for step in (0, 1):
        answer = page.evaluate("i=>course[index].checks[i].answer", step)
        page.locator("#answers button").get_by_text(answer, exact=True).first.click()
        if step == 0:
            page.locator("#advance").click()


def stored(page):
    return page.evaluate(
        "key=>(JSON.parse(localStorage.getItem(key)) || {done:[]}).done", KEY
    )


def cross_tab(context, page):
    other = context.new_page()
    other.goto(URL)
    complete(page)
    assert stored(page) == [0], "First check pair did not persist"
    other.locator("#next").click()
    assert stored(page) == [0], "A stale tab erased another tab's completion"
    complete(other)
    page.locator("#next").click()
    assert sorted(stored(other)) == [0, 1], "The second tab's progress was lost"
    page.once("dialog", lambda d: d.dismiss())
    page.locator("#clear").evaluate("el=>el.click()")
    assert sorted(stored(page)) == [0, 1], "Cancel cleared completion marks"
    page.once("dialog", lambda d: d.accept())
    page.locator("#clear").evaluate("el=>el.click()")
    assert not stored(page), "Explicit reset failed"
    other.locator("#next").click()
    assert not stored(other), "Stale tab restored marks after reset"


def stale_reset(context, page):
    complete(page)
    other = context.new_page()
    other.goto(URL)
    page.once("dialog", lambda d: d.accept())
    page.locator("#clear").evaluate("el=>el.click()")
    assert not stored(page), "Explicit reset failed"
    other.locator("#next").click()
    assert not stored(page), "Reset marks reappeared after navigation from a second tab"


def speech_transition(context, page):
    page.evaluate(
        """window.LocalReader={read(){window.started=true},stop(){window.stopped=true}}"""
    )
    correct = page.evaluate("course[0].checks[0].answer")
    page.locator("#answers button").get_by_text(correct, exact=True).first.click()
    page.locator("#listen").click()
    assert page.evaluate("!!window.started"), "Mock speech never started"
    page.locator("#advance").click()
    assert page.evaluate("step===1 && !!window.stopped"), (
        "Reading continued after moving to check 2"
    )


def failed_cancel(context, page):
    page.evaluate("""window.LocalReader={
        read(){window.started=true},
        stop(){throw Error('Simulated unavailable speech service')}
    }""")
    page.locator("#listen").click()
    assert page.evaluate("!!window.started"), "Mock speech never started"
    page.locator("#next").click()
    assert page.evaluate("index===1 && !speaking"), (
        "Broken speech service prevented navigation"
    )
    page.locator("#prev").click()
    assert page.evaluate("index===0"), "Could not return after a speech error"


def keyboard(context, page):
    page.locator("#menu").press("Enter")
    assert page.locator("#catalog").is_visible()
    page.keyboard.press("Escape")
    assert not page.locator("#catalog").is_visible()
    assert page.evaluate('document.activeElement.id==="menu"'), (
        "Focus lost closing lesson list"
    )
    page.locator("#expand").press("Enter")
    for _ in range(14):
        page.keyboard.press("Tab")
        assert page.evaluate('!!document.activeElement.closest("#lab")'), (
            "Focus left expanded model"
        )
    page.keyboard.press("Escape")
    assert page.evaluate('document.activeElement.id==="expand"'), (
        "Focus lost closing viewer"
    )
    wrong = page.evaluate("course[0].checks[0].distractors[0]")
    page.locator("#answers button").get_by_text(wrong, exact=True).first.press("Enter")
    assert page.evaluate('document.activeElement.matches("#answers button:enabled")')
    for step in (0, 1):
        right = page.evaluate("i=>course[0].checks[i].answer", step)
        page.locator("#answers button").get_by_text(right, exact=True).first.press(
            "Space"
        )
        assert page.evaluate('document.activeElement.id==="advance"')
        assert page.evaluate(
            'document.querySelectorAll("#answers button:enabled").length===0'
        )
        page.keyboard.press("Enter")
    assert stored(page) == [0], "Completion count changed unexpectedly"
    page.reload()
    assert page.evaluate("index===1 && done.has(0)"), (
        "Next lesson or tick missing on reload"
    )


def phone(context, page):
    for width, height in ((280, 568), (320, 568), (568, 320)):
        page.set_viewport_size(dict(width=width, height=height))
        failures = page.evaluate("""()=>{
          const failures=[];
          for(const i of [0,2,10,14,17,19,24,29]){
            go(i);
            if(document.documentElement.scrollWidth>innerWidth+1)failures.push([i,'page']);
            document.getElementById('expand').click();
            const lab=document.getElementById('lab');
            if(lab.scrollHeight>lab.clientHeight+1||lab.scrollWidth>lab.clientWidth+1)
                failures.push([i,'viewer']);
            document.getElementById('expand').click();
          }
          return failures;
        }""")
        assert not failures, (width, height, failures)


if __name__ == "__main__":
    with sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        for test in (
            keyboard,
            cross_tab,
            stale_reset,
            speech_transition,
            failed_cancel,
            phone,
        ):
            context = browser.new_context(
                offline=True, viewport=dict(width=320, height=568)
            )
            context.set_default_timeout(8000)
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            context.on(
                "request",
                lambda r: errors.append(r.url)
                if not r.url.startswith("file:")
                else None,
            )
            try:
                page.goto(URL)
                test(context, page)
                assert not errors, errors
                print("PASS", test.__name__, flush=True)
            except Exception as exc:
                print("FAIL", test.__name__, str(exc)[:400], errors[:2], flush=True)
                FAILURES.append(test.__name__)
            finally:
                context.close()
        browser.close()
    sys.exit(int(bool(FAILURES)))
