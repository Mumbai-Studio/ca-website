"""Collaborative Methods as a screen PDF: one section per page, 1440 px wide, from the page itself."""
import asyncio, sys, pymupdf
from playwright.async_api import async_playwright
CSS = """
.rv,.scr,.toast,.back,.cm-fv,#menu,#menu-open{display:none!important}
html,body{background:#fff}
.cm section{display:none}.cm section.on{display:block}.cm section.cm-cv.on{display:grid;min-height:900px}.cm section.cm-cov.on{display:flex;min-height:900px}
.cm-cov .pf-f{color:#fff}.cm-cv .pf-h{right:auto}
.cm-s{min-height:810px;padding-top:120px!important;padding-bottom:110px!important;box-sizing:border-box}
.cm-fig svg{min-width:0!important}
.pf-h,.pf-f{position:absolute;left:var(--gut);right:var(--gut);display:flex;justify-content:space-between;align-items:baseline;font:500 11px/1 var(--mono);letter-spacing:.07em;text-transform:uppercase;color:var(--ink)}
.pf-h{top:44px}.pf-h b{font:600 15px/1 var(--body);letter-spacing:0;text-transform:none}.pf-f{bottom:40px}
.cm-l .pf-h,.cm-l .pf-f,.cm-t.cp .pf-h,.cm-t.cp .pf-f{color:#fff}
.cm-cv .pf-f{left:auto;color:#fff;bottom:40px}
.cm section.pA #cm-figure,.cm section.pA .cm-pwb,.cm section.pB .cm-h,.cm section.pB .cm-mp,.cm section.pB .cm-pwb,.cm section.pC .cm-h,.cm section.pC .cm-mp,.cm section.pC #cm-figure{display:none}
.cm section.pB #cm-figure .cm-fig{margin-top:0}.cm section.pC .cm-pl{margin-top:0}
.cm-egp{display:none}.cm section.pT .cm-eth{display:none}.cm section.pT .cm-egp{display:block}
.cm-egp .cm-n{margin-top:26px}
@page{margin:0}
"""
async def main(full, out):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome')
        pg = await b.new_page(viewport={'width': 1440, 'height': 900})
        await pg.goto('http://localhost:8765/index.html#resources')
        if full:
            await pg.evaluate("sessionStorage.setItem('ca-res', JSON.stringify({client:{e:'a@b.co',until:Date.now()+8e7}}))")
        await pg.reload(); await pg.goto('http://localhost:8765/index.html#' + ('resources-client-methods' if full else 'resources-methods')); await pg.wait_for_timeout(1500)
        assert await pg.locator('.cm section').count() > 3
        await pg.emulate_media(media='screen'); await pg.add_style_tag(content=CSS)
        views = await pg.evaluate("""() => { const ss=[...document.querySelectorAll('.cm section')]; const v=[]; ss.forEach((s,i)=>{ if(s.querySelector('#cm-figure')){v.push([i,'pA']);v.push([i,'pB']);v.push([i,'pC']);} else if(s.querySelector('.cm-car')){v.push([i,'pE']);v.push([i,'pT']);} else v.push([i,'']); });
            window.CM.still=true; const car=document.querySelector('.cm-car'); const arts=[...car.querySelectorAll('.cm-sls > article')]; arts.forEach((a,j)=>a.classList.toggle('on',j===0)); car.querySelector('[data-carn]').textContent='01 / 04';
            car.closest('section').insertAdjacentHTML('beforeend','<div class="cm-egp"><span class="mono cm-n">4 Principles · the four slides of the carousel</span><div class="cm-eg" style="margin-top:0">'+arts.map(a=>a.outerHTML.replace(' aria-hidden="true"','')).join('')+'</div></div>');
            const hd=document.getElementById('hdr'); hd.style.setProperty('--hl','#fff'); hd.style.setProperty('--hr','#fff'); const first={pv:['pv-cantilevers','House of Cantilevers'],cp:['cp-bgrt','Reflected Topography, BGRT Bengaluru']}; document.querySelectorAll('.cm-pw article').forEach((a,j)=>{const f=first[j?'cp':'pv']; a.querySelector('img').src='img/cm/'+f[0]+'.webp'; a.querySelector('figcaption').textContent=f[1];});
            ss.forEach((s,i)=>{ if(s.classList.contains('cm-cov')) s.insertAdjacentHTML('beforeend','<div class="pf-f"><span>collaborativearchitecture.com</span><span class="pn"></span></div>');
            else if(s.classList.contains('cm-cv')) { s.insertAdjacentHTML('beforeend','<header class="pf-h"><b>Collaborative Architecture</b></header>'); s.querySelector('.cb').insertAdjacentHTML('beforeend','<div class="pf-f"><span class="pn"></span></div>'); }
            else s.insertAdjacentHTML('beforeend','<div class="pf-h"><b>Collaborative Architecture</b><span>Collaborative Methods</span></div><div class="pf-f"><span>collaborativearchitecture.com</span><span class="pn"></span></div>'); });
            document.querySelectorAll('.cm a.sbtn').forEach(a=>{a.href='https://www.collaborativearchitecture.com/contact/';a.removeAttribute('data-off');});
            return v; }""")
        doc = pymupdf.open(); n = len(views)
        for k, (i, mode) in enumerate(views):
            await pg.evaluate("([i,mode,lab])=>{document.querySelectorAll('.cm section').forEach((s,j)=>{s.classList.toggle('on',i===j);s.classList.remove('pA','pB','pC','pE','pT');if(i===j&&mode)s.classList.add(mode);if(i===j)s.querySelector('.pn').textContent=lab;}); document.getElementById('hdr').style.display=i?'none':''; window.scrollTo(0,0);}", [i, mode, f'{k+1:02d} / {n:02d}'])
            h = 900
            for _ in range(4):
                await pg.set_viewport_size({'width': 1440, 'height': h}); await pg.wait_for_timeout(150)
                h2 = await pg.evaluate("Math.ceil(document.querySelector('.cm section.on').getBoundingClientRect().height)")
                if h2 == h: break
                h = h2
            await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(300)
            pdf = await pg.pdf(width='1440px', height=f'{h}px', print_background=True, page_ranges='1')
            d = pymupdf.open(stream=pdf, filetype='pdf'); print(k + 1, h, len(d)); doc.insert_pdf(d, from_page=0, to_page=0)
        doc.set_metadata({'title': 'Collaborative Methods', 'author': 'Collaborative Architecture'})
        doc.save(out, garbage=4, deflate=True); await b.close()
asyncio.run(main(sys.argv[1] == 'full', sys.argv[2]))
