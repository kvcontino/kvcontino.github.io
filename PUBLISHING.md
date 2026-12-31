# Publishing this site

Quick reference for `kvcontino.github.io`. Not published — excluded in
`_config.yml`. Companion to `~/cheatsheet.md` (general CLI) and the memory notes
`project-kvcontino-site`, `feedback-typography-conventions`.

---

## Preview

Opening a file from the file manager shows **nothing** — no layout, no styling.
Two reasons, both fundamental: a source file's front matter is unprocessed until
Jekyll builds it, and `/_stylesheets/lite.css` is a root-absolute path that
`file://` resolves against the top of your disk. A static site needs a server.

```fish
cd ~/2_projects/kvcontino.github.io
bundle exec jekyll serve --host 127.0.0.1 --port 4000 --livereload
```

Then <http://127.0.0.1:4000>. Leave it running while you write; it rebuilds and
refreshes the browser on every save.

- `jekyll build` writes `_site/` and exits. `jekyll serve` builds, serves, watches.
- A rebuild **wipes anything hand-copied into `_site/`**. The typography specimen
  lives in `_ideas/`, which Jekyll ignores, so previewing it needs
  `cp _ideas/typography-specimen.html _site/` after each build.

---

## Adding a project

The Projects index is generated from **`_data/projects.yml`**. Do not edit
`_pages/presentations.html` to add one — that file is now only the loop.

```yaml
- title: Vermont Town Population Change
  url: /_resources/vermont-population-map.html
  date: 2026-03-15
  mark: choropleth          # a key from _includes/project-mark.html
  blurb: >-
    Town-level population change across Vermont, 2000 to 2020.
```

Put the entry where it belongs in the file: **the file's order is the display
order** and nothing sorts it. Sorting on `date` was tried and dropped, because
several projects share a date and Liquid's sort is not stable, so tied rows
would reshuffle between builds for no reason a reader could see.

`mark` names a drawing, not a file, so **a form can be shared**. The two
town-population maps are the same object with different geography, and both say
`choropleth`. Reach for an existing key first; draw a new one only when the
project's *form* is its own, not because it feels important. An unrecognised key
renders no mark and does not fail the build, so look at the page after adding
one.

> **The site has three mark scales and they are not interchangeable.** Nav icons
> are 24×24 rendered at ~17px, project marks are 40×40 at 40px, and the home
> page's figure marks are 120×76 at 160px. The four marks that appear at two
> scales were *redrawn*, not scaled: the age pyramid loses its bands and the
> relocation grid closes into a blob below about 80px. Detail budgets differ by
> a lot — three or four elements at 17px, six or seven at 40px.
>
> Draw a new mark on a scratch page and **render it at 3–6× before believing
> it**, because the failures are recognition failures, not geometry ones, and
> they are invisible in the source. `script/mark-sheet.py` does exactly that in
> one command — every mark, at 17px, 40px and a 6× blow-up, on the site's black
> — so the habit does not depend on rebuilding the scaffolding by hand each
> time. `--light` checks the same drawings survive a white ground. Rejected drawings so far: a pen that read as
> a scalpel, a dividers pair whose symmetric arc closed into a tent, a set of
> labelled dots that read as a bulleted list, and a three-cell choropleth whose
> shading assembled into an isometric cube. Each was geometrically fine.

A new entry goes out **on the site's one feed**, alongside posts — see below.

When a project's data or findings change, add or bump **`updated: YYYY-MM-DD`** on
its entry. The index shows it beside the original date, and the "last updated"
line uses the newest `date:` or `updated:` in the file. The feed ignores it, so
subscribers are not told about an old project twice. Leave styling changes out.

### The feed carries posts *and* projects

`feed.xml` in the repo root is **ours**, not jekyll-feed's. The plugin's
generator does `next if file_exists?(path)`, so a source file at that path
switches it off; the plugin stays in `_config.yml` because `{% raw %}{% feed_meta %}{% endraw %}`
is a separate tag and still emits the autodiscovery `<link>`.

The alternative — jekyll-feed's `collections:` option — only ever produces a
*second* feed at `/feed/<name>.xml`. One address is the point.

> **Never change an entry's `<id>`.** It is how a reader decides whether it has
> seen an item before, so a new scheme re-notifies every subscriber about every
> old post. Posts use jekyll-feed's exact expression, `post.id | absolute_url`
> — note that this is the URL *without* the `.html`, and is deliberately not
> the same string as the entry's `<link href>`. After touching this file,
> diff the built feed's post entries against the previous build before pushing.

Two things to know when editing the template:

- The `<?xml …?>` declaration must be the **first byte** of output, so it sits
  immediately after the front matter and ahead of the explanatory comment.
- Posts and projects are different types and Liquid cannot sort across them.
  The template builds one array of `DATE|kind|RANK|INDEX` strings, sorts that,
  and uses `INDEX` to reach back into the right source array.

### Checking the built site

```fish
script/check-site.sh              # build, then check
script/check-site.sh --selftest   # prove the checks can still FAIL
script/check-site.sh --no-widths  # skip the browser sweep, about 25 s
```

`--selftest` poisons a page in `_site/` per check, asserts the suite exits
non-zero, and reverts. Run it after touching `check-site.sh`: the reason it
exists is that a tightened glyph check once matched **zero pages while still
reporting `ok`**, and a check that cannot fail looks exactly like one that
passes. Each probe picks its own page — the first version used one page for all
of them and declared two checks broken that were merely being run somewhere
they did not apply.

The last check opens every built page in a browser and reports any that scroll
sideways between 360 and 1536px. It takes its pages from `_site/` and its extra
widths from the CSS breakpoints, so a new page or a new rule needs no upkeep.
To run it on the published site:
`script/check-widths.py https://kvcontino.github.io`.

The em-dash count **reports and never fails**: the standing preference is
em-dashes out of authored prose and kept in verbatim quotes, but the
methodology page's 72 are a decided exception, and a check that fails on a
decided exception only teaches you to ignore it.

### Share cards (og:image)

Pasting a URL into Slack, Signal, iMessage, Discord, LinkedIn or Mastodon makes
the app fetch the page and look for `<meta property="og:image">`. Without one it
renders a bare link. Cards live in `assets/og/` and are **generated**:

```fish
bundle exec jekyll build          # cards are cut from the built site
uv run script/build-og-cards.py
```

The art is the project's own mark and its own blurb, read from
`_data/projects.yml` and lifted out of the built projects page, so a card cannot
drift from the page it advertises. **Re-run it after changing a mark, a title or
a blurb**, and commit the PNGs.

Wiring differs by page, and the difference is the thing to get right:

| page kind | how it gets the tag |
|---|---|
| anything on `layout: default` | `image:` in front matter; jekyll-seo-tag renders the tags |
| everything, by default | the `defaults:` block in `_config.yml` → `site.png` |
| raw HTML or `layout: null` | full `<meta>` tags written by hand in its own `<head>` |

> **jekyll-seo-tag has no site-level image fallback.** It reads `page["image"]`
> and nothing else, so a top-level `image:` key in `_config.yml` is a silent
> no-op. It has to go through `defaults:`, which actually populates `page`.

> **Do not write a Liquid tag name literally, even inside an HTML comment.** A
> page with front matter *is* a Liquid template, comments included. A comment
> explaining that `{{ "{% seo %}" }}` does not run on a given page caused that
> exact tag to run, injecting a whole second SEO block into the middle of the
> comment and breaking it open. Name the plugin, not the tag.

Verify after any change to this — one image per page, the file present, the real
pixel size matching what the tag declares:

```fish
# every built page: which card, and how many og:image tags (want exactly 1)
for f in (find _site -name '*.html')
    echo (grep -c 'property="og:image"' $f) $f
end | sort -rn | head
```

The Medicaid Data Catalog is served from a separate repository, so its tags are
written by hand in that repo's `index.html`. The card itself is built here.

---

## Writing a post

```fish
script/new-post.fish "Post Title"
```

Creates `_posts/YYYY-MM-DD-slug.markdown` with front matter and opens it in
Obsidian. It keeps the **filename date and the `date:` field in step** — they
must agree, because Jekyll takes the URL date from the filename, and fixing a
published URL is expensive.

### Front matter

```yaml
---
title:  "Gems from the Vault"
date:   2026-08-03 09:00:00 -0400
layout: default
categories: notes          # sets the URL: /notes/YYYY/MM/DD/slug.html
description: "One line."   # blurb on /posts/, and what RSS + search show
---
```

- **Always set `description:`.** It is the only summary readers see before clicking.
- **`draft: true`** publishes the page at its URL but keeps it out of `/feed.xml`
  *and* `/posts/`. Good for something to link privately before announcing.
  Only safe on a post with an explicit `categories:` — it also flips Jekyll's own
  draft handling, which would otherwise change the permalink.

#### Keeping a post out of search

`draft: true` is not enough on its own. Hiding a post is three separate asks,
each with its own switch, because each is enforced by a different thing:

| ask | switch | enforced by |
|---|---|---|
| **unlinked** — not in `/posts/` or `/feed.xml` | `draft: true` | `jekyll-feed` + `posts.html` |
| **unlisted** — not in `sitemap.xml` | `sitemap: false` | `jekyll-sitemap` |
| **unindexed** — Google won't index it even if it finds the URL | `noindex: true` | `_layouts/default.html` |

A sitemap is a *suggestion* about what to crawl, not a fence. Leave off
`noindex:` and the post is still indexable the moment anyone follows a link to
it — which is exactly what you do when you "link it privately." Set all three,
and remove all three to publish for real. `_posts/2018-04-05-populationhealth.markdown`
is the worked example.

`noindex:` works on any page using this layout, not just posts.

### Write directly, no help needed

Prose, headings, **bold**, *italic*, links, lists, blockquotes, and markdown
tables. Tables are styled automatically — `.tablewrap table` matches alongside
`table.data`, so a plain markdown table gets small-caps column heads, rules and
lining figures with no extra markup.

### Ask Claude for

Figures with captions, `.note` asides, small caps on proper names, anything
using raw HTML. **If you hand-write HTML in a post, have the tag balance checked
before publishing** — an unclosed `<div>` silently swallows the rest of the page,
and Obsidian's preview does not show it.

```fish
# the check itself
python3 -c "
s=open('_posts/FILE.markdown').read()
for t in ('div','p','figure'):
    print(t, s.count('<'+t), s.count('</'+t+'>'))"
```

### House style

| device | markup | rule |
|---|---|---|
| proper name, first mention | `<span class="sc">Name</span>` | debut only; plain thereafter |
| term of art | `<span class="term">word</span>` | italic every time |
| its first appearance | `<span class="term debut">word</span>` | italic **and** red, once |
| inline capitals | `<span class="caps">text</span>` | tracked |
| aside | `<div class="note">…</div>` | red rule at the left |
| wide table or figure | wrap in `<div class="tablewrap">` | see the warning below about `markdown="1"` |
| link out to a project | `<a class="mark">` + inline SVG inside `<div class="marks">` | four-up grid, two-up under 600px |
| subscribe block | `<p class="subscribe">` | one per page at most; the nav already carries **Feed** |
| nav mark | `<svg class="navicon">` in `_layouts/default.html` | one per sidebar link; `aria-hidden`, `currentColor` only |
| project row | an entry in `_data/projects.yml` | see **Adding a project** above |
| current nav item | `aria-current="page"`, set in the layout | red; the attribute *is* the styling hook — do not add a class |

Never letterspace lowercase. Full rationale is in `_stylesheets/lite.css`.

> **A nav mark is drawn on a 24×24 viewBox and renders at about 17px.** That is
> the whole design constraint. Three or four elements is the ceiling: a globe
> takes a sphere, a meridian and an equator and no second latitude line; the
> **Posts** nib gets a lighter 1.55 stroke than its neighbours purely so its slit
> and vent hole stay open. Two earlier drawings were discarded for failing at
> size rather than on taste — a tapered sliver that read as a scalpel, and a
> dividers mark whose symmetric arc closed the legs into a triangle and read as
> a tent. Render any new mark at 3× before believing it; `_ideas/` is the place
> for the scratch page.
>
> The marks are the reason `.sidebar a` is `display: flex` and carries
> `margin-right: var(--track)`. The sidebar as a whole is pulled left by one
> track so that tracked capitals align optically rather than metrically; a row
> that ends in a mark has no trailing letter-space to absorb, so it needs that
> pull cancelled or the icon column hangs past the text column's right edge.

> **Inline SVG inherits the page's CSS, including the parts you did not want.**
> The career figure on `index.html` is hand-written SVG so that it picks up
> Sorts Mill Goudy and resolves `var(--ink)` — but it also inherited
> `.content`'s `word-spacing: 0.12em`, which font metrics cannot see, and the
> longest label overran the viewBox and was clipped mid-letter. Any SVG text
> sized from font metrics needs `word-spacing: normal`.
>
> Note also that `check-site.sh` strips `<svg>` blocks before its glyph scan,
> so **text inside inline SVG is not covered by it**. The font has no arrows and
> no geometric shapes; keep SVG text to letters, digits and the middot, and draw
> any mark as a path.

> **`markdown="1"` only works inside a Markdown document.** It is a kramdown
> feature, and kramdown never runs on a `.html` file — so a markdown table
> inside a `<div markdown="1">` on an HTML page renders as literal `|` pipes.
> Posts (`.markdown`) are fine. On an HTML project page, write real
> `<table>` markup, or better, ask whether the thing is a table at all: an
> ordered process is an `<ol class="stages">`, and a handful of headline
> numbers is a `.statrow`.

---

## Publish

```fish
git add _posts/2026-08-03-my-post.markdown
git commit -m "Publish \"My Post\""
git push origin master          # master deploys; there is no staging
```

> **"The deploy looks broken" is usually a stale stylesheet, not a bad build.**
> Pages serves `lite.css` with `cache-control: max-age=600`, so for up to ten
> minutes a browser or a CDN edge can pair **new HTML with the old CSS**. Inline
> SVG degrades violently under that mismatch rather than merely looking
> unstyled: on 2026-08-16 the front page's marks rendered at 1024×648 instead of
> 160×101, and the career timeline's bars fell back to `fill: black` on a black
> page and vanished, leaving a blank gap under a heading.
>
> `_layouts/default.html` now appends `?v={{ site.time | date: '%s' }}` to the
> stylesheet URL, which changes every build, so this cannot recur. **Before
> assuming a build is bad, diff the live files against local** — that is what
> settles it in one step:
>
> ```fish
> diff (curl -s https://kvcontino.github.io/_stylesheets/lite.css | psub) _stylesheets/lite.css
> curl -sI https://kvcontino.github.io/_stylesheets/lite.css | grep -i cache-control
> ```
>
> To reproduce what a reader with a stale cache sees, serve the previous
> stylesheet against the live HTML with Playwright's `context.route()`.

**A green `git push` does not mean the site updated.** Publishing is two stages:
`build` (Jekyll → artifact) and `deploy` (artifact → CDN). Deploy can fail on
its own, and when it does the *previous* version keeps serving — so the site
looks healthy and simply shows stale content.

```fish
gh run list --limit 3                                   # is the latest run red?
gh run view <id> --json jobs --jq '.jobs[]|{name,conclusion}'   # which job
gh run view <id> --log-failed | tail -20                # the actual error
```

Normal end-to-end is **under a minute**. If `deploy` sits in `deployment_queued`
and dies at ~10 minutes, that is GitHub not allocating a runner — it does not
show on githubstatus.com, re-running does not help, and neither does a new
commit. Wait and retry later.

---

## Who is reading this

Two separate things, answering two different questions.

**Google Search Console** — *are people finding it?* Impressions, clicks, and
the queries people actually searched, which no on-page script can see because
it happens before the visit. Ownership is the `webmaster_verifications:` key in
`_config.yml`, emitted into every page by `jekyll-seo-tag`.

DNS verification is impossible here and always will be: `github.io` is GitHub's
zone, so there is no DNS record you can add. If Search Console offers a *Domain
property*, it is the wrong kind — you need a **URL prefix** property verified by
HTML tag.

**GoatCounter** — *what happened after the click?* Dashboard at
<https://kvcontino.goatcounter.com>. No cookies and no personal data, so no
consent banner is owed. `count.js` skips localhost, so `jekyll serve` previews
are not counted. Anyone blocking scripts is not counted either; treat the
numbers as a floor, not a census.

### The snippet lives in three places, and that is the thing to remember

| pages | how they get it |
|---|---|
| anything using `_layouts/default.html` | free, nothing to do |
| standalone project pages in `_resources/` | **their own copy**, before `</body>` |
| `metro-age-structure/interactive_map.html` | injected by `src/site.py` upstream |

The middle row is the trap. A new project page in `_resources/` written as a
full standalone document inherits nothing, and there is no error — it just
quietly never appears in the stats. **If you add one, paste the snippet in
before `</body>`.** The five existing ones each carry a copy.

The third row is its own case because the file is generated: `src/site.py`
inserts the snippet before `</body>` as it copies, and refuses to publish if
the file's shape changes or if it already carries one. Do not hand-edit the
published copy — fix it in the pipeline, then re-run `make site`.

> That page was a bare *fragment* until 2026-08-15 — a `<style>` block, markup
> and a `<script>` with no `<html>`/`<head>`/`<body>` at all, served directly
> and left to the browser to wrap. It now emits a real document with a
> `<title>` and a description, which is what makes it a usable search result
> rather than a URL.

```fish
# which published pages are NOT counted? (want: none)
bundle exec jekyll build --quiet
grep -rL goatcounter _site --include=*.html
```

---

## Structure

| path | what |
|---|---|
| `index.html` | About |
| `posts.html` | `/posts/` index — honours `draft: true` |
| `_posts/` | blog posts; **filename date is load-bearing** |
| `_pages/presentations.html` | Projects list — generated from `_data/projects.yml` |
| `_resources/<slug>/` | standalone project pages |
| `_ideas/` | scratch, to-do list, typography specimen — **Jekyll ignores this** |
| `_drafts/` | a real Jekyll collection: every file is parsed as a post. Put scratch in `_ideas/`, never here |
| `_stylesheets/lite.css` | the whole theme, with rationale in comments |
| `assets/fonts/` | self-hosted Sorts Mill Goudy — **do not replace with Google Fonts**, their subset drops small caps |

**Posts vs Projects.** A post is short — a thought, a chart, a note. A project is
larger, ongoing, curated, and lives in `_resources/`.

**What belongs in `_resources/` — settled 2026-09-03, because the question kept
recurring.** `_resources` is in `include:`, so **everything in it is published
and web-reachable whether or not a page links to it.** There is no "private
corner" of this directory; an unlinked file is unlisted, not unpublished. The
rule actually in force, read off what is already here:

> A file belongs in `_resources/` when a published page **cites it as
> provenance** — the script that built the chart above it, the JSON the page
> fetches. It is part of the argument, not a byproduct of making it.

Checked against reality rather than assumed, and the recurring version of this
question had it backwards: `build-nny-population.py` and
`build-vermont-population.py` are **not** unlinked — each is cited by the map it
builds (`nny-population-map.html`, `vermont-population-map.html`), which is the
pattern working exactly as intended. The genuinely unlinked files are
**`update-towns-format.py`** and **`mcaid/convert_mc.py`**, one-off conversion
utilities no page cites. They are published to nobody and belong in the project
repo instead — harmless where they are, so this is a tidy-up, not a defect.

The distinction worth holding: *published* and *linked* are independent here.
`exclude:` controls the first, a page's own markup controls the second, and
conflating them is how a directory becomes both a publishing surface and a data
dump without anyone deciding it should be.

**`_resources/metro-age-structure/` is mixed**, per file, and the old blanket
"this directory is generated" rule was wrong:

| file | authored where |
|---|---|
| `report.md`, `manifest.md`, `figures/`, `interactive_map.html` | **generated** by `src/site.py` in `~/2_projects/metro_age_structure/` — edits here are overwritten |
| `index.html` | **hand-written here.** `site.py` never writes it |

Regenerate the report alone with `.venv/bin/python -m src.report` then
`src.site.publish_report()`. **Not `make site`** unless you mean it: that
re-renders all eight figures and dirties every SVG with a fresh timestamp and
new random clip-path ids even when nothing changed.

The GoatCounter injection guard belongs to `interactive_map.html` specifically —
`site.py` inserts the snippet as it copies and refuses to publish if the file's
shape changes or if it already carries one.

**`_resources/homeownership-reach/` is mixed.** `index.html` is hand-written here. The eleven report pages, `data/`
and everything in `_includes/homeownership-reach/` (figures and `reports.css`) are generated by `uv run src/43_site_pages.py` in
`~/2_projects/homeownership_reach/`, so edits to them are overwritten. The same script refuses to finish if a number in
`index.html` no longer matches the model; after a prose edit, run it with `check`.

**`_resources/onecare/` is mixed**, and the line matters:

| part | authored where |
|---|---|
| `figures/*.svg` | **generated** by `_resources/onecare/build_figures.py`, off `data/results_manifest.json` (built upstream by `analysis/build_results.py` in `~/2_projects/onecare_retrospective/`) |
| `index.html`, `methodology.html` | **hand-written here.** Prose, `<figcaption>`, and `alt=` are all editable in place |

So a narrative pass runs no pipeline and touches one file. Two things do cross
the line: text *inside* a plot is glyph-pathed into the SVG (not greppable, not
editable as text — it needs a rebuild), and every number in the prose is
answerable to `data/results_manifest.json`.

```fish
# read a section as plain text, or count words section by section
~/2_projects/authoring-tools/prose.py _resources/onecare/index.html
~/2_projects/authoring-tools/prose.py _resources/onecare/index.html "four cents"
```

Read prose diffs by word, not by line — rewrapping a paragraph makes a line
diff useless:

```fish
git diff --word-diff=color -- _resources/onecare/index.html
```

### Rewriting prose: `prose-review`

`prose.py` *reads* a page. **`prose-review` is how prose gets rewritten**, and
it is the only sanctioned way to edit prose on these pages in bulk. It extracts every prose string — including the ones a `<p>`-only scan
misses, like stat-tile notes, legend captions and the labels on the mark links
— into one flat file, and writes the edits back into the markup with the
inline spans, links and footnotes preserved.

```fish
prose-review _resources/onecare/index.html            # extract, $EDITOR, apply
prose-review --extract _resources/onecare/index.html  # edit in Obsidian instead
prose-review --diff    _resources/onecare/index.html  # what would change
prose-review --apply   _resources/onecare/index.html
```

Both live in **`~/2_projects/authoring-tools/`** (September 2026), not in this
repo. None of those tools was ever about this site — each takes a path and does
something to it — and keeping them here meant they could only be used here.
`prose-review` is on PATH through a wrapper in `~/.agent-config/scripts/`, the
same arrangement `library-search` uses. The protocol, including how a model is
expected to mark the claims in prose it drafts, is
`~/.agent-config/commands/prose-review.md`; `check prose` proves its write-back
gates can each still fail.

`render-check.py` and `figure-churn.sh` moved with them, and
`build-sdud-map.py` moved into the new `sdud-nadac` repo, which now versions
that pipeline.

> **It fails closed and it means it.** Nothing is written unless the page still
> matches the fingerprint taken at extract time, every block key still matches,
> every footnote and link marker survives the edit, and the candidate page
> re-reads as exactly what you wrote. A refusal has cost nothing; re-extract
> and carry the edits across.
>
> **A dropped footnote marker is refused by default**, because a plain-text
> editor silently drops them on paste and an absent marker is ambiguous between
> an artifact and an intended cut. `--allow-drop b05:F1` to mean it.
>
> Do not hand-roll a chain of `str.replace` calls over a page instead. That is
> what this replaces: each call matches against a buffer the previous ones
> already rewrote, and three edits in a single `inject_page.py` run failed that
> way — one claim that lived in three places where two passes caught two of
> them, a range edit that rewrote the sentence a later edit then could not
> match, and a footnote that had to be anchored on its rewritten ending.

**`assets/css/style.scss` is deliberately empty.** It overrides the
github-pages gem's injected default theme, which otherwise publishes 136 KB of
unused CSS. Do not delete it.

---

## Gotchas

- **Obsidian autosaves continuously.** If Claude edits a file you have open, one
  of you loses. Close it, or say which file you are in.
- **`.obsidian/` is gitignored** — vault config, not site content.
- After changing `lite.css`, look at `_ideas/typography-specimen.html` first.
  Every device the stylesheet offers appears there exactly once.
- `grep -c` counts matching **lines**, not occurrences. Use `grep -o … | wc -l`
  when the number is the point.
