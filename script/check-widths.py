#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright"]
# ///
"""Find pages that scroll sideways, from phone to laptop widths.

  script/check-widths.py              # serve _site/ and check every page in it
  script/check-widths.py BASE_URL     # same pages, on a server already running
                                      # (https://kvcontino.github.io for the live site)

WHY. On 2026-12-28 check-site.sh was clean while nine pages scrolled sideways at some width.
A width fault exists only once a browser has laid the page out, so nothing that
reads the HTML can see it.

NOTHING IS LISTED BY HAND. Pages come from _site/. Widths are a fixed spread plus
one pixel either side of every min-/max-width breakpoint in the page's own CSS,
because a layout breaks just before the rule that would have rescued it. A page
with [data-metric] tabs (the Medicaid Monitor) is measured on each tab.

Exit 0 = none, 1 = found some, 2 = could not run. Visit counting is blocked.
"""
import asyncio, functools, http.server, pathlib, re, sys, threading, time
from playwright.async_api import async_playwright

SITE = pathlib.Path(__file__).resolve().parent.parent / "_site"
WIDTHS = [360, 390, 480, 600, 768, 900, 1024, 1152, 1280, 1366, 1440, 1536]
AT_ONCE = 6
OVER = "document.documentElement.scrollWidth - innerWidth"
BREAKPOINTS = r"""() => {
  const out = new Set();
  const walk = rules => { for (const r of rules) {
    if (r.media) for (const m of r.media.mediaText.matchAll(/(?:min|max)-width:\s*(\d+)px/g)) out.add(+m[1]);
    if (r.cssRules) walk(r.cssRules);
  }};
  for (const s of document.styleSheets) { try { walk(s.cssRules); } catch (e) { /* another site's sheet */ } }
  return [...out];
}"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


async def check(browser, gate, base, path, found, trouble, offsite):
    async with gate:
        ctx = await browser.new_context(viewport={"width": 1440, "height": 850})
        for g in ("**/gc.zgo.at/**", "**/*goatcounter.com/**"):
            await ctx.route(g, lambda r: r.abort())
        page = await ctx.new_page()
        page.on("requestfailed", lambda r: offsite.add(r.url.split("?")[0])
                if not r.url.startswith(base) and "goatcounter" not in r.url and "gc.zgo.at" not in r.url else None)
        try:
            resp = await page.goto(f"{base}{path}?t={int(time.time())}", wait_until="load", timeout=30000)
            if resp.status >= 400:
                raise RuntimeError(f"HTTP {resp.status}")
            try:
                await page.wait_for_load_state("networkidle", timeout=8000)
            except Exception:
                pass                      # a page that keeps polling is still measurable
            await page.wait_for_timeout(700)
            widths = set(WIDTHS)
            for b in await page.evaluate(BREAKPOINTS):
                widths |= {w for w in (b - 1, b, b + 1) if WIDTHS[0] <= w <= WIDTHS[-1]}
            tabs = await page.eval_on_selector_all("[data-metric]", "els => els.map(e => e.dataset.metric)")
            for tab in tabs or [""]:
                if tab:
                    await page.click(f'[data-metric="{tab}"]')
                    await page.wait_for_timeout(300)
                bad = {}
                for w in sorted(widths):
                    await page.set_viewport_size({"width": w, "height": 850})
                    await page.wait_for_timeout(100)
                    if await page.evaluate(OVER) > 0:
                        await page.wait_for_timeout(400)      # let a redraw finish, then believe it
                        if (px := await page.evaluate(OVER)) > 0:
                            bad[w] = px
                if bad:
                    found.append((path + (f" [{tab}]" if tab else ""), bad))
        except Exception as e:
            trouble.append((path, str(e).splitlines()[0][:140]))
        await ctx.close()


async def main():
    pages = sorted("/" + re.sub(r"(^|/)index\.html$", r"\1", str(p.relative_to(SITE))) for p in SITE.rglob("*.html"))
    if not pages:
        print(f"  COULD NOT RUN: no pages in {SITE}; build first"); return 2
    if len(sys.argv) > 1:
        base = sys.argv[1].rstrip("/")
    else:
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(SITE)))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{srv.server_port}"
    shells = sorted((pathlib.Path.home() / ".cache/ms-playwright").glob("chromium_headless_shell-*/*/chrome-headless-shell"),
                    key=lambda p: int(re.search(r"shell-(\d+)", str(p))[1]))
    found, trouble, offsite = [], [], set()
    async with async_playwright() as p:
        try:
            browser = await p.chromium.launch(executable_path=str(shells[-1]) if shells else None)
        except Exception as e:
            print(f"  COULD NOT RUN: no browser ({str(e).splitlines()[0][:120]})"); return 2
        gate = asyncio.Semaphore(AT_ONCE)
        await asyncio.gather(*[check(browser, gate, base, u, found, trouble, offsite) for u in pages])
        await browser.close()
    for path, bad in sorted(found):
        print(f"  SCROLLS SIDEWAYS: {path}  " + ", ".join(f"{px}px at {w}" for w, px in bad.items()))
    for path, why in sorted(trouble):
        print(f"  NOT MEASURED: {path}  {why}")
    if offsite:
        print(f"  note: {len(offsite)} off-site file(s) did not load, so their pages may be incomplete: "
              + ", ".join(sorted(offsite))[:200])
    print(f"  {len(pages)} pages, {len({p.split(' [')[0] for p, _ in found})} that scroll sideways, {len(trouble)} not measured")
    return 1 if found or trouble else 0


sys.exit(asyncio.run(main()))
