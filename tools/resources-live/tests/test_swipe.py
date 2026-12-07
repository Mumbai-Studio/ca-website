"""Swipe on the four-principles carousel. Usage: test_swipe.py  (test site on :8771)"""
import asyncio, sys
from playwright.async_api import async_playwright
B = 'http://localhost:8771/resources/collaborative-methods/'; res = []
def ok(n, c, x=''): res.append(bool(c)); print(('PASS ' if c else 'FAIL ') + n + ((' :: ' + str(x)) if x and not c else ''))
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
        for name, vp, mob in [('phone', {'width': 390, 'height': 844}, True), ('desktop', {'width': 1440, 'height': 900}, False)]:
            cx = await b.new_context(viewport=vp, is_mobile=mob, has_touch=mob); p = await cx.new_page(); errs = []
            p.on('pageerror', lambda e: errs.append(str(e))); p.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
            await p.goto(B); await p.wait_for_selector('.cm-car'); await p.locator('.cm-car').scroll_into_view_if_needed(); await p.wait_for_timeout(400)
            i = lambda: p.eval_on_selector('.cm-car', 'c => c.getAttribute("data-i")')
            bx = await p.locator('.cm-sls').bounding_box(); cy = bx['y'] + min(bx['height'] / 2, 200); x0, x1 = bx['x'] + bx['width'] * .8, bx['x'] + bx['width'] * .2
            sl = await p.eval_on_selector('.cm-sls', 'e => getComputedStyle(e).touchAction')
            ok(name + ': slides allow vertical scroll, take sideways moves', sl == 'pan-y pinch-zoom', sl)
            async def drag(a, z, dy=0, kind='touch'):
                await p.evaluate('''([a, z, y, dy, kind]) => { const e = document.querySelector('.cm-sls'), o = {pointerId: 7, pointerType: kind, isPrimary: true, bubbles: true, clientY: y};
                  e.dispatchEvent(new PointerEvent('pointerdown', {...o, clientX: a})); e.dispatchEvent(new PointerEvent('pointermove', {...o, clientX: (a+z)/2, clientY: y+dy/2})); e.dispatchEvent(new PointerEvent('pointerup', {...o, clientX: z, clientY: y+dy})); }''', [a, z, cy, dy, kind])
                await p.wait_for_timeout(120)
            await drag(x0, x1); ok(name + ': finger swipe left shows the next principle', await i() == '1', await i())
            await drag(x1, x0); ok(name + ': finger swipe right goes back', await i() == '0', await i())
            await drag(x1, x0); ok(name + ': swipe right from the first loops to the fourth', await i() == '3', await i())
            await drag(x0, x1, kind='pen'); ok(name + ': pen swipe works', await i() == '0', await i())
            await drag(x0, x0 - 20); ok(name + ': short move is not a swipe', await i() == '0', await i())
            await drag(x0, x0 - 60, dy=200); ok(name + ': mostly vertical move is not a swipe', await i() == '0', await i())
            await drag(x0, x1, kind='mouse'); ok(name + ': mouse drag does not swipe (arrows stay for the mouse)', await i() == '0', await i())
            on = await p.eval_on_selector_all('.cm-sls > article', 'a => a.map(x => x.classList.contains("on"))'); ok(name + ': one slide shown', on.count(True) == 1 and on[0], on)
            if not mob:
                await p.mouse.move(bx['x'] + bx['width'] / 2, cy); await p.wait_for_timeout(500)
                for _ in range(4): await p.mouse.wheel(30, 0); await p.wait_for_timeout(30)
                await p.wait_for_timeout(200); ok(name + ': two-finger touchpad swipe moves one slide', await i() == '1', await i())
                for _ in range(6): await p.mouse.wheel(30, 0); await p.wait_for_timeout(30)
                ok(name + ': one gesture does not skip slides', await i() == '1', await i())
                y0 = await p.evaluate('scrollY'); await p.mouse.wheel(0, 300); await p.wait_for_timeout(400)
                ok(name + ': vertical wheel still scrolls the page', await p.evaluate('scrollY') > y0 and await i() == '1')
                await p.click('[data-car="1"]'); ok(name + ': arrow still works', await i() == '2', await i())
            ok(name + ': no script errors', not errs, errs)
            await cx.close()
        await b.close()
    print(f'{sum(res)} of {len(res)} passed'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
