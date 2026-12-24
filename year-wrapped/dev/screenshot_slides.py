"""Screenshot every screen of a built story, check that nothing overflows, save the share cards.

  python3 screenshot_slides.py PAGE OUTDIR [WxH ...]

Needs Playwright with Chrome. Reports, per viewport, any screen whose content
had to shrink a lot or fall back to scrolling, and any element that sticks
out of the frame sideways.
"""
import asyncio, base64, os, sys
from playwright.async_api import async_playwright

PAGE, OUT = sys.argv[1], sys.argv[2]
SIZES = sys.argv[3:] or ["390x844"]

CHECK = """() => {
  const fr = document.getElementById('frame').getBoundingClientRect();
  const s = document.querySelectorAll('.slide')[window.__i];
  const b = s.querySelector('.body');
  const k = parseFloat(getComputedStyle(b).getPropertyValue('--k')) || 1;
  const scrolls = getComputedStyle(b).overflowY === 'auto' && b.scrollHeight > b.clientHeight + 1;
  const wide = [...s.querySelectorAll('.body *:not(.shine)')].filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.right > fr.right + 1 || r.left < fr.left - 1); }).map(e => e.tagName + '.' + e.className).slice(0, 3);
  return {id: s.id, k, scrolls, wide};
}"""


async def run(p, size):
    W, H = (int(x) for x in size.split("x"))
    out = os.path.join(OUT, size)
    os.makedirs(out, exist_ok=True)
    b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    pg = await b.new_page(viewport={"width": W, "height": H})
    errs = []
    pg.on("console", lambda m: errs.append(f"{m.type}: {m.text}") if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(f"pageerror: {e}"))
    await pg.goto("file://" + os.path.abspath(PAGE))
    await pg.wait_for_timeout(800)
    n = await pg.evaluate("document.querySelectorAll('.slide').length")
    await pg.click("#pause")
    issues = []
    for i in range(n):
        if i:
            await pg.click("#next")
        await pg.wait_for_timeout(900)
        sid = await pg.evaluate(f"document.querySelectorAll('.slide')[{i}].id")
        if sid in ("s-npc", "s-ach", "s-poem"):
            await pg.wait_for_timeout(6000)
        if sid == "s-save":
            await pg.wait_for_timeout(2500)
        await pg.evaluate(f"window.__i = {i}")
        r = await pg.evaluate(CHECK)
        if r["k"] < 0.8 or r["scrolls"] or r["wide"]:
            issues.append(r)
        await pg.screenshot(path=f"{out}/{i:02d}_{sid}.png")
        if sid == "s-rap":
            await pg.click("#play")
            await pg.wait_for_timeout(7000)
            on = await pg.evaluate("[...document.querySelectorAll('#lyr p')].findIndex(p=>p.classList.contains('on'))")
            hits = await pg.evaluate("document.querySelectorAll('#lyr .w.hit').length")
            toast = await pg.evaluate("document.getElementById('toast').textContent")
            print(f"    rap with voice: line {on} lit, {hits} words hit, toast: {toast!r}")
            await pg.screenshot(path=f"{out}/{i:02d}_{sid}_playing.png")
            await pg.click("#play")
    imgs = await pg.evaluate("[...document.querySelectorAll('#cards img')].map(i=>[i.alt,i.src])")
    for alt, src in imgs:
        with open(f"{out}/card_{alt.split(' share')[0].lower().replace(' ', '_')}.png", "wb") as f:
            f.write(base64.b64decode(src.split(",", 1)[1]))
    print(f"{size}: {n} screens, {len(imgs)} cards, errors: {errs or 'none'}")
    for r in issues:
        print("   ", r)
    await b.close()


async def main():
    async with async_playwright() as p:
        for s in SIZES:
            await run(p, s)

asyncio.run(main())
