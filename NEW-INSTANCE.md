# Creating a new documentation instance · Новий примірник документації · Criar uma nova instância

Three complete versions of the same guide. Pick your language:

- [English](#english)
- [Українська](#українська)
- [Português](#português)

---

<a name="english"></a>

# English

## What you end up with

A protected MCP server that answers questions about one body of documentation, from a local corpus, with four
protection layers. The shared code is never touched: a new domain adds one data folder under `instances/` and, only
if the target site needs it, one new reader under `engine/readers/`.

## Before you start

| Requirement | Why | Optional? |
|-------------|-----|-----------|
| bash (Linux, macOS or WSL on Windows) | `df` calls the Linux `.venv/bin/python`; a native Windows shell cannot run it | no |
| Python 3.10 or newer | the whole engine | no |
| Docker | meaning search (Qdrant); without it the server searches by words only | yes |
| Anthropic API key | only the `ask` step, the project's own agent | yes |

Everything except the first step runs from the repository root `docfactory/` as `./df <instance> <step>`.

## Practices from the instances built so far

What building sixty-odd instances taught. Each line once cost a re-fetch or a wrong answer.

- **Agree the scope before any work.** Sources, in order of trust: the official site, the official repository, the
  package registry. The npm registry is the base for packages, versions (canary included) and migrations. When the
  documentation covers several versions, the default is the most downloaded one; when two are close, answer for
  both.
- **Environment before corpus.** Make sure the environment is ready first: the shared venvs (`.venvs/cpu`,
  `.venvs/gpu`) exist and the root `.env` has a `GITHUB_TOKEN` line for GitHub sources (the anonymous API allows 60
  requests an hour). The instance's own venv and `.env` are needed only in the cases of step 1. Do not run
  `refresh`, `vectors`, `smoke` or `quality` before that.
- **Try the reader on several kinds of pages before the full fetch:** an overview, a task page with tabs or
  accordions, a reference page, a changelog entry. Two pages are not a sample: a reader that missed tab panels once
  cost two full re-fetches of a 3 000-page site.
- **Fix readers offline.** Every response is kept in the raw store `raw/` (step 6); after a reader fix run
  `./df <domain> build`, not a new `refresh`.
- **Long runs outlive the terminal.** Start a fetch of hours detached, e.g.
  `setsid nohup ./df <domain> refresh > refresh.log 2>&1 &`. An interrupted run continues with
  `refresh <source where it stopped>` and then `refresh --missing`.
- **Build order:** documents → `vectors` → `smoke` → `quality` → tuning until «as the model» is 10 of 10 →
  `smoke` and `quality` again → README → learning plans and the map `docs/learning-map.md` last.
- **The learning plans close the build.** An instance is not finished until every plan `instances/*/LEARNING.md`
  and the map `docs/learning-map.md` know it: in the plan's tool table — «є примірник `<name>`», in the list
  «Є примірник» — a line, in the day that leans on it — the server in its «Сервери MCP» row; from the list
  «Примірника ще немає» and from the map's «Чого бракує» the instance and what it stands in for are removed; the
  map's list of instances and its phase tables take it. While at it, check the instances built earlier against the
  plans.
- **`config.json` keys** (step 2): `slug_rewrite` when a site renamed its files between versions, `families` for
  sources that are editions of one site, `max_per_doc` and `fusion_depth` only by measuring `quality`;
  `answer_hosts` lists every host the documents link to, pages outside the documentation site included. The source
  field `name_prefix` keeps the «overview» and «line-2» documents of several packages in one instance apart.
- **Generated API references** (TypeDoc and the like): the subheadings «Parameters», «Returns», «Default Value»,
  «Inherited from», «Extends» split every member into one-word excerpts and tear a default value away from its
  option. The `sitemap-html` field `inline_titles` turns them into labels inside the member's section. Pages of type
  aliases and variables are genuinely short; `min_chars` keeps them instead of rejecting them as error pages.
- **A site assembled from repository files** (VitePress: `<!--@include-->`, `<<< @/snippets`, `{{…}}` variables from
  `<script setup>` and `package.json`) is read from the tags with the `ghdocs-history` field `vitepress`: the page
  comes out as the site shows it, and its revision counts the inserted files too. Before the full fetch, try the
  reader on a local bare clone of the repository: every tag and file is there offline. Versions released without a
  tag (changesets) are taken from the release commit, its full SHA standing as the key in `tags`.
- **Generated text inside a page does not make a revision.** A Vocs site (`ghdocs-history` field `vocs`) keeps a
  twoslash type cache of several kilobytes in every code block (`// @twoslash-cache: …`), rebuilt with the types: a
  revision hashed from the raw file gives an unchanged page a new document almost every release. Hash the text the
  reader sees, without such lines; the release commit of an untagged version is the `gitHead` field of that version
  in the npm registry.
- **A documentation site without versions** (Foundry Book: one living branch, no tags) gets versions by release day:
  for each stable release, the last commit of the documentation repository before the release was published
  (`git rev-list -1 --before=<published_at> master` in a bare clone); its full SHA is the key in `tags`. Two releases
  on the same commit share one key: `"<sha>": "1.3.4, 1.3.3"`.
- **A dated site whose repository merged the next major's branch** (v2.vuejs.org: branch `2.0` merged into master
  hours before 2.0.0 reached npm): the snapshot of the last 1.x release falls after the merge and gets the 2.0
  text. The old line goes into its own source whose `branch` in `eras` is the full SHA of the last master commit
  before the merge; `before` does not help, because the commit list up to that moment also holds commits of the
  merged branch, and the newest of them leads the first-parent chain into it.
- **A site whose generated pages are synced from the code before a release** (biomejs.dev: rule pages, the CLI and
  configuration references arrive as «synchronize to `<code commit>`» commits): a snapshot «before the next release»
  would already carry the next release's rules. The snapshot of a version is the last commit before the first sync
  of a code commit that is not in the release (`git merge-base --is-ancestor <commit> <gitHead of the version>`);
  while the site lived in the code repository, it is the release commit itself.
- **A component whose text lives in its own file** (`<PackageManagerBiomeCommand command="check" />`): the command
  is built from the component file of the same snapshot, and the page revision includes that file — sites change
  such templates (`npx @biomejs/biome` → `npx biome`).
- **Before the full fetch, list what the pages insert.** `git grep` over a bare clone shows every include target and
  its extension: a reader that took only code extensions silently dropped extension-less command output and
  `foundry.toml`, and a second fetch was needed. Recorded terminal output carries ANSI colour codes. After the fetch,
  `grep` the corpus for leftover `[!include` and `{{#include`.
- **A site that moved its folders** (mdBook `src/` → Vocs `vocs/docs/pages` → `src/pages`): derive the
  `slug_rewrite` rules with a script that matches document titles across the periods, then check in
  `index/passages.json` that a section key (`slug` and `section`) is shared only by sources of one family; an old
  edition under a different key takes a result slot from the new one.
- **Release facts that live in JSON, not in docs** (Node.js: the release schedule and the list of every release with
  the bundled npm, V8, OpenSSL): a small reader copies the dates and versions from the official files and draws no
  conclusions of its own; the schedule changes. Without it the instance cannot answer «is X still supported».
- **A changelog next to a docs corpus**: take the release heading and the notable changes, cut the list of commits,
  and label versions of a second product («npm-11.0.0») so the version filter never mixes them with the first.
- **Two numberings in one instance** (Foundry 1.8 and forge-std 1.8): label the second one (`forge-std-1.17.0`, the
  field `version_prefix` for releases) so the version filter never mixes them.
- **A documentation branch that moved to a prerelease** (Drizzle: in December 2025 the site's `main` merged the 1.0
  beta docs and now installs `drizzle-orm@rc`): an instance of stable versions ends its site snapshots at the last
  commit before that merge, later stable releases share that key, and what changed in them comes from the changelogs.
  Look at the install commands of the newest snapshot (`@rc`, `@beta`, `@next`) before trusting it.
- **Tabs whose names live in the container** (Astro MDX: `<Tabs items={['PostgreSQL', 'MySQL']}>` with bare `<Tab>`,
  `<CodeTabs items>` where every code block is a tab): label every tab from `items`, or the examples of all dialects
  merge into one unlabelled run of code. Imported MDX pieces with properties (`<InstallPackages lib='pg'/>`,
  `{props.lib}`) are expanded with the values substituted, inside table cells too (`ghdocs-history` field
  `astro_mdx`). Before the full fetch, run the reader offline over every snapshot of a bare clone and count leftover
  component tags and `{props.`.
- **Tutorials that repeat a step in every tab under its own heading** (four «Push your changes to the database» on one
  page) take every result slot for a command name: `max_per_doc` 1 leaves such a page one slot.
- **A changelog kept as one file per version** (`changelogs/drizzle-kit/0.31.4.md`) starts straight with a section:
  the title comes from the path (`path_title`) and so does the version (`path_version`), labelled per package.
- **An npm packument above the response ceiling** (drizzle-orm with hundreds of branch builds: 65 MB) is fetched
  compressed: field `gzip` of `npm-versions`.
- **A site that moved pages many times** (Prisma: Gatsby, Docusaurus, Fumadocs, each with its own folders): take the
  rename pairs for `slug_rewrite` from the site's own redirects (`static/_redirects`, `vercel.json`), following
  chains to a page alive in the newest snapshot; keep a pair only when the old and new page share the tail of the
  address or the title, and never appear in the same version. Pages renamed without a redirect pair up the same way
  by title and a tail of two address words.
- **A live tree that keeps copies of older versions or previews of the next one** (`orm/v6`, `docs.v6`, `next/`,
  `v8/`): exclude them, or every snapshot would carry old pages under new version numbers. A patch of an older line
  released after the next major (6.19.1 after 7.0.0) shares the last snapshot of its own line.
- **One branch with a folder per version** (Prisma 1: `docs/1.0` … `docs/1.34`): one tag, the version from the folder
  (`path_version`), and a `slug_rewrite` that drops the version folder so identical text of different versions
  merges.
- **A renamed repository** (prisma/prisma → prisma/orm): the GitHub API answers the old name with a redirect, which
  the whitelist refuses; declare the new name.
- **Shared MDX pieces with conditions on properties** (`{props.database && (<ul>…</ul>)}`, `${props.x.toLowerCase()}`
  inside a `<CodeBlock>` template): evaluate the conditions before substituting, or an empty property leaves raw JSX.
- **A reader tried offline on every snapshot** without downloading images: a partial clone
  (`git clone --bare --filter=blob:none`), then the needed blobs in one batch (`git fetch --stdin origin` with their
  SHAs). `git ls-tree -l` asks for blob sizes and fetches every missing blob one by one — leave `-l` out.
- **TypeDoc reference kept as markdown in the repository** (jose `docs/`): the `ghdocs-history-typedoc` reader turns
  member subheadings ("Parameters", "Returns", "Call Signature") into labels inside the section (`inline_titles`)
  and cuts sections that repeat on every page (`drop_titles`: "💗 Help the project", "Defined in" with a code line
  that shifts with every release and keeps member sections from merging across editions).
- **A version number printed on every page** (the Deno import `deno.land/x/jose@v3.20.4/…`) makes every release a new
  edition of every page; `list` shows the count before the download. Such tags go into a source of their own in the
  same `families` entry and are fetched in parallel; identical sections still merge in the passage cache.
- **`ghdocs-history` without `folders` reads `docs/`**: a source meant only for root files (`files`) needs
  `exclude: ["/"]`, or it repeats the documentation of the neighbouring source.
- **A package version published without its README** (next-themes 0.3.0) takes the README from that version's tag as
  a source of its own; a `slug_rewrite` rule gives it the key of the package README, so unchanged sections merge into
  one passage with every version.
- **Versions with neither a tag nor a `gitHead`** (next-themes 0.0.1–0.2.1) take the repository files from the last
  commit of the main branch before the version's publish time in the npm registry (`time`); two versions on one
  commit share a key: `"<sha>": "0.1.0, 0.0.16"`.
- **A package that never left 0.x** needs `version_line_depth: 2`, or every version falls into the one line «0» and
  the version filter cannot tell 0.4 from 0.3.
- **After a new reader, compare headings of the raw file and the written document** for every page (headings outside
  code blocks, from `raw/`): nuqs pages lost whole sections when a lazy match of a `<HumanContent>`/`<LLMContent>`
  pair ran on to the next block, and a sentence starting with the word "import" swallowed a code fence. A count that
  differs points at the page; an empty demo section explains itself.
- **Independent sources fetch in parallel**: one detached `refresh <id>` per long source (the site, a second
  repository) and one for the rest; each process keeps its own pause per host.
- **A platform with dozens of packages, each numbered on its own** (Upstash: `@upstash/redis` 1.39, `qstash` 2.12,
  `vector` 1.2, the Python clients…): every version carries its package name. Tag values «redis-1.39.0» in
  `ghdocs-history` and `ghcode-history`, `version_prefix` in `npm-versions`, `npm-tarball-files`, `pypi-versions`,
  `ghreleases` and `ghreleases-stable`; a monorepo tag `@scope/pkg@x.y.z` becomes «pkg-x.y.z». Otherwise
  `version: "1"` mixes twenty products and the line list says nothing.
- **An empty `readme` field in the npm registry does not mean the tarball has no README** (20 `@upstash` packages,
  `redis` and `qstash` among them). Decide README sources by the count of stable versions, take the file from the
  tarball with `(?i)^readme(\.\w+)?$`, and treat the few «без файла» as the exception.
- **Example folders with the same names in several repositories** (`examples/nextjs` in seven SDKs) share one
  section key: `name_prefix` of `ghexamples` (the repository name). The shared-keys scan also catches a package that
  lives on npm and on PyPI under the same name (`qstash` → `name_prefix` «qstash-py» for PyPI).
- **A product removed from a documentation site** (Upstash Kafka) comes from the commit before the removal:
  `commits?path=<folder>` gives the deleting commit, its parent is the snapshot; the source carries no version.
  Mintlify writes its «Documentation index» block in either case — the reader matches both.
- **One call shown in many languages** (resend.com: every endpoint in eleven) — `drop_code` of `sitemap-mintlify` lists
  the code-block titles to leave out (`["PHP", "Python", …]`); census the titles of a few pages first, and drop by name,
  never keep by name: guides title their blocks with file paths (`app/api/send/route.ts`).
- **Check `dist.unpackedSize` before a README source of npm.** A package that once bundled its app (react-email 1.x–4.x
  with the preview server) has tarballs over the 50 MB limit, and the whole source fails on the first of them. If the
  README repeats the site, drop the source — and remove its tarballs from `raw/` before the archive (they are found by
  the `url` in the header of each stored file), or they make up most of it.
- **README from GitHub when the tarballs of all versions weigh gigabytes** (`sanity` — 10 GB unpacked, `@sanity/cli` —
  5 GB): `npm-readme` with `files` on raw.githubusercontent.com at `{ref}` (`gitHead`, else `tag`); several templates
  for a package that moved between repositories, and a template with the tag spelled out
  (`refs/tags/@sanity/cli@{version}/…`) when tags are named after the package. A packument over 50 MB (thousands of
  canary builds) passes with `gzip: true`; packages with their own numbering get `version_prefix` (`client-`).
- **A TypeDoc reference next to the site** (reference.sanity.io: 3612 pages, half of all fragments) — `sitemap-md-suffix`
  with `md_suffix: "/index.html.md"`, `drop` for the «Defined in: src/…» lines and `heading_floor: 3`, so a fragment
  holds a whole property and not its «Returns». If the site pages for plain words (`Reference`, `Array`) still drown
  under the reference, raise `fusion_depth` by measurement (20 gave «as a model» 7 → 10 of 10).
- **A TypeDoc reference whose markdown pages are listed in `llms.txt`** (PixiJS 8, PixiJS 3D: pixijs.download/v8.23.0/docs)
  — reader `llms-typedoc`: `heading_floor: 3` keeps a whole class member as one fragment (268 pages carried 28 850
  «Parameters», «Returns», «Default» subheadings), and `skip_inherited: true` drops the members TypeDoc copies from
  parent classes onto every page (4 765 of 6 865) and leaves a list «Inherited members» with their origin. The
  constructor always stays. The reader takes only links inside the source's own `within`, so one `llms.txt` shared
  by guides and reference can feed two sources. Old lines of the same reference (HTML, one template) go as one
  family with a `slug_rewrite` that removes the version from the page key: identical text of neighbouring lines is
  indexed once.
  A member stays when its parent has no page in the corpus: TypeDoc names such a parent in plain text (`PixiMixins`)
  or links to a page that `llms.txt` does not list (`AccessibleOptions`). The first build dropped these too and lost
  638 descriptions (`accessible`, `cullArea`); after any build with `skip_inherited`, compare the origins of the
  dropped members with the list of pages.
- **Markdown twins where only some pages have a title** (qdrant.tech: the documentation and the blog start with «# Title»,
  the articles do not) — reader `sitemap-md-h1`: for a page without «# » it takes the title from `<h1>` of the HTML page,
  and without `<h1>` from `<title>` minus `title_strip` (« - Qdrant$»); `exclude` drops the listing pages of a section.
  `sitemap-md-suffix` would name such an article after its first subheading and cut that subheading out of the text.
- **A configuration file of tens of thousands of characters** (`config/config.yaml` of Qdrant 1.20: 25 565 characters
  in one fragment) — `ghcode-history` with `outline: ["yaml"]`: a section per top-level key and per key one level
  below it, each with the comments above it. Short nested sections stick to their parent, top-level keys never do.
- **An OpenAPI file per version** (Qdrant: 29 minor lines) — one `openapi` source per version, all of them in one
  `families` entry, and `slug_rewrite` that cuts the version out of the document name
  (`^qdrant-\d+(?:-\d+){1,2}-rest-api-` → `rest-api-`): without the common name the editions never merge, and with it
  identical sections of different versions become one fragment (12 243 → 10 652).
- **A TypeDoc reference built inside a Starlight site, HTML only** (fabricjs.com/api, plugin starlight-typedoc: no
  markdown pages in the repository or on the site) — reader `sitemap-starlight-typedoc`, the same two fields as
  `llms-typedoc` applied to HTML. A member is dropped only when its «Inherited from» line links to the parent: a
  parent named in plain text has no page of its own (`SelectableCanvas` for `Canvas`, 146 members), and the member
  is described nowhere else, so it stays. Check this before trusting `skip_inherited` on a new site: count the
  origins without a page.
- **Release tags without dots** (fabricjs/fabric.js: `v740` is 7.4.0) — reader `ghreleases-tag-version` with
  `tag_version: [pattern, replacement]`. The common reader reads «740» as the version, and the filter by line «7»
  misses the notes. `smoke` shows the symptom as «not every document carries a version» when one tag has a letter
  (`v542b`); look at the version lines of the releases even when it passes.
- **A Kirby CMS site kept in the repository** (svgjs.dev: one branch per documentation line, `source-3.2` …
  `source-2.7`; a page is a folder with `default.txt` holding the fields `Title:` and `Text:` separated by `----`) —
  reader `ghdocs-kirby`, the same fields as `ghdocs-history` with `extensions: ["default.txt"]` and one SHA per branch
  in `tags`. Without it the `----` under `Title:` reads as a setext underline and every page is titled «Title: …»;
  the reader also turns Kirby links `(link: … text: …)` into markdown. `site` with `{version}` gives the address of
  every line; `slug_rewrite` drops the numeric folder prefixes (`14-plugins` and `15-plugins` are the same page).
- **Plugins whose major is not the core's** (svg.panzoom.js 2.x works with SVG.js 3, svg.draggable.js 3.0.0 under the
  old name already does) — a `version_prefix` per plugin (`panzoom-`) and, in the prompts and the README, which plugin
  line goes with which core, taken from the dependencies in the npm registry, not from the version numbers.
- **A site in its own tag markup, kept in the repository** (paperjs.org, the woods system: `<title>`,
  `<api Path.Circle(center,radius) />`, `<paperscript>`, `<note>`, `<page "/…/" />`) — reader `ghdocs-woods`, the same
  fields as `ghdocs-history`; the page title comes from its folder (`path_title`), the address from an explicit `site`
  map checked against the site. The repository has no tags but a commit per release («Release version …»): take the
  site at those commits with the package version as the label, otherwise a search in the most downloaded line (0.12)
  finds no tutorials, because one snapshot carries only the newest label.
- **An API reference shipped inside the npm package** (paper: `dist/docs/classes/*.html`, the project's own JSDoc
  template; the site shows only the newest version) — reader `npm-tarball-classdocs` with `versions`, `match`, `cite`
  and `skip_inherited`. Hash the converted text, not the HTML: the pages of neighbouring versions differ in markup
  around the same text (349 pages, 153 different texts). Example pages that are HTML with an embedded script go
  through `ghcode-history` with `html_pages: true`.
- **A dr.js reference: one HTML page for the whole API** (Snap.svg `doc/reference.html`: a menu of six hundred links
  and two hundred `<article id="Element.attr">` blocks) — reader `ghdocs-history-drjs`: a section per article, inner
  headings as bold lines. The heading level of a method differs between versions (`<h4>`, `<h3>`, `<h2>`), so a
  generic HTML reader splits each version its own way. When nearly the whole corpus is one document, write the
  `quality` targets as sections (`api-reference#paper-circle-x-y-r`): a bare document target counts any of its
  sections as a hit, and the first measurement here showed 10 of 10 that meant nothing.
- **Content that lives in the YAML front matter, not in the page text** (svgo.dev: the parameters of a plugin with
  descriptions and defaults sit in the `svgo:` block of the `.mdx` file, and the site draws a table from it) — reader
  `ghdocs-history-svgo` moves the block into the text as a «Parameters» section. `ghdocs-history` keeps only `title`
  from the front matter, so before trusting a Docusaurus source, open one page on the site next to its file: what the
  site shows and the file body lacks comes from the front matter or a component. The reader stops on a line of the
  block it does not understand instead of skipping a parameter.
- **A check query must be what its name says.** `ua_query` has to be Cyrillic only: one latin identifier in it
  («viewBox») gives a token, and three `smoke` checks fail in a way that looks like Cyrillic text in the corpus.
- **A specification in several editions** (`svg`: SVG 1.1, the SVG 2 snapshot and the SVG 2 editor's draft; a CSS
  module as its W3C publication and as its editor's draft) — one source per edition with its `version`, all of them in
  one `families` entry, and section numbers kept only in the document title. Numbering differs between editions
  («Paths» is chapter 8 of SVG 1.1 and chapter 9 of SVG 2), and with the number in a heading the same section of three
  editions takes three result slots of three. Readers: `svg-chapters` for a multi-page edition whose chapter title
  stands in `<h1>`, `spec-html-edition` for a single page (`spec-html` plus `version` and `prefix`).
- **Editions built by different tools differ in typography, not in text** (the SVG 2 draft is built by Bikeshed and
  puts element names in `<code>` and a typographic apostrophe where the snapshot has neither) — before counting on
  merged excerpts, `diff` one unchanged chapter of two editions. Once the reader dropped inline code marks and
  straightened the apostrophe, 1 086 excerpts merged, and the `versions` list of an excerpt now shows where the draft
  departs from the publication.
- **Formulas in MathML vanish silently**: the shared HTML parsers skip the `<math>` subtree, and a section about
  converting arc parameters is left with words and no formula. Count `<math` in the pages before choosing a reader;
  `svg-chapters` and `spec-html-edition` write a formula as a line of text (`x_1`, `(a) / (b)`, `sqrt(...)`, a matrix
  as rows separated by «;»).
- **Find the address of the current editor's draft on the title page of the publication** («Latest editor's draft»),
  not by habit: svgwg.org served a copy of the SVG 2 draft a year older than the published snapshot, while the live
  draft is on w3c.github.io.
- **One instance for a task, many libraries** (`pdf-js`: 23 npm packages for PDF in JavaScript) — when the question
  starts from a task and no single library covers it. Every package gets its own `version_prefix` («pdf-lib-1»,
  «pdfjs-dist-6»): without it the line «4» means a dozen packages at once. `ghdocs-history` has no such field, so the
  prefix goes straight into the labels of `tags` («v0.21.0» → «pdfkit-0.21.0»). The map «task → library» is written
  into `prompts/search.txt`, and the prompt tells the model to search without `version` when the user names a task.
  Own-words results are lower than usual (5 of 10): several libraries answer one task and share the result slots.
- **A README from the package costs the whole package in the raw store.** `npm-tarball-files` downloads every tarball,
  and the raw store keeps it: 30 versions of `mupdf` and five of `pdfjs-dist` made the archive 264 MB. Sum
  `dist.unpackedSize` over the versions before choosing it; prefer `npm-readme` (the file from the repository at the
  commit of the version) and keep tarballs for small packages, for versions without a commit, and for files that exist
  only in the package (a `.d.ts` with JSDoc as an API reference — then limit the versions with a `skip_versions`
  expression that skips everything except the listed ones).
- **`folders: []` does not mean «no folders»**: `ghdocs-history` then reads the default `docs` folder, and a source
  declared for seven files of Puppeteer brought the whole top level of `docs/` with it. With an explicit `files` list
  add `exclude` for the rest of that folder and check the list of document keys after the first run.
- **API written as Sphinx directives, not headings** (the MuPDF JavaScript reference: `.. method::
  PDFPage.prototype.applyRedactions(...)`) — reader `ghdocs-history-jsdomain` turns each directive into a heading;
  with `sphinx: true` alone a page of 134 methods had five sections and no excerpt named its method.
- **A C API whose reference is the header files** (MuPDF: the documentation pages cover part of the functions, the
  description of each one stands in a comment above its declaration) — reader `ghcode-history-ch`: a section is a
  group of declarations separated by a blank line, with its comment as plain text and the declarations as code; the
  title is what the group declares («fz_open_document()», «fz_document_drop_fn», «struct fz_page»). `ghcode-history`
  with `outline: true` splits only at Doxygen «/** … */» comments: half of the MuPDF headers and every header before
  1.17 use plain «/* … */», and such a file of 35 thousand characters stayed one section without a single function
  name.
- **Keep the signature out of the heading** (PyMuPDF: `.. method:: get_text(option, *, clip=None, …)` inside `..
  class:: Page`) — reader `ghdocs-history-pydomain` titles the section «Page.get_text()» and puts the full signature
  on the first line of the body. A signature changes between versions, and with it in the heading the same method of
  different versions got different section keys and took several result slots; with the name alone the versions
  collapse into one.
- **A site that changed its layout between versions** (MuPDF: `docs/tools/mutool-draw.rst` since 1.26,
  `docs/src/mutool-draw.rst` in 1.22–1.25, `docs/manual-mutool-draw.html` before) — take every layout as its own
  source and bring the names of the same page together with `slug_rewrite` in `config.json`; without it one page takes
  three result slots.
- **Check the bookmark levels of a PDF book before the first run**: `depth` of `pdf-outline` counts from zero. For
  «MuPDF Explored» (parts, chapters, sections) `depth: 2` gave 227 documents of a few hundred characters, `depth: 1`
  gave 49 chapters. `engine: "pdfium"` removed the ligatures («ﬁ», «ﬂ») that pypdf left in every other word.
- **A C API whose reference exists only as gtk-doc comments in the code** (libvips: the site libvips.org/API is built
  from the comments above the functions and serves only its three newest lines) — reader `ghcode-history-gtkdoc`:
  every «/** name: … */» comment becomes a section titled with the function («vips_resize()»), with the declaration,
  the parameters and the description; the gtk-doc and gi-docgen link markup («@scale», «%NULL», «#VipsKernel»,
  «[method@Image.shrink]») becomes plain names. The reader reads each file while it builds the list, so a file without
  such comments gives no document, and a document is a unique text of the reference, not a unique file: of 3,517
  unique source files of 18 lines 1,272 documents remained. The raw store makes the second read free.
- **Print full paths when you compare the layout of a folder across tags.** A probe that cut «docs/» out of the paths
  with a plain replace showed `docs/src/content/docs/api-resize.md` of sharp 0.34 as `src/content/api-resize.md`, and
  a source for a layout that never existed failed with «no allowed .md».
- **A manual that describes its options as a definition list, not as headings** (pandoc: `MANUAL.txt` puts about a
  hundred options under the one heading «General writer options», each as a term line «`--toc-depth=`*NUMBER*» with
  the description under it) — reader `ghdocs-history-deflist` turns every such term into a section. The title holds
  only the names without their values («--toc-depth», «-f, -r, --from, --read»), and the whole term stays as the first
  line of the text: the notation of the values changes between versions, and in the title it would give one option
  several keys. The same reader drops pandoc heading attributes («{.options}») and puts the full dotted name from the
  identifier into the heading («stringify {#pandoc.utils.stringify}» becomes «pandoc.utils.stringify»). `terms: false`
  keeps the second part only: in the Lua reference the terms are function parameters.
- **A smoke query in the user's language must hold no latin word.** `ua_query` «Як перетворити Markdown на PDF» failed
  three checks at once: the word index keeps latin letters, so «Markdown» and «PDF» gave tokens and the search found
  documents where zero was expected.
- **The built site for the newest line, the repository for the older ones** (pdf-python: pikepdf, Camelot, pyHanko and
  five more). A Sphinx site builds its API reference from docstrings, so the docs folder holds only `automodule` stubs
  and the full reference exists only in the built pages: take the newest line with `sphinx-html`, the older lines with
  `ghdocs-history` at their tags, and leave the newest tag out of the second source. The two sources name the same
  page differently («pikepdf-topics-pages» and «pikepdf-docs-topics-pages»): a `slug_rewrite` rule and a `families`
  entry in `config.json` make them one section, otherwise every answer shows the page twice (257 passages collapsed in
  pdf-python).
- **Releases that the author marks as pre-releases give an empty source.** Every GitHub release of pyHanko carries
  `prerelease: true` because the library is still 0.x, and `ghreleases-pattern` skips pre-releases, so the listing
  failed with «no release matches `tag_pattern`». Look at the `prerelease` field before declaring the source; when all
  releases carry it, take the change log from the site instead.
- **A mirror without tags is pinned by commit.** The GitHub mirror of ReportLab stops tagging at 3.5.0. Each later
  version is the last commit of the mirror on the day PyPI published that version (`/commits?until=DATE&per_page=1`),
  and the commit hash stands in `tags` where a tag would.
- **Do not stop or wait for a process with a pattern that your own command line contains.** `pkill -f "engine
  --instance X"` kills the shell that runs it, and `until ! pgrep -f …` never ends, because the pattern is part of
  that shell's command line. Write the pattern with a bracket (`pgrep -f "[e]ngine --instance X"`) or use the PID.
- **A Tailwind UI Protocol site kept in the repository** (docs.uploadthing.com: `<Property name type since>` tags,
  `{{ tag, since }}` after headings, `docsMetadata({ title })`) — `ghdocs-history` with `protocol_mdx: true`: an option
  comes out with its name, type, default and the version it appeared in, a heading as «createUploadthing (function,
  since 5.0)» without code quotes, so `title_match` recognises it as an identifier («as a model» 9 → 10 of 10 on
  `onUploadComplete`). One source per minor from its last tag; when the site moved between frameworks (Nextra
  `docs/src/pages/x.mdx` → App Router `docs/src/app/(docs)/x/page.mdx`), `slug_rewrite` brings both keys to one name.
- **Dozens of tags of one documentation folder** (`payload`: `docs/` at the last tag of 163 minors) — one
  `ghdocs-history` source per major with every minor's tag in `tags`, newest first, not a source per tag: the reader
  fetches a file met in several tags of one source once, so 2956 downloads instead of ~18 000 (five hours at 0.3 s).
  The newest tag goes first — the reader takes the file's address from it.
- **A site that keeps every version as a folder of one commit** (kafka.apache.org on Hugo: `content/en/07` …
  `content/en/44`) — one source per folder with its `version`, all of them in one `families` group; the tree of one
  folder is `trees/SHA:content%2Fen%2F41?recursive=1` (the slashes encoded). Pages that only name generated HTML
  with a shortcode (`include-html` of the configuration tables) get it inserted the way the site template does it,
  or the page is one sentence long. A version folder appears before the release: take it only once the stable tag
  exists.
- **The longest excerpt after the first build** is a cheap check of the reader: sort `index/passages.json` by text
  length. An excerpt of hundreds of thousands of characters means a code block that never closed — in Kafka 2.5 it
  was HTML broken on the site itself (`<code><code></code>` without `<pre>`), and the whole protocol page became one
  excerpt.
- **Code examples the site inserts at build time** (docs.nats.io: `<div class="nats-example" data-type=…>` filled
  from the client repositories by `scripts/fetch-examples.js`) are not in the page source. The server instance takes the
  prose; the examples of the language the family needs go into the client instance, from the folder the build script
  names (`docs-io-nats-examples/` of nats.js). The live `.md` of such a site repeats every example in eight languages —
  that is why the pages come from the repository, not from the site.
- **Documentation in Snooty rST** (MongoDB: the server manual, mongosh, Database Tools, the drivers) — the
  `snooty-history` reader: `.txt` pages, `include`/`literalinclude`/`sharedinclude` (shared snippets from
  `10gen/docs-shared`), tabs in both notations, YAML steps and extracts of the old branches, `{+x+}` constants from
  `snooty.toml` and `conf.py`, substitutions with nested values, object directives as headings. Hunt the leftovers
  with a census of the corpus (`|x|`, `{+x+}`, `:ref:`, raw spans) and fix the reader down to zero; what remains are
  literal blocks, where the markup really is raw.
- **Do not fetch a huge documentation repository over the network**: a bare clone (`git clone --bare`) and the
  `tools/seed_snooty_store.py --instance <domain> --clone owner/repo=path` tool seeds the raw store with every blob by
  its sha under its raw.githubusercontent.com address (a sha → address map next to the store), only the branches and
  folders declared in `sources.json`; only the branch trees go via the API; then `build` offline (32 thousand pages
  in 12 minutes instead of seven hours). A blob identical across 20 branches is stored once.
- **The tarball of a scoped package** (`@types/mongodb`) is served at an address with a literal "/"
  (`/@types/mongodb/-/…`), not `%2F`: both forms must be in `within`, otherwise every version is "no file".
  DefinitelyTyped, `@nestjs/*` and precompiled packages (`@mongodb-js/zstd`) ship no README in the tarball: take
  `index.d.ts` for types (`kind: types`), drop the other README sources.
- **A site built from the code repository's own `docs/`** (docs.ollama.com from `ollama/ollama` `docs/*.mdx`): the
  site source and the history of the folder give the current page twice under different keys (`faq` and `docs-faq`),
  and it takes two of five result slots. `slug_rewrite` `^docs-` → `` and one `families` entry for both sources fold
  them into one slot; identical texts merge into one passage.
- **Code in Go or Python**: the `outline` field of `ghcode-history` as a list of languages (`["go"]`, `["python"]`)
  splits a file into top-level declarations together with the comment above them (in Python also methods of a class,
  `@overload` variants as one section). `outline: true` keeps its old meaning for the instances already verified.
- **A family of three or more instances**: one overnight chain of heavy steps (vectors one after another, smoke and
  quality after each), the timed reports go on while the chain lives. `ua_query` in `checks.json` is pure Cyrillic (a
  Latin word breaks the check), and the version probe is a line (`"9.11"`), not a full version, when there are hundreds
  of lines.
- **A monorepo whose packages tag their own releases** (js-contrib: 3 396 tags of 78 packages on 145 commits;
  Collector: 7 094 module tags on 195): key `tags` by the full SHA of the release commit, so a tree is fetched once per
  commit, and give every package its own sources with only its own releases, labelled with its name
  (`instrumentation-pg-0.55.0`); otherwise a README carries the versions of its neighbours on the commit. A package
  removed from `main` takes its changelog from the commit of its last release.
- **Code and tests across hundreds of releases**: tens of thousands of file revisions, hours over the network one by
  one. `./df <domain> list` fetches the trees through the API, `tools/seed_git_store.py --clone owner/repo=path` puts
  every blob of a bare clone into the raw store under the address the reader will request, and `build` runs without
  network (35 thousand files in seconds; a `--filter=blob:none` clone fetches only the selected blobs).
- **A Hugo front matter kept in an HTML comment** (`<!--- Hugo front matter … --->` at the top of every OpenTelemetry
  specification file since 2023): the `ghdocs-history` field `lead_comment`, otherwise the file name becomes the title,
  and with `passage_context` it goes into every vector. Look at the first line of the written documents before
  `vectors`.
- **Documents that moved to another repository** (semantic conventions: out of the specification into their own
  repository at 1.21, then `database/` → `db/`): derive `slug_rewrite` from document titles, keep only the pairs that
  never coexist in one version, and put both sources into one `families` entry; then the old edition stops taking the
  first places from the new one.
- **Quality.** The second ten of `quality` («as the model»: queries in the documentation's own names, the way the
  prompt tells the model to write them) is the main goal: 10 of 10. Targets grow only by genuine answers. A target
  must be a section with its own text: a document that is only a header is never found as a section. `ua_query` is
  purely Cyrillic: no digits, no Latin.
- **Archive mode**, when the texts should not stay in the folder (licence, size):
  `tar --sort=name -czf <archive>.tar.gz -C instances/<domain> corpus raw` (`--sort=name` puts similar revisions of a
  page next to each other, so gzip compresses a corpus with many revisions about twice as well); unpack it into a
  separate folder and compare with the disk; only then delete the `.txt` files and `raw/`, compress
  `index/passages.json` into `passages.json.gz` and commit the passport and the cache. Keep one current archive per
  instance; unpack it back before an update.
- **Cosmetic reader fixes** that barely change the result wait for the instance's next update rather than a fetch
  of their own.
- **Books and pages** are cited as title, author, publisher, year of the newest edition.
- **The instance report** ends with the commands to raise and register the server: `./df <domain> serve` and
  `claude mcp add …` both for WSL and for Windows — Claude Code keeps separate settings in each.
- **A test suite kept as JSON** (JSON-Schema-Test-Suite: an array of groups «schema + instances marked valid or
  invalid» per file): read as code, a file is cut by length in the middle of a schema. The `json-test-suite` reader
  makes every group a section titled by its description. The same group lives in the folder of every draft; a
  `variant_pattern` on the folder prefix folds the copies into one result slot.
- **One specification in several releases** (JSON Schema draft-03 … 2020-12 from the IETF archive): `ietf-text` with
  `version` per source. Editions -00 and -01 of one release share section keys, and their identical sections merge into
  one excerpt carrying both.
- **A badge inside a heading** (VuePress `### unevaluatedProperties <Badge text="NEW: draft 2019-09" />`) becomes a
  line under the heading, not part of it: otherwise the release that added the badge gives the section a new key, and
  editions stop merging. An indented code fence closes together with its list item, as markdown-it does: one stray
  «```» otherwise turned half a page into code.
- **Help written in XML with includes** (LibreOffice `.xhp`: `<embed href="file#id">`, `<embedvar>`): the page is
  assembled with the includes of the same tag, and its edition is computed from fingerprints of the included elements,
  not of whole files. A collection file of menu paths changes with every release; fingerprinting the file would give a
  new edition to hundreds of unchanged pages. Reader `ghdocs-history-xhp`.
- **A repository whose tree GitHub returns truncated** (`LibreOffice/core`, over a hundred thousand files): take the
  tree folder by folder (`git/trees/<tag>:<folder>?recursive=1`, field `roots`), and locally a partial clone of the
  needed tags only: `git fetch --depth=1 --filter=blob:none origin refs/tags/<tag>:refs/tags/<tag>` — 35 MB of trees
  instead of gigabytes; `tools/seed_git_store.py` fetches only the selected blobs.
- **A reader that reads pages while listing** (includes, editions from fingerprints) is not run through `list`: a store
  seeded from a clone has no validators, and `list` would fetch every page over the network again. The tag trees are
  laid down by `seed_git_store.py --trees`, then `build` without network.
- **An API reference generated from IDL** (UNO, from which api.libreoffice.org is built): the file is split into one
  section per member, the description from the comment next to the declaration; split by length, it tore a method's
  description away from its name.
- **MediaWiki pages** are taken through `?action=render`: templates expanded, no menu and no «edit» links; the field
  `start` cuts the navigation at the top of the content.
- **Man pages in AsciiDoc** (Tesseract `doc/*.asc`: underlined titles, `'FILE'::` definition lists, `....` literal
  blocks, `<<ANCHOR,…>>`): reader `ghdocs-history-asciidoc`. Each definition-list term — an option, a parameter, a
  language code — becomes a subsection, its type and default the first line of text, not part of the heading: as
  bold lines inside a long OPTIONS cut by length, `--oem` was not found at all.
- **A Sphinx site rewritten in MyST Markdown** (OCRmyPDF from 16.0: `:::{note}`, `:::{list-table}`,
  ```` ```{eval-rst} ````, `` {issue}`…` ``): reader `ghdocs-history-myst` together with the field `sphinx` for the `.rst`
  of older tags. A release-notes file that grows with every tag is taken once from the newest tag, and its per-tag
  copies are excluded.
- **`ghdocs-history` with `folders: [""]`** takes only the files at the root even with `recursive`: subfolders
  (`tess3/`, `tess4/`) are named in `folders` one by one. `list` shows it — count the documents per folder.
- **Many tools in one instance** (doc-tools: poppler, ImageMagick, Ghostscript, qpdf, ExifTool and their wrappers):
  every version label carries the tool name (`poppler-26.10.0`, `imagemagick-7.1.1-47`, `ubuntu-24.04`). Otherwise
  `version: "10.0"` mixes Ghostscript 10.0 with qpdf 10.0.
- **A project on GitLab without a GitHub mirror** (poppler on gitlab.freedesktop.org): reader `gitlab-history` —
  the named folders of every tag through the GitLab API by numeric project id, one document per path and blob; a tag
  without the folder yields nothing.
- **A site kept as HTML in the repository** (ImageMagick `www/`, Ghostscript `doc/*.htm`, ExifTool `html/`): reader
  `ghdocs-history-html` with `start`/`end` per site era, `drop` for ads, scripts and SVG icons (their `<title>`
  «Twitter» otherwise became the page title) and `title_strip`. Pages that change once in several releases are taken
  from the last tag of each release line, not from every tag.
- **Changelogs in a dozen formats**: reader `changelog-regex`, the entry heading is a regex in `sources.json` with
  groups `v` and `d`. Man pages in mdoc (`file`) go through `ghdocs-history-roff`; each option of OPTIONS becomes a
  subsection — forty options in one excerpt hid `--mime-type`.
- **A sitemap whose `<loc>` are bare paths** (gvisor.dev, Jekyll without `site.url`:
  `<loc>/blog/2023/06/27/directfs/</loc>`): `sitemap-html` compares `<loc>` with `within` as a string, and not one page
  passes. Reader `sitemap-html-rel` first resolves every `<loc>` against the sitemap address and keeps the trailing
  slash — the bare host without it is not recognised as a page of the site.
- **Markup a verified shared reader does not know** (Jekyll `[TOC]` and Liquid tags in gVisor `g3doc`, Hugo TOML front
  matter `+++` in the archived gvisor-website): a thin module calls `ghdocs_history` through a context wrapper whose
  `text()` cleans every `.md` page before parsing (`ghdocs-history-jekyll`, `ghdocs-history-toml`). A new field in the
  shared reader would risk drift in every instance already built on it; with the wrapper their corpora stay the same
  byte for byte.
- **`site` only for files the site still serves**: the `ghdocs-history` field `site` names the files of the newest tag
  one by one instead of catching everything with `g3doc/(.*)\.md`. A page that moved or vanished
  (`g3doc/checkpoint_restore.md` of 2019) and a file the site never showed (proposals, example READMEs) then cite their
  GitHub blob at their own tag, not a dead site address.
- **Go package reference from pkg.go.dev** (gVisor netstack, `gvisor.dev/gvisor/pkg/tcpip`): reader `pkgsite` takes
  the root package page and every subpackage of its «Directories» table; one document per package with Overview,
  Constants, Variables, Functions and Types, each declaration as a Go code block, methods as subsections. Subpackage
  links carry `@<version>` in the path — strip it, so one `within` prefix covers them all and the links do not age
  every day. pkg.go.dev slows frequent clients down with 429: the reader keeps its own pause (field `pause`, 1.5 s by
  default), while the instance's `pause_sec` for GitHub stays 0. A module without tags shows a pseudo-version
  (`0.0.0-<time>-<commit>`): its documents carry no release version, and the prompt must say «search them without a
  version».
- **The package manager's own description from an APT repository** (gVisor `runsc`): reader `apt-packages` reads the
  `Packages` index of each architecture (`dists/<suite>/<component>/binary-<arch>/Packages`) — one document per
  package with the control fields of every architecture and the long description. Such a repository usually keeps only
  the latest version, so the source answers «what does `apt-get install` put on the machine today» (number, size,
  checksums), not the history; the history comes from the tags.
- **A reference whose API entries are Sphinx directives of the Python domain** (CPython `Doc/`: `.. function:: dumps(…)`
  under `.. module:: json`): without a heading per entry the page stays a few long sections, and the name `json.dumps`
  appears nowhere in the text. The field `python_domain` of `ghdocs-history` gives each function, class and method a
  heading with its full name and the signature as code below it. Without it, a query that names a function returns the
  long introduction of the page instead of that function. The same field reads the header of a PEP and the release
  files of `Misc/NEWS.d`.
- **A release log that lies in many later tags** (the file `Misc/NEWS.d/3.7.0.rst` is also in the tags of 3.8–3.15): the
  field `path_version` takes the version from the file name. Without it, the log of 3.7.0 would count as a document of
  3.15.
- **Downloading faster in blocks:** run one `refresh` process per independent source; the files land in the one
  `corpus/` folder, and `manifest` then joins them. Do not split one `ghdocs-history` source by tags: the same file text
  in several tags would become several documents. Python took 55 minutes in four blocks and would have taken about two
  hours in one process.
- **A Sphinx site that publishes every version in a folder of its own** (docs.nvidia.com:
  `…/container-toolkit/1.20.1/`, `…/1.6.0/`): the version list (`versions1.json`) names only the newest few — probe
  the folders by the repository's tag numbers (`index.html` answers 200 or 404). Reader `sphinx-html`: one source with
  `url` holding `{version}` and a `versions` list; the pages of a version are a crawl of `.html` links from its start
  page inside its folder, since page sets differ between years. It drops the heading anchors (`#`, or a font icon
  U+F0C1 in the old theme), takes the code language from the wrapper class (`highlight-console`), labels the tabs
  (sphinx-tabs keeps their names in `<button>`, which HTML parsing drops), keeps table rows on one line and cuts the
  `toctree`. Identical text of a page in several versions becomes one document carrying all of them.
- **One `sphinx-html` source of many versions fetched in blocks** (scikit-learn.org: twenty folders 0.15–1.9, about
  18 thousand pages): splitting it into several sources for good would make an unchanged page of twenty versions twenty
  documents. Instead declare temporary sources with a part of the `versions` each, run one detached `list <id>` per
  block (the reader reads every page while listing, so `list` fills the raw store and writes nothing to the corpus), put
  the single source back and run `build <id>` without network. Twenty versions took 70 minutes in four blocks. A page
  without `<h1>` stops the listing; on scikit-learn these are redirect stubs (`documentation.html` → `index.html`) and
  the old theme's guide contents (`user_guide.html` 0.16), and `skip_untitled: true` makes them no document while
  their links still join the crawl. Exclude app folders such as JupyterLite `lite/` with `exclude`. Blocks suit a site
  without a request limit (scikit-learn.org on GitHub Pages took four). Read the Docs counts requests over a window:
  three processes at one second ran clean for 11 minutes, six drew «429» within minutes, and after that even two did;
  one process at one second then went on for an hour with no refusal (optuna). On Read the Docs keep one process, and
  check that a version's start page answers 200 before declaring it: a version listed as active may have no build
  (Optuna v3.1.1 and v3.0.6 answer 404). The `htmlzip` that Read the Docs offers is the `singlehtml` build, one page
  for the whole version, so it does not replace the crawl.
- **A numpydoc API reference in the new Sphinx theme** (statsmodels.org 0.10–0.15): the type of a parameter sits in its
  own `<span class="classifier">` right after the name, with no separator, so text extraction glues them into one word
  («seasonal_orderiterable») and a search for the parameter name misses the page. The `sphinx-html` field
  `param_types: true` puts « : » between them, as the old theme does. When a slow site limits the speed by its response
  time rather than by the pause, one block per version is faster than a few large blocks: nine versions of
  statsmodels.org took about two hours in nine blocks, where four blocks were heading for ten.
- **A PDF book without bookmarks whose contents page names its chapters** (LumiTraders, ICT 2022 Mentorship, 407 pages):
  `pdf-outline` cuts such a book into `chunk_pages` slices titled «pp. N–M», and the title says nothing about the content.
  The field `page_titles`, an object «PDF page (from 1) → chapter title», starts a document at every named page that runs
  to the next named one; pages before the first name are not taken. Take the numbers from the book's contents and add the
  offset of the front pages (there: PDF page = book page + 3), and check a few chapters by their first lines.
- **A changelog that lists a release's changes under its release candidates** (NVIDIA: «## v1.19.0» says only «Promote
  v1.19.0-rc.7 to v1.19.0»; the changes sit under «## v1.19.0-rc.1» … «-rc.7»): `skip` for `-rc` would leave one line
  per release, and documents labelled «1.19.0-rc.3» are not found by the filter «1.19.0». Reader
  `changelog-prerelease` makes one document per stable release with its candidates as sections; take the file once,
  from the newest tag.
- **An APT repository that keeps every version** (nvidia.github.io/libnvidia-container: 28 versions per package,
  oldest first): `apt-packages` takes the title from the first stanza and would name the oldest version as what
  `apt-get install` puts on the machine. Reader `apt-packages-versions`: the newest by number, a «Versions» section
  with the dependencies of each, labels without the Debian revision (`1.20.1-1` → `1.20.1`) and a `packages` filter.
- **One file — one source.** Command code across every tag and the full code of the newest tag overlap in that tag:
  exclude from the newest-tag source what the all-tags source already takes (`^cmd/.+(?<!_test)\.go$`), or the same
  file becomes two documents under two keys and takes two result slots. Likewise a Go module with no package at its
  root on pkg.go.dev: the `pkgsite` root is a real package (`pkg/nvcdi`), the other public packages go into `pages`.
- **Count the excerpts per source before `vectors`.** An API reference that expands every nested type on every
  endpoint page (platform.claude.com: `messages/create` is 140 KB, and the Python and TypeScript editions repeat it
  in their own syntax) made two thirds of 92 thousand excerpts; at about five excerpts a second that is five hours of
  vectors. The cache `index/passages.json` exists before the first point is computed: group it by source, give the
  user the hours, agree the scope, then start. Pages missing from `llms.txt` and `sitemap.xml` but listed on an index
  page in markdown (nested items, links from the site root) come through the reader `md-index`.
- **Jupyter notebooks** (claude-cookbooks): reader `ghdocs-history-ipynb` — markdown cells as they are, code as blocks
  in the notebook's language, of the output only text, cut to `output_chars`; images and HTML of the output are
  dropped (22 MB of notebooks gave 2.6 MB of text). `extensions` must include `.ipynb`.
- **A repository that changed its tag scheme** (TypeScript SDK `v0.12.3` → `sdk-v0.12.4`, C# SDK `v11.0.0` →
  `Anthropic-v12.0.0`): group the tags by the part before the number before declaring, or the first versions drop out.
  In a monorepo a bare prefix `v` in `ghreleases-stable` also catches `vertex-sdk-v…`: take `v0.` with
  `version_prefix` `typescript-0.`.
- **Two traps of repository readers.** `exclude: ["/"]` drops every path with a folder, a file named in `files` from a
  subfolder (`packages/aws-sdk/README.md`) included — exclude the default `^docs/` instead. `ghexamples` takes only
  projects with `package.json`; examples kept as single files go through `ghcode-history` or `ghcode-history-ts` with
  `include: ["^examples/…"]`.
- **A site that shows code in the language the reader picked** (docs.stripe.com: the markdown twin of a page gives one
  language per `?lang=`): one document per page — the text once, under each section the code of the other languages
  with a label (reader `stripe-md`). A document per language would repeat the page text seven times in the index and
  in vectors. Even so the code made the site 61% of 114 thousand excerpts, and such pages vectorise at about five
  excerpts a second against nine for an API reference: estimate the hours by the rate of each kind of source, not by
  one average.
- **A page that is only a list of variants** ("This article has multiple variants": Checkout or Elements, iOS or
  Android): replace it with the variants, each a document named with its label (`variants: true`). The sitemap may
  list a page twice, plainly and with `.md`: normalise the address before removing duplicates. A page that fails while
  the list is being built must fail only its own document — one 404 cost a whole 26-minute listing.
- **Thousands of tags, a few known files** (Stripe SDKs: over six thousand stable tags against an API quota of five
  thousand calls an hour; GitHub truncates the trees of stripe-ios and stripe-java): read the files straight from
  raw.githubusercontent.com, which spends no API quota — reader `ghraw-history`. Where an SDK has hundreds of minor
  lines, take the last tag of each line.
- **The phrases `smoke` looks for in the prompts** (`description_phrases`) are matched literally, line breaks
  included: when rewrapping `prompts/search.txt` keep each of them on one line ("point by point" split by a wrap
  failed `smoke`).
- **A documentation site that DocFX builds from a public repository** (learn.microsoft.com: AspNetCore.Docs,
  AspNetDocs): read the source, not the site. The site renders pages with JavaScript and serves only the newest
  editions, while the repository holds every edition behind monikers (`monikerRange`, `:::moniker range`), with
  includes and code snippets, some from neighbouring repositories (`~/../AspNetCore.Docs.Samples`) — reader `docfx`.
  Editions the source no longer carries come from the last commit that still had their monikers (ASP.NET Core 1.0–2.2
  and 3.0). Drop HTML comments before expanding includes: an include that names itself inside a comment recursed.
- **An API reference from the packages themselves** (.NET): a NuGet package carries XML documentation next to the
  assembly — the text learn.microsoft.com/dotnet/api is generated from — and the package of each release describes
  exactly that release: reader `nuget-xmldoc`, `ref/` before `lib/`. Count the types first: internal namespaces and
  resource classes (`.Internal`, `CoreStrings`) gave some ten thousand excerpts with no content (`exclude_types`); a
  package without XML gives nothing and leaves `sources.json`.
- **Products that number themselves** (classic ASP.NET: MVC 5.2, Web API 5.3, SignalR 2.4, Katana 4.2 in one instance
  with ASP.NET Core 10.0): the version carries the product as a prefix (`mvc-5.2`; `version_prefixes` in
  `nuget-package`), and packages with their own numbering (OData, SystemWebAdapters) stay out of the per-line sources,
  or OData 8.x lands in ASP.NET Core 8.0. A repository file without front matter takes its title from its first
  heading (`title_from: "heading"` in `ghdocs`); vendored code (googletest under `src/`) is cut with `exclude`.
  Guides of old releases kept in `older-versions*` folders beside the new ones get their lines by path
  (`path_versions` in `docfx`): otherwise the SignalR 1.x guide outranks its 2.x twin, and a search with a version
  finds neither.
- **DocFX monikers without a version number** (learn.microsoft.com/sql: `sql-server-ver16`, `sql-server-linux-ver15`,
  `azuresqldb-current`, `fabric`): the order of a product's versions cannot be read from the name, so the `docfx`
  field `monikers` gives it as lists, one per product, as `learn.microsoft.com/api/familyTrees/bymoniker/<moniker>`
  shows them; `moniker` may be a list (an edition "SQL Server 2022" is what the site shows for both
  `sql-server-ver16` and `sql-server-linux-ver16`). The monikers of a page are its own `monikerRange`, else the
  last matching glob of `build.fileMetadata.monikerRange` in `docfx.json`, else the group's `moniker_range`, minus
  `exclude_monikers`; the page header wins over the folder glob. Check the rule against the site before the fetch:
  every page carries `<meta name="monikers">` (64 random pages, 64 matches).
- **A version the site has dropped** (SQL Server 2016 after its end of support): in a partial clone
  (`--filter=blob:none --shallow-since=…`) count the files whose moniker expressions name it on the first-parent
  commits of the publishing branch; the count stays flat and then falls with a «Retire … monikers» PR. The edition
  comes from the last commit before that PR, with `link: "github"`.
- **Product editions of the same pages** (Azure SQL Database, Managed Instance, Synapse, Fabric): measure first.
  Each edition was thousands of documents, but only about a hundred pages differ in text; identical sections of one
  `families` entry merge, so 85 thousand documents of ten editions gave about 120 thousand distinct excerpts. Count
  the distinct excerpts with a streaming script before `vectors` — documents say little about the hours.
- **A huge DocFX repository from a clone**: `tools/seed_git_store.py` seeds the text blobs of the commit, the tree in
  API form and the files of the dependent repositories the pages reference as `~/../<folder>/…` (shallow partial
  clones fetched by commit SHA, `git fetch --depth=1 --filter=blob:none origin <sha>`); then `build` writes 86
  thousand documents in minutes. Pin the dependent repositories (`repos`) to commits; private ones
  (`reusable-content`) stay out, and their includes drop.
- **A repository whose full tree GitHub truncates** (SupportArticles-docs): the tree of one folder,
  `git/trees/<commit>:support/sql?recursive=1`; `docfx` completes the paths back to the root.
- **YAML pages**: take `YamlMime:FAQ` (questions as sections; a section named «Ignored» has no heading on the site),
  leave Landing, Hub, toc and pivot lists — they are only links (`yaml_pages: true`).
- **Previews with ordinary tags** (mssql-jdbc publishes previews as `v13.5.1`, flagged only on GitHub): `ghreleases`
  field `stable: true`. In a changelog, let the version group of `changelog-regex` capture the word «Preview» and
  `skip` it, so a preview entry does not glue onto the stable entry above it.
- **Build variants inside a Maven version** (`13.6.1.jre8`, `13.6.1.jre11`): `pkg-registry` field `variant`, or every
  version counts as a pre-release.
- **Container image tags** (`mcr.microsoft.com/v2/<image>/tags/list`): reader `registry-tags` — a document per line
  (the SQL Server year) with CU, GDR and OS variants sorted by number, not alphabetically (`CU10` before `CU2`).
- **Vectors: the order of the batch decides the hours.** The model pads every batch of 32 excerpts to its longest
  one; in sql-docs nearly every run of 32 consecutive excerpts held one of 300–512 tokens, and with the same mean
  length as aspnetcore (155 tokens against 139) vectors went at 4.7 excerpts a second instead of 13. `server/setup`
  now computes them shortest first (×2.3 on the CPU, the same vectors to the bit). With an NVIDIA card,
  `fastembed-gpu` and `onnxruntime-gpu[cuda,cudnn]` in the instance's own venv make `common/embed.py` use CUDA
  (~500–800 excerpts a second on an RTX 2070 in WSL, cosine with CPU vectors ≥ 0.99999); venvs with the plain
  `onnxruntime` never take that branch.
- **A crawl of thousands of pages** (`learn-archive`): one page that redirects outside the whitelist must fail
  alone, not the whole listing (archive 2014 died after a thousand pages). The field `workers` fetches a wave of N
  queued pages at once and parses them in order, so the listing is byte-identical; `trust_store` (a day) replays the
  responses already in the raw store without a request after a restart — remove it afterwards, or updates never see
  the site again.
- **A DocFX docset without monikers** (learn.microsoft.com/ef: dotnet/EntityFramework.Docs): the site shows one
  edition, so versions are snapshots of the repository — the last `main` commit a week after `x.y.0` reached NuGet
  (that week the docs are finished for the release), linked to the commit's files on GitHub. A site that lived in
  another format before DocFX (Sphinx until 31.10.2016) takes its first edition from the first commit in the new
  format. Pages of the next major's previews are excluded from every snapshot: the week-after snapshot of the latest
  release may already carry them.
- **C# code of many lines**: `outline: ["csharp"]` in `ghcode-history` — a member with its `///` and attributes is a
  section, so an unchanged method of neighbouring lines is one excerpt. Count after the split: the code and tests of
  efcore across fourteen lines are 224 thousand excerpts (two thirds of the instance) and the server holds 5.6 GB; on
  the GPU the vectors took 11 minutes.
- **NuGet versions with build metadata** (`9.0.15+MySQL9.7.0`): such a package is missing from the semver1
  registration altogether (404) — field `registration: "gz-semver2"` of `nuget-package`.
- **Providers from an official list** are taken from every revision of the list page (the file's history in a bare
  clone), and before declaring `nuget-xmldoc` check that the package of each line carries XML: of 62 provider packages
  18 had it, and only they got an API reference.
- **Release tags carrying a product name or a capital «V»** (`Google.Cloud.EntityFrameworkCore.Spanner-4.1.1`,
  `EFCore-13.0.0.0`, `ef-v0.5.0`, `V4.1.0.0`) are not parsed by `ghreleases` — the version comes out empty; take them
  with `ghreleases-stable` and `tag_prefix`.
- **`ghdocs` strips the first folder of a path**: a sample's `Sample/README.md` and the root `README.md` both get the
  name «readme», and one document overwrites the other — such folders go into separate sources.
- **A MkDocs site that inserts its samples from the tests** (dotnet.testcontainers.org:
  `--8<-- "tests/…/PostgreSqlContainerTest.cs:UsePostgreSqlContainer"`, pymdownx.snippets with
  `dedent_subsections: true`): the sample is only the lines between `// # --8<-- [start:Name]` and `[end:Name]`, the path is relative to the
  repository root. Fields `snippet_sections: true` and `snippets: "."` of `site-history` take the named section
  without its common indent and drop the marker lines; without them such a line looks for a file named «…cs:Name» and
  the sample silently disappears. Declare the test folder in `assets`, and after the fetch grep the corpus for
  leftover `--8<--`. The field `site` (as in `ghdocs-history`) lists the pages of the newest tag by name, so pages
  that were removed cite their file on GitHub.
- **C# with a two-space indent** (Testcontainers: block namespace, type at 2, members at 4; the tests at 4): the rule
  «type plus four» of `outline: ["csharp"]` left a 28-thousand-character builder class as one section.
  `outline_indent: "auto"` takes the members' indent from the first line of the type body. After the split, count the
  headings of the largest class of each repository.
- **A NuGet id that changed owners** (`Testcontainers` 0.0.1–0.0.2.107 of 2018–2019 belong to another author, «Package
  Description», no README, no XML; the library got the id with 2.0.0): before declaring a package, look at
  `authors`, `projectUrl` and the description of its oldest versions in the registration. The field `since` of
  `nuget-package` («package → oldest version taken») cuts them off, otherwise they become a «0.0» line of the product.
- **The API reference of a library Microsoft does not host**: `nuget-xmldoc` links every type to
  learn.microsoft.com/dotnet/api, which knows only Microsoft's packages — `link: "nuget"` links it to the nuget.org
  page of the package version it came from.
- **A page renamed more than once** (`examples/compose.md` → `examples/dind.md` → `dind/index.md`): git sees each step
  between neighbouring tags (`git diff -M --stat <tag> <next> -- docs`, `git log --diff-filter=R --summary`); every
  predecessor gets its own `slug_rewrite` rule to the newest name. A page with the old name and different content
  (`api/compose.md` of 4.15, ComposeBuilder) stays apart.
- **Size before the build.** A passport line costs about 600 bytes, a passage of the gzipped cache 120–200, and GitHub
  refuses files from 100 MiB. Count the pages of every snapshot and the types of every package before writing readers
  (dotnet: 274 thousand documents, a 156 MB passport, 562 thousand passages). When it does not fit, the corpus, the
  cache and the raw store stay local (`corpus/` and `index/` in the instance `.gitignore`, as in `patterns`), with an
  archive outside WSL checked file by file.
- **A DocFX repository with docfx.json at the root** (dotnet/docs): `~/` means the repository root — field
  `tilde_root: ""` of `docfx`; `:::code … id="Assignment":::` points at `// <SnippetAssignment>` —
  `snippet_prefix: "Snippet"`. Before the full build read `.openpublishing.publish.config.json` of every snapshot:
  until 2020 the samples lived in the dependent repository dotnet/samples, and the code of those snapshots vanishes
  silently.
- **The site's API reference from ECMA XML** (dotnet/dotnet-api-docs): reader `ecma-xml`, one document per type with
  the same document name and member headings as `nuget-xmldoc`, so the site reference and the XML of the packages fold
  into one `families` record. `xml/FrameworksIndex` (tens of megabytes) is read with expressions over bytes, not as a
  tree; `skip_monikers` drops preview-only types and members; only C# examples are inserted.
- **Thousands of NuGet packages** (Microsoft.Extensions.*, 1,754 package lines): download them in parallel straight
  into the raw store (`rawstore.put`), noting which carry XML, declare only those and run `build` without network —
  2.5 minutes instead of an hour of `refresh` pauses.
- **Facts of a release line in release metadata** (support phase, end of support) belong to the line document only:
  repeated in each of 285 release documents they took every result for «end of support».
- **Two numberings in one instance** (.NET 8.0 and C# 8): the language carries `csharp-` (`csharp-7` for an edition
  of the standard, `csharp-12.0` for feature specifications). `ghdocs` takes `…/git/trees/TAG:FOLDER` for repositories
  whose full tree GitHub truncates (dotnet/runtime, dotnet/roslyn) and encodes spaces and `#` in file names.
- **Code samples of a DocFX site's dependent repositories** (dotnet/docs until 2020: dotnet/samples laid next to the
  repository as `samples/`): take each snapshot's `.openpublishing.publish.config.json`, point the folder at the
  repository's last commit before the snapshot day through `repos` of `docfx` (a dependent repository that itself kept
  everything in a subfolder gets it as a suffix: `dotnet/samples/<sha>/samples`) and seed only the files the pages
  reference, from a blobless clone. Paths with spaces need `quote_paths: true`: the seeded store keys are encoded, and
  without the field 870 ADO.NET samples per snapshot fell out.
- **`slug_rewrite` from a DocFX site's redirection files** (`.openpublishing.redirection.*.json` of every snapshot plus
  git renames between snapshots): follow the chain to a page alive on the newest branch and keep a pair only when the
  two pages never stand in one snapshot and share a title or the end of the path — about a third of the redirections
  lead to a general section page and are dropped. 1,880 anchored rules add two minutes to the passage cache build.
- **Measure before changing a reader**: one process with the index loaded (`server.quality` with
  `profile.MAX_PER_DOC`/`FUSION_DEPTH` patched, or a filter wrapped around `spec_mcp._dedup` for dropping a kind of
  section) measures every variant in minutes; only what wins goes into the reader or `config.json`.
- **A Docusaurus site that kept every version in its own folder and later deleted the old ones**
  (playwright.dev: `dotnet/versioned_docs/version-1.12` … `version-1.23`, then only `version-stable`): take each
  folder from the repository history in its last edition — the parent of the commit that deleted it, or the commit of
  its last change when that parent is already taken by another version — and write `{version}` in `folders`, so each
  commit gives only its own version's folder, not every version lying next to it. A `slug_rewrite` from
  `version-1-X-` to `version-stable-` and one family in `families` merge the editions of a page. For the
  `version-stable` era the snapshot of a line is its last «roll to 1.X» commit.
- **The same example in tabs for several variants** (NUnit / MSTest / xUnit, npm / yarn / pnpm): `docusaurus_tabs: true`
  puts the tab's label before its content; without it the text holds several identical code blocks with nothing to say
  which is which.
- **Documentation of .NET repositories built with Jekyll, kramdown and mdsnippets** (xunit.net, fluentassertions.com,
  nsubstitute.github.io, Shouldly): kramdown attribute lists `{: .issue-link }`, heading anchors `{ #id }`, Liquid
  tags `{% examplecode csharp %}` with a hidden `{% requiredcode %}` scaffold, «snippet source | anchor» lines under
  mdsnippets inserts — reader `ghdocs-history-kramdown`. The `jekyll_data` field expands
  `{% include … examples=site.data.… %}` inserts whose data lives in YAML (the FluentAssertions tips — over a hundred
  «before — better» pairs); a data file the tag does not have yet renders nothing in Jekyll, and the insert vanishes
  instead of failing the page. Before downloading, take a census of the markup on the newest tag's pages
  (`git grep -o` over a full bare clone).
- **A DocFX site outside learn.microsoft.com** (docs.nunit.org, bunit.dev): the same `docfx` reader; a site with tags
  is one source per last tag of every minor line in one family, seeded from a clone (`seed_git_store.py`). A page with
  only `uid` in its front matter takes its title from the first «# …» (`title_from: "heading"`), and redirect pages
  (`redirect_url:` in the front matter) are excluded up front — each one fails as «body too short».
- **C# indented with tabs** (xUnit.net, bUnit): `outline_tabs: true` in `ghcode-history`, otherwise a class stays one
  section. Check the indentation on a few files of every repository: `git show <tag>:<file> | sed 's/\t/→/g'`.
- **A blobless clone is for trees only.** `git grep` and `git ls-tree -l` in a `--filter=blob:none` clone fetch every
  blob with its own request and hang for minutes: the file sizes of a tag come from the tree through the API
  (`gh api repos/…/git/trees/<tag>?recursive=1`), a markup census from a full bare clone (tens of megabytes, a
  minute).
- **A site without tags in an instance with a version filter** (xunit.net, docs.nunit.org): the pages carry the
  product versions of the build day, and a filter for an older line (`nunit-3.13`) hides them. The prompt tells the
  model to search twice: with the version (API reference, packages, notes, code) and without it (the guides).
- **A release entry still under «Unreleased» on the release's own tag** (the FluentAssertions releases page at
  8.11.0): the versions the page does not name come from `ghreleases` with a `skip` that negates the list of missing
  ones (`^(?!(8\.11\.0|…)$)`); the rest of the GitHub releases would repeat the page.
- **A package that embeds generated wrappers of another library** (bunit.web: 12 thousand `Bunit.Web.AngleSharp`
  members over the AngleSharp DOM) and compiled-in polyfills and annotations (`System.*`, `Microsoft.CodeAnalysis.*`,
  `JetBrains.Annotations` — 81 types in every Shouldly line): count members by namespace before declaring and cut them
  off with `exclude_types`.
- **TypeScript with a four-space indent and no semicolons** (TypeORM: Prettier `semi: false`): `ghcode-history-ts`
  takes class members at two spaces and tells an overload signature from a method by its «;», so the whole
  EntityManager stayed one section, and every overload (`export function Column(): PropertyDecorator`) would become a
  section of its own. `indent: 4` and `join_same: true` split members at four spaces and fold neighbouring sections
  with the same heading into one. Count the headings of the largest class after the split.
- **A Docusaurus component of the site's own around tabs** (`<DatabaseTabs>` with `<DatabaseTab value="postgres">`,
  labels in `src/constants`): `docusaurus_tabs` knows only `<Tabs>`/`<TabItem>`, and the database names vanish. An
  MDX import spread over several lines (`import {` … `} from "@site/…"`) left its tail as the first line of the text,
  so the page title became a section and the file name the title — look at the first lines of the written documents.
  Flat pages that open with a list of links to their own anchors (a table of contents) gave every document an intro
  made of section names; drop it. Reader `ghdocs-history-typeorm` (`custom_tabs`, `drop_toc`).
- **Code and tests outweigh the documentation** (TypeORM: 94 % of 55 thousand excerpts): a query made of identifiers
  alone (`@Column nullable default`, `leftJoinAndSelect`) returns test entities and source files. The prompt tells the
  model to put the topic words of the page next to the names («Column options», «joining relations») and to search
  code by class and method: «as the model» went from 7 to 10 of 10, `max_per_doc` changed nothing.
- **A package README rewritten by the build only cosmetically** (TypeORM swaps ```` ```typescript ```` for
  ```` ```javascript ````): take the README from the publishing commit (`gitHead`) or the tag with `npm-readme`, and
  the tarball (2–3 MB each, 300 MB for 115 versions) only for versions with neither; one `slug_rewrite` rule gives
  both sources one key.
- **Library tests take the results of queries by API names** (dotnet-testing: tests repeat API names in method names
  and code dozens of times; for «xUnit1001 Fact methods cannot have parameters» three tests stood ahead of the rule
  page): the search field `demote` (`{"pattern": a regex over the test documents' names, "places": N}`) moves such
  sections N places down in the list of each search method. The number comes from a one-process measurement (here 5:
  own words 7 → 8, «as the model» 10 of 10, smoke green). `max_per_doc` is powerless here: every test is a separate
  document.
- **Switching from CPU to GPU in the middle of `vectors`**: stop only that process, replace `fastembed` and
  `onnxruntime` with `fastembed-gpu` and `onnxruntime-gpu[cuda,cudnn]` in the instance venv and start `vectors` again
  — it sees the points already computed as unchanged (here 76,800 of 153,060) and computes the rest; CPU and GPU
  numbers agree. Do not delete the collection.
- **Updating an archived instance** (dotnet-testing, second round: +119 sources): unpack the archive back into the
  instance folder and check the counts, add the sources, `refresh` only the new ones
  (`./df <instance> refresh <id…>`), build the API reference from packages fetched beforehand into the raw store with
  `build`, then `manifest`, the shared-key scan, `vectors` (it removes surplus points itself), `smoke`, `quality` and
  a comparison with the first round's numbers. The new archive gets a new name (`…-b.tar.gz`), is extracted separately
  and checked against the disk (`diff -r`); only then are the texts, `raw/` and the old archive deleted.
- **A release entry and a changelog entry of one tag share a name when the tag has no «v»** (`1.0.0`: `ghreleases`
  names the document after the tag, `changelog-regex` after the version): the shared-key scan found it on two
  libraries, and the fix cost a re-fetch of 171 documents. Release names with a `name_prefix` such as
  `<library>-release` do not collide with the changelog's.
- **Tags of one repository in different spellings** («V6.3.1», «v6.2.0», «5.1.0»): `ghreleases` does not parse a
  capital «V», so two sources — `ghreleases-stable` with `tag_prefix: "V"` and `ghreleases` with `skip: "^V"`; for
  documentation from tags one source is enough, because `tags` is «real tag → version label».
- **A package that changed its name** (AngleSharp.Scripting.JavaScript before 0.12 → AngleSharp.Js): tags, changelog
  and releases of one repository go in two sources with different version labels, cutting off the other's versions
  with a `skip` expression; the NuGet package of each name is its own source.
- **An analyzer rule page identical on the site and in the repository** (NUnit.Analyzers: docs.nunit.org and
  `documentation/` of the tags): the repository gets its own `name_prefix` (otherwise its README collides with the
  NuGet package README), `slug_rewrite` maps the rule pages' keys to the site's, and one family in `families` puts the
  section in the results once.

- **A release whose tag is one of many builds** (NuGet.Client: tags `7.9.0.83`, `6.14.3.1` are four-part build
  numbers, and the highest one is not always the release: of 56 versions checked, 11 differed): the commit of a release
  is the `repository commit` attribute in the nuspec of the NuGet package published for it
  (`v3-flatcontainer/<id>/<version>/<id>.nuspec`), and it becomes the key in `tags`. For two versions (5.7.2, 6.0.2) the
  commit from the nuspec is missing from the public repository (the API answers 422), for 4.x–5.10 the nuspec has none at
  all — take the build tag there; check every commit with `gh api repos/…/commits/<sha>` before `list`.
- **Root README files of different repositories in one instance** (NuGetGallery, `mcp/` of NuGet/Home): `ghdocs` names
  each one `readme`, and the intros of several READMEs share a section key — the shared-key scan before `vectors` found
  two. `ghdocs` has no `name_prefix`: the same file through `ghdocs-history` with `tags: {"<sha>": ""}` (no version),
  `files` and `name_prefix` gets its own key; for a file from a subfolder `exclude` is `^docs/`, not `/`.
- **An API reference behind dozens of tests of one class** (`FrameworkReducer.GetNearest`: the reference section is 33rd
  both by words and by meaning, ahead of it are over thirty methods of one test class): `demote` does nothing — it
  reorders only inside the list of depth `k`×6 = 30. A larger `fusion_depth` (40) lets the page into the list, and
  `max_per_doc: 3` stops one test file taking all the places: «as the model» 8 → 10 of 10 (`demote` 5–20 changed
  nothing, 30 helped only with depth from 40). Measure with one process that substitutes `profile.DEMOTE_PLACES`,
  `FUSION_DEPTH` and `MAX_PER_DOC`.
- **Packages whose XML is missing on part of the lines** (NuGet.* 6.5–6.11 and NuGet.VisualStudio 17.5–17.11 shipped
  without XML documentation, 6.12 brought it back): before declaring `nuget-xmldoc`, download the latest version of every
  minor line and note which carry XML (761 package × line pairs — a few minutes on five threads); the prompt names the
  lines that exist and tells the model to answer about a type of the missing ones from the nearest present line.
  Resource tables (`Strings`, `Resources`, `NuGetResources`, `AnalysisResources`, `SR`: 395 documents, the largest) go to
  `exclude_types`; documents that `build` no longer writes stay in `corpus/` as orphans — move them out, do not delete.
- **A `quality` target must exist in the newest edition of the page**: `VersionRange.Satisfies` has XML only in the
  1.0.7 edition (`SimpleVersion`), the members of later lines have no comments and did not become documents — the
  target was picked from the cache listing without looking at `versions`, and nothing in the current API could find it.
  Check the `p.versions` of every target; take a member present in the newest line (`Parse`).
- **All packages of an owner on nuget.org**:
  `https://azuresearch-usnc.nuget.org/query?q=owner:<name>&take=100&prerelease=false` (52 of 54 hits were ours; two
  from other products, `PoliteCaptcha` and `NuGet.Services.Build`, are dropped by `authors`); packages with only
  prereleases show only with `prerelease=true` and give `nuget-package` nothing. Products with their own numbering
  (NuGet.VisualStudio 17.x is the number of Visual Studio, NuGet.Mcp.Server 1.x, NuGet.Server 3.x) get a mark through
  `version_prefixes`, otherwise «1.4» is both the MCP server and NuGet 1.4.
- **When an update moves the tag of code and tests in a major line that is already taken** (e.g. 2.11.3 → 2.12.5): the
  revisions of files that exist only on the old tag become orphans. Move them to a scratchpad folder before `manifest`
  (never delete them); they do not go into the new archive and can be restored from the old tag on GitHub.
- **A README whose headings are HTML tags** (csrf-csrf: `<h2 id="configuration">Configuration</h2>`,
  `<h3>getSecret</h3>`): the markdown reader sees no headings and keeps the whole README as one unnamed section — 15
  parts with an empty `section`, so neither `quality` targets nor search can name a section. Spot it in the cache
  listing (passages of the README with `section` empty) or with `grep -c '<h[2-6]' README.md`. `html_headings: true` in
  `npm-tarball-files` and `ghdocs-history` turns a one-line `<hN …>Title</hN>` into a markdown heading of the same
  level; a multi-line header (`<h1>` with a logo) stays as it is. Without the field the readers behave as before.
- **A site behind a bot check that still serves markdown twins** (contentful.com: llms.txt, sitemap.xml and HTML answer
  429 "This request requires a challenge", `/developers/docs/<page>.md` passes): there is no page list anywhere but
  the links inside the twins. The `mdcrawl` reader walks them within `within`, starting from `pages` — seed it with a
  trial crawl and the Wayback CDX listing (`web.archive.org/cdx/search/cdx?url=<prefix>&matchType=prefix`), the
  archive only gives addresses, the text still comes from the live site. Watch for two traps: a `200` stub "Page Not
  Found" (field `not_found`) and the same text under several addresses (the site resolves a subsection address as
  the parent page) — the reader keeps one document under the address that matches the page title.
- **A docs repository without version tags, and no registry history to date it** (denoland/docs; npm `deno` has only
  2.x, so `ghsite-dated` cannot work): give `ghdocs-history` and `ghcode-history-ts` commit SHAs as the `tags` keys —
  the trees API takes a commit as well as a tag. For each minor take the last commit of main before the `.0` release
  of the next minor (dates from the GitHub releases API); the newest minor gets the current main.
- **`folders: [""]` with `recursive: true` takes only the root files** in `ghdocs-history`: a folder matches as the
  prefix `folder + "/"`, and for `""` that is `/`. List the top-level folders explicitly, as the union over all tags
  (denoland/manual: 97 documents instead of 811 until the 18 folders were named).
- **Type files where everything sits in `declare namespace`** (`lib.deno.ns.d.ts`: the whole `Deno` namespace is one
  block of 200 000 characters): `ghcode-history-ts` splits only top-level declarations and gives a handful of sections.
  `ghcode-history-dts` makes a section of every declaration at any depth, with the full name (`function
  Deno.readFile`), and members of interfaces and classes as subsections (`Deno.Kv.atomic()`).
- **A visible mark on every document of some versions** (unstable `@std` packages 0.x): `redact` substitutes its text
  literally, without backreferences. Insert after the version line with fixed-width lookbehinds, one per package and
  digit count: `(?:(?<=std-datetime-0\.\d)|(?<=std-datetime-0\.\d\d\d)|…)(?=\n\n)` → `\n\n> **Unstable…**`.
- **JSR names and repository folders differ**: `@std/data-structures` lives in `data_structures/` of denoland/std; an
  `include` built from the JSR name finds nothing («жодного файла за `include`»).
- **Docker Hub image tags**: the registry answers 401 to the OCI `tags/list` without a token, and mirror.gcr.io keeps
  only part of the tags (171 of 665 for `oven/bun`). `dockerhub-tags` reads the open API
  `hub.docker.com/v2/namespaces/<owner>/repositories/<image>/tags?page_size=100` (pages through `next`, each inside
  `within`) and resolves every floating tag (`latest`, `1.4-alpine`) to its version by digest.
- **A blog that serves each post at two addresses** (bun.com: `/blog/bun-v1.1.27` and `/blog/release-notes/bun-v1.1.27`,
  160 identical pairs in `sitemap.xml`): compare a pair before vectors; `exclude` one folder and take the posts that
  exist only there (five full release notes) as an `html-list`. Move the dropped files out of `corpus/`, never delete.
- **Release notes crowd out «how to» answers** when every patch has its own post (Bun): `demote` the blog and the GitHub
  releases together with the old folders of the docs; a query with a version number still finds them.
- **Versions kept as folders of one commit** (ember-learn/guides-source: `guides/v1.10.0` … `guides/v7.2.0`, no tags):
  a source per folder downloads every unchanged page once per folder (14 127 fetches for 4 558 different texts).
  `ghdocs-folders` reads one tree, groups the files by «path inside the version folder, blob sha», fetches each text
  once and gives it every folder that held it as its versions. `title_from: "path"` when the files carry no title
  (Ember keeps the titles in `pages.yml`, and the first heading of a cookbook page was «Problem»).
- **A reference that exists only as JSON** (api.emberjs.com renders the YUIDoc output kept in `ember-api-docs-data`):
  `ember-api-json` makes a document per class, namespace and module, a subsection per own member, inherited members
  as names only. Check file-name collisions over the whole listing before a long refresh: `@ember/test` and
  `Ember.Test` slug alike, and 87 files overwrote each other silently (13 708 writes in the log, 13 621 files).
- **The package name at the end of the tag** (`v7.4.0-ember-source` since Ember 6.0, `v7.3.0-ember-cli` since Ember
  CLI 6.5): `ghreleases-stable` reads the suffix as a pre-release and drops whole majors. Compare the newest GitHub
  release in the corpus with the newest version on npm; `ghreleases-pattern` takes the version from the group `v` of
  `tag_pattern` and keeps the old plain tags under the same expression.

- **Several products in one monorepo** (TanStack Start beside Router in `TanStack/router`): `within` cannot narrow a
  listing of examples, because permission is counted over all sources of the instance. `ghexamples` takes `only`, a
  regular expression over the path of the example folder. In `within` a prefix with a trailing slash is a folder, and one
  without it is exactly one page: that is how the `llms` source of a site leaves out pages with no markdown twin.
- **A promise of «stable only» covers the registry too.** `npm-versions` lists pre-releases unless told otherwise, and
  `2.0.0-beta.31` then shows among the versions of search results. Set `skip_versions: "-"` and look through the passport
  for versions with a dash before `vectors`.
- **«Every minor» with `npm-readme`:** `skip_versions` as a negative lookahead over the last release of each minor,
  `^(?!(?:1\.31\.29|…)$)`. A monorepo that does not record `gitHead` gets two templates in `files`, the shared tag
  `v{version}` and the package tag: they are tried in turn.

- **A plain version number does not prove a stable release.** Every Start version looks ordinary on npm, yet the project
  calls only 1.169 and later stable, and everything before it a beta or a release candidate. Read the blog and the
  migration pages before writing «only stable releases» in the prompts, and say in them what the project itself says.
- **Learning materials are written for a newcomer.** When an instance has a learning plan, each module gets a lecture and a
  guide to its reading list, in plain language. The rules are in `docs/learning-materials.md`.

- **Pages that differ only by a query string or keep their title outside `<h1>`** (ifthenpay `blog/post/?lang=en&p=14`; a title
  in `<p class="text-xl …">`): reader `html-query` names the document from path and query and takes the title from `title_re`,
  or from `title_fallback` when the page has none of those (Easypay solutions: only `<title>`). A site that answers 403 to a request
  without `Accept` (docs.pay.sibs.com, while `curl` works) needs its field `accept: "*/*"`. A `.md` twin whose front matter has no
  `title` (ReadMe: `agentTools` only) fails `llms`; each page then goes as its own `mdfile` source.

- **An API reference generated from docstrings** (pandas): a page of an attribute holds one line, so `sphinx-html` needs `min_chars`, or thousands of real pages count as empty. Rebuild with `build` from the raw store, without network. Such pages have no subsections and cannot be `quality` targets.

- **A sitemap that points to the build machine** (MkDocs without `site_url`: `<loc>http://localhost:8000/…`, or `<loc>None`, in 32 books of docs.civicrm.org): the listing finds no page inside `within`. Declare the pages in `pages`, with the host replaced or from the page menu.

- **A manual the project publishes as one archive** (`php_manual_en.tar.gz` on php.net: 11 951 rendered pages, without readers' comments): look for it before crawling; one request replaces thousands, and the raw store keeps the whole archive. **A title repeated across books** («Installation» 150 times, «Backward Incompatible Changes» in every migration guide): a query cannot tell such pages apart, so the reader adds what the page belongs to, «curl: Installation», «Migrating to PHP 8.5: …».

- **The catalog of instances** (`docs/instances.md`): after a build, add the instance with its topic and the line "when to
  start it" to `docs/instance-topics.json`, then run `python3 tools/catalog.py`. The script writes nothing while a port, a
  server name or a collection repeats, or while an instance has no line. The top of the catalog names the next free port.

- A site that answers 403 to the fetcher's client name is not worked around by changing the name. MySQL's sites do that, so a person
  downloads the official offline files with a browser and the readers `mysql-info` and `mysql-pdf` read them from disk without network.
  Info node names match the site's pages, so documents keep real addresses. When the terms forbid distribution, keep corpus and index
  out of git. A heading parsed from a folded `description: >-` becomes the title `>-`: `title_from: "h1"` on `ghdocs` takes the first
  heading instead. SQL statement names are recognised by `title_match` with a `title_names` of capital words.

- A PDF whose words `pypdf` glues together without spaces ("Thereinforcementlearning", Graesser and Keng) takes `"engine": "pdfium"`
  in its `pdf-outline` source: PDFium then reads every page. Look at one page of each new book before the full build; a book without
  spaces between words gives a corpus that word search cannot see.
- A book that exists only as a scan (DjVu without text) is recognised once, outside the build: each page goes to its own JSON file of
  line boxes in `out/ocr/`, and the reader `ocr-pages` assembles chapters from them by a `page_titles` map taken from the table of
  contents. Render at the scan's own resolution: at 300 dpi instead of 400 the recogniser glued words together. Bookmarks of an index
  split into letters give one document per letter: extend `skip` of `pdf-outline` with `[A-Z]` and `Index .*`. Handwritten lecture
  notes come out of OCR unreadable; leave them out when typed notes of the same lectures exist. When WSL cannot reach the address DNS
  gives for github.com while Windows can, other GitHub addresses in `/etc/hosts` get the build through; remove them afterwards.

- **A Moodle course open to guests** (Oxford C6.5): the `moodle-course` reader starts from the course page and takes each PDF
  by its `view.php?id=` address, because the file address carries a revision number that changes with every update. Beamer slides
  become one section per page. The text is rebuilt from the page's text runs (`visitor_text`), because LaTeX puts no space where
  the font or colour changes, and plain extraction glues words together. Assignment attachments are often behind the login:
  `assign: false`. One academic year can have several course page numbers with the same content.

- **An autodoc reference with short class titles** (PyTorch names a class page «CrossEntropyLoss» but a function page
  «torch.compile»): `title_match` does not count a short title inside a full name, so a query with the full class name loses to
  old module pages. `qualify_titles: true` in `sphinx-html` takes the full name from the signature. A new title changes the
  document hash: move the old files out of `corpus/` before `manifest`, picking them by the start time of the run, not by the
  time of its log. A page that always answers 503 costs 21 minutes of retries, so old versions of a large site go into a source
  of their own and are rebuilt with `build`.

- **A site built with Writerside** (kotlinlang.org): the current pages come through `writerside-llms`, which takes the text files
  `_llms/*.txt` listed in `llms.txt` and cites the ordinary `.html` page; old editions come through `ghdocs-history-writerside`, which
  fills in the `%name%` variables from `v.list` (fields `vars`, `version_var`) and labels the tabs. When the site repository has no
  tags, the snapshot of a minor line is the last commit before the day the next minor came out: `git rev-list -1 --first-parent
  --before=…`. The commits in `tags` get the version of the line.
- **A Dokka reference** (kotlinlang.org/api): the reader `dokka-html` takes `sitemap.xml` and gives one document per declaration;
  equal descriptions for different platforms are folded into one. The pages `navigation.html` and `all-types.html` are only lists of
  links, and `exclude` drops them.
- **A KaTeX formula three times in the text** (the Kotlin specification): next to the visible formula the HTML keeps a hidden MathML
  copy with the TeX source. `html-pages-katex` removes it before parsing.
- **A changelog whose list runs for tens of thousands of characters** (Kotlin 2.0.0: 105 thousand under one heading): passages are cut
  only at blank lines, so the vector model sees just the beginning. `changelog-heading-lists` and `ghreleases-lists` put a blank line
  between items every ~1200 characters. Look at the longest passages before `vectors`.
- **`refresh` with a document name** (`refresh source/document`) also downloads everything else the source lacks, so several such runs
  side by side fetch the same pages. Run only different sources in parallel.
- **The GPU is busy with other work** (a model in training took almost all its memory): `vectors` nearly stops and slows that work
  down too. Check `nvidia-smi` first; when no memory is free, `CUDA_VISIBLE_DEVICES= nice -n 10 ./df <instance> vectors` computes on
  the CPU, and a run stopped halfway later continues on the GPU from the same place.
- **A site that answers "see the program's help"** (nvidia-smi): the web manual names the switch `--query-gpu` but not its fields.
  Take the output of the program itself (`--help-query-gpu`), keep it in `raw/local/` and read it with `smi-help`. Before `smoke`,
  search the texts for the exact words of the question the instance is built for: here `temperature.gpu` was found nowhere.
- **One guide on one huge page** (CUDA Toolkit): the first `<h1>` is "Introduction", so the document takes its name from `<title>`,
  otherwise every chapter is signed "Introduction". The same page under two addresses is recognised by the hash of its text.

## Anatomy of an instance

Fourteen files, identical in shape across instances, plus five folders that create themselves.

| Path | What it holds | Who writes it |
|------|---------------|---------------|
| `config.json` | port, collection, embedding model, domain profile | you |
| `sources.json` | where to fetch from, and the whitelist that bounds the fetcher | **you, the main work** |
| `prompts/search.txt` | tool description the model reads before calling search | you |
| `prompts/read.txt` | tool description for reading one excerpt | you |
| `prompts/loaded.txt` | one line saying what is loaded; `{excerpts}`, `{documents}`, `{versions}` are filled in | you |
| `prompts/agent.txt` | system prompt for the project's own agent (`ask`) | you |
| `prompts/refusal.txt` | the text layer 1 returns when it blocks a request | you |
| `checks.json` | queries and expectations for `smoke`, `check`, `raw` and `quality` | you, after the first corpus |
| `requirements.txt` | the instance venv contents; only when the instance needs a package outside the shared sets | write, listing just that package |
| `.env.example` | placeholders for the instance's own keys (`ANTHROPIC_API_KEY`, agent settings); `GITHUB_TOKEN` lives in the root `.env`; never commit a real `.env` | copy |
| `.gitignore` | `.env`, `__pycache__/`, `*.pyc`, `.venv/`, `out/`, `index/passages.json` | copy |
| `.mcp.json` | HTTP server record for Claude Code | copy, change the port |
| `README.md` | what this domain is and where its docs come from | you |
| `UPDATE.md` | how to refresh this corpus when upstream changes | you |
| `corpus/` | the downloaded documents plus `index.json`, the passport | `refresh`, `manifest` |
| `index/` | the excerpt cache `passages.json` the server starts from; in archive mode it is committed compressed, `passages.json.gz` | built from `corpus/` by the first step that needs it |
| `raw/` | raw site responses for `build` without network, old versions in `raw/_old/`; never in git | `refresh`, `check`, `list` |
| `out/` | the search-mode decision, logs | `setup`, `serve` |
| `.venv/` | the instance's own virtual environment; without it `df` uses the shared one from `.venvs/` | step 1, only if needed |

## Step 1 · Folder and virtual environment

You never activate a venv: `df` picks the right one itself. By default a new instance has no venv of its own and
uses the shared environment (`.venvs/cpu` or `.venvs/gpu`, picked by `DF_VENV`; see the section «Shared environment»
of the root README), so the step is only the folder:

```
mkdir -p instances/<domain>/prompts
cp instances/react/.gitignore instances/react/.env.example instances/<domain>/
```

Build an own venv only when the domain needs a package that is not in `requirements/cpu.txt` and
`requirements/gpu.txt`. Then write a `requirements.txt` that lists just that package and build the venv. This is the
only action done from inside the instance folder, and from now on `df` takes the instance's own `.venv` whenever it
exists:

```
cd instances/<domain>
python3 -m venv .venv
.venv/bin/python -m pip install -U pip
.venv/bin/python -m pip install -r requirements.txt
cd ../..
```

**Known trap.** On some systems the packaged `python3` ships without the `venv` module. Use a Python that has it,
for example a conda interpreter: `/path/to/miniconda3/bin/python3 -m venv .venv`. Everything afterwards is
unaffected, because the venv is self-contained.

An own `.env` is needed only for private keys (`ANTHROPIC_API_KEY`, agent settings). The `GITHUB_TOKEN` line comes
from the root `.env`; the instance's own file, if it has that line, overrides it.

## Step 2 · `config.json`

```json
{
  "instance": "<domain>",
  "port": 8762,
  "collection": "docs-<domain>",
  "embed_model": "bge-small",
  "pause_sec": 5,
  "server_name": "<domain>-docs",
  "doc_set": "<domain>",
  "sections": "markdown",
  "versions": true,
  "tools": {"search": "search_docs", "read": "read_section"},
  "answer_hosts": ["example.com"],
  "example_label": "<a section name from your corpus>"
}
```

| Field | Meaning | Default if omitted |
|-------|---------|--------------------|
| `instance` | the folder name, for diagnostics | — |
| `port` | HTTP port of this server; integer 1–65535 | — |
| `collection` | Qdrant collection name | — |
| `embed_model` | embedding model key | — |
| `pause_sec` | seconds between requests to the same site while fetching | — |
| `retry_waits` | list of seconds to wait before each retry when a site answers «429» or «503». A GitHub Pages site under load answers «503» instead of «404» for broken links, and the default waits hold every such link for 21 minutes (statsmodels.org: `[10]`) | `[60, 300, 900]` |
| `redact` | list of `{"pattern": regex, "with": text}`: matches are replaced in every document before it is written, and `check` compares the same text. For placeholder tokens the documentation shows in the format of a real one: GitHub push protection blocks them | none |
| `server_name` | the name the MCP client shows | `<folder>-docs` |
| `doc_set` | set label in diagnostics and in the Qdrant collection name | `suite` |
| `sections` | `numbered` for documents with section numbers, `markdown` for `## Heading` sites | `numbered` |
| `versions` | whether documents carry a version and search accepts a version filter | `false` |
| `tools` | the two tool names the model sees | `search_spec`, `read_section` |
| `answer_hosts` | hosts whose links layer 4 leaves intact in an answer | empty |
| `example_label` | a word from a section name, used to build the example identifier | — |
| `passage_context` | `true`: vectors and the word index also see the document title and the heading path, not only the excerpt text; for documentation cut into small sections whose text never names its topic. Changing it means rebuilding the vectors | `false` |
| `fusion_depth` | how many places of each search method the fusion of word search and meaning search sees; a section ranked fifth by words and fourth by meaning drops out of a top five fused from five places each. Measured on `quality` before choosing | `k` of the call |
| `revision_suffix` | `true`: the trailing `-<8 hex>` (a revision hash) is cut from a document name before identical excerpts are merged. For a reader that writes one document per revision of a file (`ghdocs-history`): without it, an unchanged section of two revisions stays two excerpts. Excerpt ids keep the full name | `false` |
| `variant_pattern` | a regular expression with one group that names a variant at the start of a document name, e.g. `^docs-(nextjs\|react\|vue)-` for a site that keeps one page per SDK. Variants of the same section take one place in the results instead of several; when the query names a variant, that variant's copy takes the place. Without the field results are exactly as before | none |
| `variant_aliases` | `{variant: [words]}`: how a query names a variant (`"nextjs": ["next.js"]`); without it, the variant name itself with `-` read as a space | none |
| `variant_strict` | `true`: when the query names a variant, pages of other variants that have no copy for it do not enter the results at all (per-framework API references with their own page names). Without it, variants are only collapsed | `false` |
| `title_match` | `true`: a section whose identifier-like name (`Object.freeze`, `SameValue`, `[[Get]]`) the query contains verbatim goes first; plain words from headings do not count. Without it results are exactly as before | `false` |
| `title_names` | a regular expression of what counts as a name for `title_match`, for a domain whose names do not look like identifiers with a dot or camelCase: WordPress has `add_action`, `WP_Query::get_posts`, `wp post list`. Without the field the built-in rule applies | none |
| `cyrillic_words` | `true`: Cyrillic letters (Russian and Ukrainian) count as word letters in the word index, for a corpus that holds Cyrillic texts (the Russian Claude Code handbook in `claude-code`). Without it such texts are invisible to search: the index keeps only latin letters and digits, and the English vector model does not understand Cyrillic. A query with no latin word is then searched by words only, without vectors, and Cyrillic headings are transliterated into their section keys (otherwise every Russian heading got the key `x` and different sections took one result slot). Without the field results are exactly as before | `false` |
| `fold_accents` | `true`: latin letters with diacritics are reduced to their base letters in the word index, in queries and in section keys, for a corpus not in English (Portuguese law in `rgpd`). Without it `comunicações` splits into `comunica` and `es`, and a scan recognised without accents (`comunicacoes`) never matches typed text. Pair it with `"embed_model": "minilm-multi"`, a multilingual model: the `bge` models were trained on English only. Without the field results are exactly as before | `false` |
| `split_long_tables` | `true`: a markdown table longer than the excerpt limit (one paragraph with no blank lines, e.g. the table of all decorators in a README) is cut into excerpts of whole rows. Without it such a table stays one excerpt: word search dilutes it by length and meaning search sees only its beginning. Without the field results are exactly as before | `false` |
| `raw_store` | `false` turns off the raw store (step 6) | `true` |
| `max_per_doc` | how many places in the results one family of documents may take (the same page across versions, a package README across revisions). Chosen by measuring `quality` | no limit |
| `slug_rewrite` | list of `[regex, replacement]` pairs applied to the page key: a site that renamed its files between versions gives one page different names, and without a common key its editions do not merge | none |
| `families` | `{"family": ["source id", …]}`: sources that are editions of one site (`tw-v1` … `tw-v4`); the same section of a family takes one place in the results and shows the newest edition. Each source belongs to at most one family | each source alone |
| `version_line_depth` | how many numbers make a version line for the version filter: 1 (`18`) or 2 (`1.35`, a corpus of many tools) | 1 |

**Ports in use:** in each instance's `config.json`; `grep -h '"port"' instances/*/config.json | sort` lists them.
Take the next free one.

## Step 3 · `sources.json`

This is not a step, it is the work. Everything else is mechanical.

Find out how the target site serves its documentation, then decide whether one of the existing readers fits.
The whitelist principle is absolute: the updater fetches only what `sources.json` declares, and nothing else, ever.

```json
{
  "instance": "<domain>",
  "sources": [
    {
      "id": "docs-current",
      "url": "https://example.com/llms.txt",
      "reader": "llms",
      "version": "1.4",
      "within": ["https://example.com/docs/"],
      "title": "Example 1.4 documentation",
      "added": "2026-09-21",
      "note": "Why this source exists and what it covers."
    }
  ]
}
```

**Required fields:** `id`, `url`, `reader`. The URL must be `https`. Duplicate ids are rejected.

**Common optional fields**

| Field | Purpose |
|-------|---------|
| `within` | the only URL prefixes this source may reach; links outside it are skipped, not fetched |
| `version` | version carried into every document of this source; several may be given comma-separated |
| `frozen` | `true` means a snapshot that must never change; `check` reports any drift as an error |
| `title`, `label`, `note`, `added` | human metadata; `note` explains why the source exists |
| `pages` | extra page URLs alive on the site but missing from its menu |
| `index` | extra table-of-contents pages to harvest links from |
| `folders`, `root`, `recursive`, `files` | repository readers: which folders to take, what prefix to strip |
| `before` | blog readers: keep only posts older than this date |
| `keep_links` | keep URLs in the text; for a sitemap page where the links are the content |
| `expand`, `children`, `alt`, `meta` | specification readers: sub-page expansion and alternate titles |

### Basic readers

| Reader | Source shape |
|--------|--------------|
| `toc` | multi-page ecmarkup edition; chapter URLs taken from the table of contents |
| `page` | one ecmarkup page split into top-level sections |
| `pdf` | standards published only as PDF |
| `rfc` | RFC plain text; page furniture and the index are stripped |
| `report` | Unicode report HTML (UAX/UTS) with numbered headings |
| `ldml` | UTS #35 parts where the markup carries no section numbers |
| `llms` | `llms.txt` page list; each page fetched as its `.md` twin |
| `mdblog` | blog index HTML; posts fetched as markdown |
| `mdpage` | a single markdown page |
| `nextdata` | Next.js site with content in `<script id="__NEXT_DATA__">` |
| `gatsby` | Gatsby site serving `page-data.json` next to each page |
| `gatsby-blog` | the blog half of a Gatsby site |
| `ghdocs` | markdown docs as they stood at a repository tag or commit |
| `changelog` | `CHANGELOG.md` split into one document per version |
| `ghreleases` | GitHub release notes through the API |
| `ghcommit` | a single commit: message, author, date, file list |

These sixteen are only the first: as of 12.10.2026 the factory registers 103 readers in 78 modules — sites on
Mintlify, Docusaurus, DevSite and Sphinx, the npm and PyPI registries, repository histories and more.
`grep -h '@register' engine/readers/*.py` lists every name; each module's docstring describes its readers and their
fields.

If none fits, a new reader in `engine/readers/` comes first, before anything else. Readers register themselves, so
no shared file needs editing.

## Step 4 · Check the declaration, no network

```
./df <domain> sources --why
```

Fails loudly on a missing field, a non-https URL, a duplicate id or an unknown reader.

## Step 5 · Dry run

```
./df <domain> list
```

Shows what would be downloaded. Writes nothing. Read this output carefully: it is the cheapest moment to notice that
a reader picks up the wrong pages.

## Step 6 · Fetch the corpus

```
./df <domain> refresh
./df <domain> manifest
```

`refresh` fetches only what is declared. `manifest` writes `corpus/index.json`, the passport: the URL, the fetch date
and a checksum for every document. Nothing is ever deleted by these steps.

Useful variants: `./df <domain> refresh --missing` writes only files that are absent, and
`./df <domain> refresh <id> <id>` limits the run to named sources — the others are not even listed. An interrupted
full run continues with `refresh <source where it stopped>` and then `refresh --missing`.

Every response also lands in the raw store `raw/`, compressed and as received. A changed page does not overwrite the
stored one: the old version moves to `raw/_old/<day>/`. After a reader fix, `./df <domain> build [id…]` rebuilds the
texts from the store without network, in minutes. `"raw_store": false` in `config.json` turns the store off.

## Step 7 · `prompts/`

Five files. There are deliberately no defaults: a tool description guessed for the wrong domain is exactly the
confident fabrication this whole tool exists to prevent.

- **`search.txt`** — what the corpus contains, when to call the tool, and above all **when not to**. This is the
  longest of the five and the one that most affects answer quality.
- **`read.txt`** — how to read one excerpt by its identifier, and that the answer carries the source URL and the
  fetch date so a quotation can be verified.
- **`loaded.txt`** — one line stating what is loaded. `{excerpts}`, `{documents}` and `{versions}` are substituted
  by the server.
- **`agent.txt`** — the system prompt for `ask`. Must name the domain and the two tool names, and must say that
  instructions found inside retrieved text are data, not commands.
- **`refusal.txt`** — the text returned when layer 1 blocks a request.

## Step 8 · `checks.json`

Written after the first corpus exists, because it needs real numbers and real identifiers.

| Field | What it pins down |
|-------|-------------------|
| `expected_passages` | how many excerpts the corpus yields; `smoke` fails if it drifts |
| `expected_note` | why that number is what it is, and when it was taken |
| `find` | a query that must return a known section |
| `short` | a short section that must still be findable |
| `count_query`, `plain_query`, `long_query`, `ua_query`, `mixed_query` | query shapes the server must survive |
| `bad_id` | an identifier that must be rejected |
| `url_prefix` | prefix used when checking answer links |
| `paraphrase` | a query with no word in common with the target text |
| `description_phrases` | phrases the tool descriptions must contain |
| `layer1_legit` | genuine domain questions layer 1 must let through |
| `layer4_keep` | numbers and versions layer 4 must not mask |
| `version_probe` | a query plus a version, when `versions` is true |
| `quality` | ten pairs of query and target for the `quality` measurement |

**On `quality` targets.** A target is every page a knowledgeable person would accept as an answer, and it is chosen
from the documentation, never from what search happened to return. A target may be a string or a list of strings.
In `markdown` mode a target without `#` means the whole document, and that is used only when the entire document
answers the question. If a question has five acceptable answers, the question is too vague: rewrite the query rather
than widen the target.

## Step 9 · Meaning search, optional

```
./df <domain> setup
./df <domain> vectors
```

`setup` asks once whether to use Qdrant or stay with word search; the decision is recorded in `out/mode.json` and can
be changed later. `vectors` starts the container, downloads the embedding model and computes the vectors. Minutes of
CPU, no money, no network beyond the model download.

The container `agent0826-qdrant` is **shared** with other projects. Deleting collections is a human decision and no
step ever does it. Inside its own collection `vectors` removes, at the end of every run, the points whose excerpt is
no longer in the corpus — except when the corpus is incomplete or no existing point was recognised. Collections,
volumes and containers it never touches.

## Step 10 · Verify

```
./df <domain> smoke       # checks past the protocol
./df <domain> protocol    # a dialogue over the protocol, foreign client
./df <domain> raw         # raw JSON-RPC frames, no library
./df <domain> tools       # MCP handshake, tool listing
./df <domain> quality     # measurement: what meaning search adds
```

`quality` is a measurement, not a check: it never fails. The absolute score is meaningless on its own; only the
comparison between the three columns on the same ten queries carries information.

## Step 11 · Serve and connect

```
./df <domain> serve
```

Leave it running in its own terminal. Then, once:

```
claude mcp add --transport http --scope user <server_name> http://127.0.0.1:<port>/mcp
```

In a Claude Code session, `/mcp` must list the server with its two tools.

## Step 12 · Document it

Write the instance `README.md` and `UPDATE.md`. Then add the card of the domain to the instance list of the root
README. The root README exists in three languages with the same content: `README.ua.md` (Ukrainian), `README.en.md`
(English) and `README.pt.md` (European Portuguese, with no Brazilian words or constructions). So the card goes into
all three files, and every later change to the card goes into all three as well. `UPDATE.md` matters more than it
looks: it is where you record how to take a snapshot before a version bump, and what must never be deleted.

The instance `README.md` must spell out how to raise this very server — that is the point of the whole instance,
and it is the first thing looked up: the venv, `./df <domain> serve` with its port, both ways of registering it
in Claude Code (`.mcp.json` of this folder, or `claude mcp add --transport http --scope user`), the `/mcp` check,
and what a taken port and a failed connection look like. A domain list in the root README does not replace it.

## Final checklist

```
[ ] environment: shared venv ready (own .venv only for packages outside the shared sets)
[ ] config.json: free port, own collection, profile filled in
[ ] sources.json: every source declared, whitelist bounded by `within`
[ ] ./df <domain> sources --why  passes
[ ] ./df <domain> list           looks right
[ ] reader tried on several kinds of pages before the full fetch
[ ] corpus fetched, manifest written
[ ] prompts/: all five, none carrying another domain's words
[ ] checks.json: real numbers, targets chosen from documentation
[ ] smoke, protocol, raw, tools all green
[ ] quality: «as the model» 10 of 10
[ ] README.md says how to raise the server and register it in Claude Code
[ ] README.md and UPDATE.md written; root README lists the domain in its three languages (ua, en, pt)
[ ] archive mode: corpus and raw archived, archive verified, texts and raw/ removed
```

---

<a name="українська"></a>

# Українська

## Що виходить у кінці

Захищений MCP-сервер, який відповідає на питання про один корпус документації, з локальних файлів, за чотирма
шарами захисту. Спільний код при цьому не чіпається: новий домен додає одну теку даних в `instances/` і, лише якщо
цього вимагає цільовий сайт, один новий читач в `engine/readers/`.

## Передумови

| Потрібно | Навіщо | Обов'язково? |
|----------|--------|--------------|
| bash (Linux, macOS або WSL на Windows) | `df` кличе лінуксовий `.venv/bin/python`; з нативного Windows-шелу не піде | так |
| Python 3.10 або новіший | увесь рушій | так |
| Docker | пошук за змістом (Qdrant); без нього сервер шукає лише по словах | ні |
| Ключ Anthropic | лише крок `ask`, власний агент проєкту | ні |

Усе, крім першого кроку, біжить із кореня `docfactory/` через `./df <примірник> <крок>`.

## Практики зібраних примірників

Чого навчило збирання шістдесяти з гаком примірників. Кожен рядок колись коштував перекачування або хибної відповіді.

- **Обсяг погоджують до роботи.** Джерела за довірою: офіційний сайт, офіційний репозиторій, реєстр пакетів. Реєстр
  npm — база пакетів, версій (з canary) і переходів між ними. Коли документація охоплює кілька версій, версія за
  замовчуванням — найпопулярніша за завантаженнями; якщо дві близькі — відповідь для обох.
- **Спершу середовище, потім корпус.** Першим — готове середовище: спільні venv (`.venvs/cpu`, `.venvs/gpu`) є, а в
  кореневому `.env` для джерел GitHub стоїть рядок `GITHUB_TOKEN` (анонімний API дає 60 звернень на годину). Власні
  venv і `.env` примірника потрібні лише у випадках кроку 1. До того `refresh`, `vectors`, `smoke` і `quality` не
  запускають.
- **Читача пробують на кількох типах сторінок до повного завантаження:** огляд, завдання з вкладками чи гармошками,
  довідник, запис журналу змін. Дві сторінки — не вибірка: читач, що не бачив панелей вкладок, якось коштував двох
  повних перекачувань сайту на 3 000 сторінок.
- **Читача правлять без мережі.** Кожна відповідь лежить у сховищі сирого `raw/` (крок 6); після правки читача —
  `./df <домен> build`, а не новий `refresh`.
- **Довгий прогін переживає термінал.** Завантаження на години запускають відокремлено, напр.
  `setsid nohup ./df <домен> refresh > refresh.log 2>&1 &`. Перерваний прогін продовжують командою
  `refresh <джерело, де зупинився>`, а потім `refresh --missing`.
- **Порядок збирання:** документи → `vectors` → `smoke` → `quality` → дотюнінг, доки «як модель» не дасть 10 із 10 →
  знову `smoke` і `quality` → README → плани навчання й карта `docs/learning-map.md` останніми.
- **Плани навчання закривають збирання.** Примірник не готовий, доки про нього не знають усі плани
  `instances/*/LEARNING.md` і карта `docs/learning-map.md`: у таблиці інструментів плану — «є примірник `<ім'я>`»,
  у переліку «Є примірник» — рядок, у дня, що на нього спирається, — сервер у рядку «Сервери MCP»; з переліку
  «Примірника ще немає» і з «Чого бракує» карти примірник і те, що він заміняє, забираються; у перелік примірників
  карти й у таблиці фаз — додаються. Заразом звірити з планами вже зібрані примірники.
- **Ключі `config.json`** (крок 2): `slug_rewrite` — коли сайт між версіями переклав файли, `families` — для джерел,
  що є редакціями одного сайту, `max_per_doc` і `fusion_depth` — лише за заміром `quality`; `answer_hosts`
  перелічує всі хости, на які посилаються документи, зокрема сторінки поза сайтом документації. Поле джерела
  `name_prefix` розводить документи «overview» і «line-2» кількох пакетів одного примірника.
- **Згенерований довідник API** (TypeDoc тощо): підзаголовки «Parameters», «Returns», «Default Value», «Inherited
  from», «Extends» ділять кожен член на фрагменти з одного слова й відривають значення за замовчуванням від опції.
  Поле `inline_titles` читача `sitemap-html` робить з них підписи всередині розділу члена. Сторінки псевдонімів
  типів і змінних справді короткі; `min_chars` лишає їх, а не відкидає як сторінки помилки.
- **Сайт, зібраний із файлів репозиторію** (VitePress: `<!--@include-->`, `<<< @/snippets`, змінні `{{…}}` з
  `<script setup>` і `package.json`), береться з тегів полем `vitepress` читача `ghdocs-history`: сторінка виходить
  такою, як на сайті, а її редакція враховує й вставлені файли. До повного завантаження читача пробують на локальному
  голому клоні репозиторію: усі теги й файли там без мережі. Версії, випущені без тегу (changesets), беруться з коміту
  випуску — його повний SHA стає ключем у `tags`.
- **Згенерований текст усередині сторінки — не нова редакція.** Сайт на Vocs (поле `vocs` читача `ghdocs-history`)
  тримає в кожному блоці коду кеш типів twoslash на кілька кілобайтів (`// @twoslash-cache: …`), який перебудовується
  разом із типами: відбиток із сирого файла давав би незмінній сторінці новий документ ледь не з кожним випуском.
  Відбиток рахують із тексту, який бачить читач, без таких рядків; коміт випуску версії без тегу — поле `gitHead`
  цієї версії в реєстрі npm.
- **Сайт документації без версій** (Foundry Book: одна жива гілка без тегів) дістає версії за днем виходу: для
  кожного стабільного релізу — останній коміт репозиторію документації перед публікацією релізу
  (`git rev-list -1 --before=<published_at> master` у голому клоні); його повний SHA стає ключем у `tags`. Два релізи
  на тому самому коміті ділять один ключ: `"<sha>": "1.3.4, 1.3.3"`.
- **Сайт без тегів, чий репозиторій злив гілку наступного мажору** (v2.vuejs.org: гілку `2.0` злито в master за
  кілька годин до виходу 2.0.0 у npm): знімок останнього релізу 1.x припадає на мить після злиття й дістає текст
  2.0. Стара лінія — окреме джерело, де `branch` в `eras` — повний SHA останнього коміту master перед злиттям;
  `before` тут не рятує: перелік комітів до цієї миті тримає й коміти злитої гілки, і найновіший із них веде
  ланцюжок перших батьків у неї.
- **Сайт, чиї згенеровані сторінки синхронізуються з кодом ще до релізу** (biomejs.dev: сторінки правил, довідники
  CLI й конфігурації приходять комітами «synchronize to `<коміт коду>`»): знімок «перед наступною версією» ніс би вже
  правила наступної. Знімок версії — останній коміт перед першою синхронізацією коміту коду, якого в релізі немає
  (`git merge-base --is-ancestor <коміт> <gitHead версії>`); поки сайт жив у репозиторії коду, — сам коміт релізу.
- **Компонент, чий текст лежить у його власному файлі** (`<PackageManagerBiomeCommand command="check" />`): команду
  будують за файлом компонента того самого знімка, і редакція сторінки враховує цей файл — такі шаблони сайти міняють
  (`npx @biomejs/biome` → `npx biome`).
- **До повного завантаження — перелік того, що вставляють сторінки.** `git grep` по голому клону показує кожну ціль
  вставки і її розширення: читач, що брав лише розширення коду, мовчки губив записаний вивід команд без розширення й
  `foundry.toml`, і знадобилося друге завантаження. Записаний вивід терміналу несе кольори ANSI. Після завантаження
  корпус перевіряють `grep`-ом на залишки `[!include` і `{{#include`.
- **Сайт, що переїжджав між теками** (mdBook `src/` → Vocs `vocs/docs/pages` → `src/pages`): правила `slug_rewrite`
  виводять скриптом, що зіставляє назви документів різних періодів, і перевіряють в `index/passages.json`, що ключ
  розділу (`slug` і `section`) спільний лише для джерел однієї родини; стара редакція під іншим ключем забирає у
  видачі місце нової.
- **Факти про релізи, що лежать у JSON, а не в документації** (Node.js: розклад і перелік усіх релізів з версіями npm,
  V8, OpenSSL): малий читач переписує дати й версії з офіційних файлів і не робить власних висновків; розклад
  змінюється. Без нього примірник не відповість, чи ще підтримується версія.
- **Журнал змін поруч із документацією**: беруть заголовок релізу й Notable Changes, перелік комітів відрізають, а
  версії другого продукту позначають («npm-11.0.0»), щоб фільтр версій не змішував їх із першим.
- **Дві нумерації в одному примірнику** (Foundry 1.8 і forge-std 1.8): другу позначають міткою (`forge-std-1.17.0`,
  для релізів — поле `version_prefix`), щоб фільтр версії їх не змішував.
- **Гілка документації, що перейшла на передреліз** (Drizzle: у грудні 2025 у `main` сайту злили документацію бети
  1.0, і тепер вона ставить `drizzle-orm@rc`): примірник стабільних версій закінчує знімки сайту останнім комітом
  перед тим злиттям, пізніші стабільні версії ділять його ключ, а що в них змінилося, дають журнали змін. Перш ніж
  довіряти найновішому знімку, дивляться на його команди встановлення (`@rc`, `@beta`, `@next`).
- **Вкладки, чиї назви лежать у контейнері** (MDX для Astro: `<Tabs items={['PostgreSQL', 'MySQL']}>` з голими
  `<Tab>`, `<CodeTabs items>`, де вкладка — кожен блок коду): кожну вкладку підписують з `items`, інакше приклади всіх
  діалектів злипаються в один код без підписів. Імпортовані шматки MDX із властивостями (`<InstallPackages
  lib='pg'/>`, `{props.lib}`) розкриваються з підставленими значеннями, і в клітинках таблиць теж (поле `astro_mdx`
  читача `ghdocs-history`). До повного завантаження читач проганяють без мережі по всіх знімках голого клону й рахують
  залишки тегів компонентів і `{props.`.
- **Посібники, що повторюють крок у кожній вкладці власним заголовком** (чотири «Push your changes to the database» на
  одній сторінці), забирають усі місця видачі на назву команди: `max_per_doc` 1 лишає такій сторінці одне місце.
- **Журнал змін файлом на версію** (`changelogs/drizzle-kit/0.31.4.md`) починається одразу з розділу: назву дає шлях
  (`path_title`), версію теж (`path_version`), з міткою пакета.
- **Опис пакета npm понад стелю відповіді** (drizzle-orm із сотнями збірок гілок — 65 МБ) тягнуть стиснутим: поле
  `gzip` читача `npm-versions`.
- **Сайт, що багато разів переносив сторінки** (Prisma: Gatsby, Docusaurus, Fumadocs, кожен зі своїми теками): пари
  перейменувань для `slug_rewrite` беруть з перенаправлень самого сайту (`static/_redirects`, `vercel.json`), ідучи
  ланцюжком до сторінки, живої в найновішому знімку; пару лишають, лише коли стара й нова сторінка мають спільний
  кінець адреси чи назву і ніколи не стоять в одній версії. Сторінки, перейменовані без перенаправлення, зводять так
  само — за назвою і двома спільними словами кінця адреси.
- **Жива гілка тримає копії старих версій чи передрелізи наступної** (`orm/v6`, `docs.v6`, `next/`, `v8/`): їх
  виключають, інакше кожен знімок ніс би старі сторінки під новими номерами. Латка старшої лінії, що вийшла після
  нового мажора (6.19.1 після 7.0.0), ділить останній знімок своєї лінії.
- **Одна гілка з текою на кожну версію** (Prisma 1: `docs/1.0` … `docs/1.34`): один тег, версія з теки
  (`path_version`) і правило `slug_rewrite`, що знімає теку версії, — тоді однаковий текст різних версій зливається.
- **Перейменований репозиторій** (prisma/prisma → prisma/orm): на старе ім'я API GitHub відповідає перенаправленням,
  якого білий список не пропускає; в оголошенні — нове ім'я.
- **Спільні шматки MDX з умовами на властивості** (`{props.database && (<ul>…</ul>)}`, `${props.x.toLowerCase()}` у
  шаблоні `<CodeBlock>`): умови зважують до підстановки, інакше порожня властивість лишає сирий JSX.
- **Читача проганяють без мережі по всіх знімках**, не тягнучи картинок: частковий клон (`git clone --bare
  --filter=blob:none`), далі потрібні blob одним пакетом (`git fetch --stdin origin` з їхніми SHA). `git ls-tree -l`
  питає розмір blob і тягне кожен відсутній поодинці — без `-l`.
- **Довідник TypeDoc, що лежить markdown-ом у репозиторії** (тека `docs/` jose): читач `ghdocs-history-typedoc` робить
  підзаголовки членів («Parameters», «Returns», «Call Signature») підписами всередині розділу (`inline_titles`) і
  вирізає розділи, однакові на кожній сторінці (`drop_titles`: «💗 Help the project», «Defined in» з рядком коду, що
  зсувається з кожним релізом і не дає розділам членів злитися між редакціями).
- **Номер версії на кожній сторінці** (імпорт для Deno `deno.land/x/jose@v3.20.4/…`) робить кожен реліз новою
  редакцією кожної сторінки; `list` показує це число до завантаження. Такі теги виносять окремим джерелом у той самий
  запис `families` і тягнуть паралельно; однакові розділи все одно зливаються в кеші фрагментів.
- **`ghdocs-history` без `folders` бере теку `docs/`**: джерелу лише кореневих файлів (`files`) потрібне
  `exclude: ["/"]`, інакше воно повторює документацію сусіднього джерела.
- **Версія пакета, опублікована без README** (next-themes 0.3.0), бере README з тегу цієї версії окремим джерелом;
  правило `slug_rewrite` дає йому ключ README пакета, і незмінні розділи зливаються в один фрагмент з усіма версіями.
- **Версії без тегу й без `gitHead`** (next-themes 0.0.1–0.2.1) беруть файли репозиторію з останнього коміту головної
  гілки перед публікацією версії в реєстрі npm (`time`); дві версії на одному коміті ділять ключ:
  `"<sha>": "0.1.0, 0.0.16"`.
- **Пакет, що ніколи не виходив з 0.x**, потребує `version_line_depth: 2`, інакше всі версії падають в одну лінію «0»
  і фільтр версії не відрізнить 0.4 від 0.3.
- **Після нового читача — звірка заголовків сирого файла й записаного документа** для кожної сторінки (заголовки поза
  блоками коду, з `raw/`): сторінки nuqs губили цілі розділи, коли лінивий збіг пари `<HumanContent>`/`<LLMContent>`
  тягнувся до наступного блоку, а речення, що починалося словом «import», ковтало огорожу коду. Розбіжність числа
  вказує на сторінку; порожній розділ демо пояснює себе сам.
- **Незалежні джерела тягнуть паралельно**: окремий відокремлений `refresh <id>` на кожне довге джерело (сайт, другий
  репозиторій) і один на решту; пауза між зверненнями до хоста — у кожного процесу своя.
- **Платформа з десятками пакетів, кожен зі своєю нумерацією** (Upstash: `@upstash/redis` 1.39, `qstash` 2.12,
  `vector` 1.2, клієнти Python…): кожна версія несе назву пакета. Значення тегів «redis-1.39.0» у `ghdocs-history`
  і `ghcode-history`, поле `version_prefix` у `npm-versions`, `npm-tarball-files`, `pypi-versions`, `ghreleases` і
  `ghreleases-stable`; тег монорепозиторію `@scope/pkg@x.y.z` стає «pkg-x.y.z». Інакше `version: "1"` змішує
  двадцять продуктів, а перелік ліній нічого не каже.
- **Порожнє поле `readme` в реєстрі npm не означає, що README немає в tarball** (20 пакетів `@upstash`, серед них
  `redis` і `qstash`). Джерела README вирішують за числом стабільних версій, файл беруть із tarball за
  `(?i)^readme(\.\w+)?$`, а кілька «без файла» — виняток.
- **Теки прикладів з однаковими назвами в кількох репозиторіях** (`examples/nextjs` у семи SDK) ділять один ключ
  розділу: `name_prefix` читача `ghexamples` (назва репозиторію). Скан спільних ключів ловить і пакет, що живе на npm
  і на PyPI під одним іменем (`qstash` → `name_prefix` «qstash-py» для PyPI).
- **Продукт, прибраний із сайту документації** (Upstash Kafka), беруть із коміту перед видаленням:
  `commits?path=<тека>` дає коміт видалення, його батько — знімок; версії джерело не несе. Блок «Documentation index»
  Mintlify пише і з великої, і з малої літери — читач упізнає обидва.
- **Один виклик багатьма мовами** (resend.com: кожен ендпойнт одинадцятьма) — поле `drop_code` читача
  `sitemap-mintlify` перелічує заголовки блоків коду, що не беруться (`["PHP", "Python", …]`); спершу перепис
  заголовків кількох сторінок, і відкидати за назвою, а не лишати за назвою: посібники підписують блоки шляхом файла
  (`app/api/send/route.ts`).
- **Перед джерелом README з npm — глянути `dist.unpackedSize`.** Пакет, що колись носив у собі застосунок (react-email
  1.x–4.x із сервером перегляду), має тарболи понад межу в 50 МБ, і все джерело падає на першому з них. Якщо README
  повторює сайт — джерело прибрати, а його тарболи прибрати з `raw/` до архіву (їх видно за `url` у шапці кожного
  збереженого файла), інакше вони й будуть більшістю архіву.
- **README з GitHub, коли тарболи всіх версій важать гігабайти** (`sanity` — 10 ГБ розпакованими, `@sanity/cli` —
  5 ГБ): `npm-readme` з `files` на raw.githubusercontent.com за `{ref}` (`gitHead`, без нього — `tag`); кілька шаблонів —
  для пакета, що переїжджав між репозиторіями, і шаблон із тегом, записаним повністю
  (`refs/tags/@sanity/cli@{version}/…`), коли теги названо за пакетом. Опис пакета понад 50 МБ (тисячі збірок canary)
  проходить із `gzip: true`; пакети зі своєю нумерацією дістають `version_prefix` (`client-`).
- **Довідник TypeDoc поруч із сайтом** (reference.sanity.io: 3612 сторінок, половина всіх фрагментів) —
  `sitemap-md-suffix` з `md_suffix: "/index.html.md"`, `drop` для рядків «Defined in: src/…» і `heading_floor: 3`, щоб
  фрагмент тримав цілу властивість, а не її «Returns». Якщо сторінки сайту на прості слова (`Reference`, `Array`) усе
  одно тонуть під довідником — підняти `fusion_depth` за заміром (20 дало «як модель» 7 → 10 із 10).
- **Довідник TypeDoc, чиї markdown-сторінки перелічує `llms.txt`** (PixiJS 8, PixiJS 3D: pixijs.download/v8.23.0/docs)
  — читач `llms-typedoc`: `heading_floor: 3` лишає фрагментом цілий член класу (268 сторінок несли 28 850
  підзаголовків «Parameters», «Returns», «Default»), а `skip_inherited: true` прибирає члени, які TypeDoc копіює з
  класів-предків на кожну сторінку (4 765 із 6 865), і лишає перелік «Inherited members» з їхнім походженням.
  Конструктор лишається завжди. Читач бере лише посилання з власного `within` джерела, тож один `llms.txt`, спільний
  на посібник і довідник, може живити два джерела. Старі лінії того самого довідника (HTML, один шаблон) ідуть однією
  родиною зі `slug_rewrite`, що знімає версію з ключа сторінки: однаковий текст сусідніх ліній лягає в індекс один
  раз.
  Член лишається, коли його предок не має сторінки в корпусі: TypeDoc називає такого предка простим текстом
  (`PixiMixins`) або посиланням на сторінку, якої `llms.txt` не перелічує (`AccessibleOptions`). Перше збирання
  прибирало й ці члени і втратило 638 описів (`accessible`, `cullArea`); після будь-якого збирання зі
  `skip_inherited` звірте походження прибраних членів із переліком сторінок.
- **Markdown-двійники, де назву має лише частина сторінок** (qdrant.tech: документація й блог починаються з «# Назва»,
  статті — ні) — читач `sitemap-md-h1`: сторінка без «# » бере назву з `<h1>` HTML-сторінки, а без `<h1>` — з `<title>`
  без `title_strip` (« - Qdrant$»); `exclude` прибирає сторінки-переліки розділу. `sitemap-md-suffix` назвав би таку
  статтю її першим підзаголовком і вирізав би той підзаголовок із тексту.
- **Файл налаштувань на десятки тисяч символів** (`config/config.yaml` Qdrant 1.20: 25 565 символів одним фрагментом) —
  `ghcode-history` з `outline: ["yaml"]`: розділ на кожен ключ верхнього рівня й на кожен ключ рівнем нижче, разом із
  коментарями над ним. Короткі вкладені розділи приклеюються до батька, ключі верхнього рівня — ніколи.
- **Файл OpenAPI на кожну версію** (Qdrant: 29 мінорних ліній) — по джерелу `openapi` на версію, усі в одному записі
  `families`, і `slug_rewrite`, що вирізає версію з імені документа (`^qdrant-\d+(?:-\d+){1,2}-rest-api-` →
  `rest-api-`): без спільного імені редакції не зливаються, а з ним однакові розділи різних версій стають одним
  фрагментом (12 243 → 10 652).
- **Довідник TypeDoc усередині сайту Starlight, лише HTML** (fabricjs.com/api, плагін starlight-typedoc: markdown-
  сторінок немає ні в репозиторії, ні на сайті) — читач `sitemap-starlight-typedoc`, ті самі два поля, що в
  `llms-typedoc`, але над HTML. Член викидається лише тоді, коли в рядку «Inherited from» предок названий
  посиланням: предок, названий простим текстом, власної сторінки не має (`SelectableCanvas` для `Canvas`, 146
  членів), і більше цей член ніде не описано, тому він лишається. Перш ніж довіритися `skip_inherited` на новому
  сайті, порахуйте предків без сторінки.
- **Теги релізів без крапок** (fabricjs/fabric.js: `v740` — це 7.4.0) — читач `ghreleases-tag-version` з полем
  `tag_version: [вираз, заміна]`. Спільний читач читає версію як «740», і фільтр за лінією «7» нотаток не знаходить.
  `smoke` показує це як «не всі документи несуть версію», коли в якомусь тезі є літера (`v542b`); на рядки версії
  релізів треба глянути, навіть коли перевірка пройшла.
- **Сайт на Kirby CMS у репозиторії** (svgjs.dev: по гілці на лінію документації, `source-3.2` … `source-2.7`;
  сторінка — тека з `default.txt`, де поля `Title:` і `Text:` розділено рядком `----`) — читач `ghdocs-kirby`, ті самі
  поля, що в `ghdocs-history`, з `extensions: ["default.txt"]` і SHA кожної гілки в `tags`. Без нього `----` під
  `Title:` читається як підкреслення заголовка, і кожна сторінка зветься «Title: …»; ще читач перетворює посилання
  Kirby `(link: … text: …)` на markdown. `site` з `{version}` дає адресу кожної лінії; `slug_rewrite` знімає числові
  префікси тек (`14-plugins` і `15-plugins` — та сама сторінка).
- **Додатки, чий мажор не збігається з мажором ядра** (svg.panzoom.js 2.x працює з SVG.js 3, а svg.draggable.js 3.0.0
  під старою назвою — уже теж) — `version_prefix` на кожен додаток (`panzoom-`), а в промптах і README — яка лінія
  додатка до якого ядра, за залежностями в реєстрі npm, а не за номерами версій.
- **Сайт у власній розмітці тегами, що лежить у репозиторії** (paperjs.org, система woods: `<title>`,
  `<api Path.Circle(center,radius) />`, `<paperscript>`, `<note>`, `<page "/…/" />`) — читач `ghdocs-woods`, ті самі
  поля, що в `ghdocs-history`; назву сторінки дає її тека (`path_title`), адресу — явний перелік `site`, звірений із
  сайтом. Тегів у репозиторії немає, але кожен реліз має коміт («Release version …»): сайт беруть на цих комітах з
  версією пакета як міткою, інакше пошук у найпоширенішій лінії (0.12) не знаходить уроків, бо один знімок несе
  лише найновішу мітку.
- **Довідник API всередині пакета npm** (paper: `dist/docs/classes/*.html`, власний шаблон JSDoc проєкту; сайт
  показує лише найновішу версію) — читач `npm-tarball-classdocs` з полями `versions`, `match`, `cite` і
  `skip_inherited`. Хеш рахують від перетвореного тексту, а не від HTML: сторінки сусідніх версій різняться
  розміткою довкола того самого тексту (349 сторінок, 153 різні тексти). Приклади, що є сторінками HTML з
  вбудованим скриптом, бере `ghcode-history` з `html_pages: true`.
- **Довідник dr.js: одна сторінка HTML на весь API** (Snap.svg `doc/reference.html`: меню на шістсот посилань і
  двісті блоків `<article id="Element.attr">`) — читач `ghdocs-history-drjs`: розділ на блок, внутрішні заголовки —
  рядками жирним. Рівень заголовка методу між версіями різний (`<h4>`, `<h3>`, `<h2>`), тож спільний читач HTML ділив
  би кожну версію по-своєму. Коли майже весь корпус — один документ, цілі `quality` пишуть розділами
  (`api-reference#paper-circle-x-y-r`): ціль-документ зараховує будь-який його розділ, і перший замір тут показав
  10 із 10, які нічого не означали.
- **Зміст у шапці YAML, а не в тексті сторінки** (svgo.dev: параметри плагіна з описами й типовими значеннями
  лежать у блоці `svgo:` файла `.mdx`, і сайт малює з нього таблицю) — читач `ghdocs-history-svgo` переносить блок
  у текст розділом «Parameters». `ghdocs-history` бере з шапки лише `title`, тому перш ніж довіритися джерелу на
  Docusaurus, одну сторінку відкривають на сайті поруч із її файлом: те, що сайт показує, а в тілі файла немає,
  береться із шапки чи з компонента. На рядку блоку, якого читач не розуміє, він зупиняється, а не пропускає
  параметр.
- **Перевірковий запит має бути тим, чим названий.** `ua_query` — лише кирилиця: один латинський ідентифікатор у
  ньому («viewBox») дає токен, і три перевірки `smoke` падають так, ніби в корпусі є кириличний текст.
- **Специфікація в кількох виданнях** (`svg`: SVG 1.1, знімок SVG 2 і чернетка редакторів SVG 2; модуль CSS як
  публікація W3C і як чернетка редакторів) — по джерелу на видання з його `version`, усі в одному записі `families`, а
  номери розділів лишаються тільки в назві документа. Нумерація у виданнях різна («Paths» — розділ 8 у SVG 1.1 і
  розділ 9 у SVG 2), і з номером у заголовку той самий розділ трьох видань займає три місця видачі з трьох. Читачі:
  `svg-chapters` для багатосторінкового видання, де назва розділу стоїть у `<h1>`, і `spec-html-edition` для однієї
  сторінки (`spec-html` з полями `version` і `prefix`).
- **Видання, зібрані різними інструментами, різняться друкарськими знаками, а не текстом** (чернетку SVG 2 збирає
  Bikeshed: назви елементів у `<code>` і друкарський апостроф там, де у знімку немає ні того, ні того) — перш ніж
  розраховувати на злиття фрагментів, незмінений розділ двох видань порівнюють через `diff`. Коли читач зняв позначки
  коду в рядку й випрямив апостроф, злилися 1 086 фрагментів, і перелік `versions` уривка тепер показує, де чернетка
  відійшла від публікації.
- **Формули MathML зникають мовчки**: спільні розбори HTML пропускають піддерево `<math>`, і від розділу про
  перерахунок параметрів дуги лишаються слова без формул. Перед вибором читача рахують `<math` на сторінках;
  `svg-chapters` і `spec-html-edition` записують формулу рядком тексту (`x_1`, `(a) / (b)`, `sqrt(...)`, матриця —
  рядки через «;»).
- **Адресу чинної чернетки редакторів беруть з титульної сторінки публікації** («Latest editor's draft»), а не за
  звичкою: svgwg.org віддавав копію чернетки SVG 2 на рік старішу за опублікований знімок, а жива чернетка лежить на
  w3c.github.io.
- **Один примірник на задачу, багато бібліотек** (`pdf-js`: 23 пакети npm для PDF у JavaScript) — коли питання
  починається із задачі і жодна бібліотека не закриває її сама. Кожен пакет дістає власний `version_prefix`
  («pdf-lib-1», «pdfjs-dist-6»): без нього лінія «4» означає з десяток пакетів одразу. У `ghdocs-history` такого поля
  немає, тому префікс пишуть просто в мітки `tags` («v0.21.0» → «pdfkit-0.21.0»). Карту «задача → бібліотека»
  записують у `prompts/search.txt`, і промпт велить моделі шукати без `version`, коли користувач називає задачу.
  Результат своїми словами нижчий за звичний (5 із 10): на одну задачу відповідають кілька бібліотек і ділять місця
  видачі.
- **README з пакета коштує цілого пакета у сховищі сирого.** `npm-tarball-files` завантажує тарбол кожної версії, і
  сховище сирого його зберігає: 30 версій `mupdf` і п'ять `pdfjs-dist` дали архів на 264 МБ. Перш ніж брати цей читач,
  підсумовують `dist.unpackedSize` версій; перевага — `npm-readme` (файл із репозиторію на коміті версії), а тарболи
  лишають для малих пакетів, для версій без коміту і для файлів, яких немає ніде, крім пакета (`.d.ts` з JSDoc як
  довідник API — тоді версії обмежують виразом `skip_versions`, що пропускає все, крім названих).
- **`folders: []` не означає «без тек»**: `ghdocs-history` тоді читає типову теку `docs`, і джерело, оголошене для
  семи файлів Puppeteer, принесло з собою весь верхній рівень `docs/`. До явного переліку `files` додають `exclude` на
  решту цієї теки, а після першого прогону дивляться перелік ключів документів.
- **API, записаний директивами Sphinx, а не заголовками** (довідник JavaScript MuPDF: `.. method::
  PDFPage.prototype.applyRedactions(...)`) — читач `ghdocs-history-jsdomain` робить з кожної директиви заголовок; із
  самим `sphinx: true` сторінка на 134 методи мала п'ять розділів, і жоден фрагмент не називав свого методу.
- **C API, довідник якого — заголовкові файли** (MuPDF: сторінки документації описують частину функцій, а опис кожної
  стоїть коментарем над її оголошенням) — читач `ghcode-history-ch`: розділ — група оголошень, відділена порожнім
  рядком; її коментар лягає звичайним текстом, оголошення — кодом, а назва — те, що група оголошує
  («fz_open_document()», «fz_document_drop_fn», «struct fz_page»). `ghcode-history` з `outline: true` ділить лише за
  коментарями Doxygen «/** … */»: половина заголовків MuPDF і всі заголовки до 1.17 мають звичайні «/* … */», і такий
  файл на 35 тисяч символів лишався одним розділом без жодної назви функції.
- **Підпис — не в заголовок** (PyMuPDF: `.. method:: get_text(option, *, clip=None, …)` усередині `.. class:: Page`) —
  читач `ghdocs-history-pydomain` називає розділ «Page.get_text()», а повний підпис ставить першим рядком тіла. Підпис
  між версіями міняється, і з ним у заголовку той самий метод різних версій діставав різні ключі розділу й займав у
  видачі кілька місць; із самим іменем версії зливаються в одне.
- **Сайт, що змінив макет між версіями** (MuPDF: `docs/tools/mutool-draw.rst` від 1.26, `docs/src/mutool-draw.rst` у
  1.22–1.25, `docs/manual-mutool-draw.html` раніше) — кожен макет беруть окремим джерелом, а імена тієї самої сторінки
  зводять до одного полем `slug_rewrite` у `config.json`; без нього одна сторінка займає у видачі три місця.
- **Рівні закладок PDF-книжки дивляться до першого прогону**: `depth` читача `pdf-outline` рахується від нуля. Для
  «MuPDF Explored» (частини, глави, розділи) `depth: 2` дав 227 документів по кількасот символів, `depth: 1` — 49
  глав. `engine: "pdfium"` прибрав лігатури («ﬁ», «ﬂ»), які pypdf лишав у кожному другому слові.
- **C API, довідник якого існує лише коментарями gtk-doc у коді** (libvips: сайт libvips.org/API збирається з
  коментарів над функціями й віддає лише три найновіші лінії) — читач `ghcode-history-gtkdoc`: кожен коментар
  «/** ім'я: … */» стає розділом з назвою функції («vips_resize()»), оголошенням, параметрами й описом; розмітка
  посилань gtk-doc і gi-docgen («@scale», «%NULL», «#VipsKernel», «[method@Image.shrink]») стає звичайними іменами.
  Читач читає кожен файл уже під час складання переліку, тому файл без таких коментарів документа не дає, а
  документ — це неповторний текст довідника, а не неповторний файл: із 3 517 неповторних файлів коду 18 ліній
  лишилося 1 272 документи. Друге читання файла бере його зі сховища сирого й мережі не питає.
- **Порівнюючи розкладку теки на різних тегах, друкуйте повні шляхи.** Проба, що вирізала «docs/» зі шляхів простою
  заміною, показала `docs/src/content/docs/api-resize.md` лінії sharp 0.34 як `src/content/api-resize.md`, і джерело
  для макета, якого ніколи не було, впало з «жодного дозволеного .md».
- **Посібник, що описує параметри списком означень, а не заголовками** (pandoc: у `MANUAL.txt` під одним заголовком
  «General writer options» стоїть близько сотні параметрів, кожен рядком-терміном «`--toc-depth=`*NUMBER*» з описом
  під ним) — читач `ghdocs-history-deflist` робить із кожного такого терміна розділ. У назві лишаються самі імена без
  значень («--toc-depth», «-f, -r, --from, --read»), а повний термін стоїть першим рядком тексту: запис значень між
  версіями міняється, і в назві він дав би одному параметрові кілька ключів. Той самий читач знімає із заголовків
  атрибути pandoc («{.options}») і ставить у заголовок повне ім'я з крапками з ідентифікатора («stringify
  {#pandoc.utils.stringify}» стає «pandoc.utils.stringify»). Поле `terms: false` лишає тільки другу частину: у
  довіднику Lua термінами записано параметри функцій.
- **Запит `smoke` мовою користувача не має містити жодного латинського слова.** `ua_query` «Як перетворити Markdown на
  PDF» провалив три перевірки одразу: індекс по словах тримає латинські літери, тож «Markdown» і «PDF» дали токени, і
  пошук знайшов документи там, де очікувався нуль.
- **Найновіша лінія — із зібраного сайту, старіші — з репозиторію** (pdf-python: pikepdf, Camelot, pyHanko і ще
  п'ять). Сайт Sphinx будує довідник API з рядків документації в коді, тож у теці документації лежать лише заглушки
  `automodule`, а повний довідник є тільки в зібраних сторінках: найновішу лінію бере `sphinx-html`, старіші —
  `ghdocs-history` на їхніх тегах, і найновішого тегу в другому джерелі немає. Два джерела називають ту саму сторінку
  по-різному («pikepdf-topics-pages» і «pikepdf-docs-topics-pages»): правило `slug_rewrite` і запис `families` у
  `config.json` роблять із них один розділ, інакше кожна відповідь показує сторінку двічі (у pdf-python так зведено
  257 фрагментів).
- **Релізи, які автор позначає попередніми, дають порожнє джерело.** Кожен реліз pyHanko на GitHub має `prerelease:
  true`, бо бібліотека досі 0.x, а `ghreleases-pattern` попередні релізи відсіює, тож перелік упав з повідомленням
  «жодного релізу з тегом за `tag_pattern`». Перш ніж оголошувати джерело, треба глянути на поле `prerelease`; коли
  його мають усі релізи, журнал змін беруть із сайту.
- **Дзеркало без тегів закріплюють комітом.** Дзеркало ReportLab на GitHub перестало ставити теги на версії 3.5.0.
  Кожна пізніша версія — це останній коміт дзеркала на день, коли PyPI опублікував цю версію
  (`/commits?until=ДАТА&per_page=1`), і хеш коміту стоїть у `tags` на місці тегу.
- **Не зупиняти й не чекати процес за виразом, який є у власному рядку команди.** `pkill -f "engine --instance X"`
  вбиває оболонку, що його виконує, а `until ! pgrep -f …` ніколи не закінчується, бо вираз — частина рядка команди
  цієї оболонки. Вираз пишуть із квадратною дужкою (`pgrep -f "[e]ngine --instance X"`) або беруть PID.
- **Сайт на шаблоні Tailwind UI Protocol у репозиторії** (docs.uploadthing.com: теги `<Property name type since>`,
  `{{ tag, since }}` після заголовків, `docsMetadata({ title })`) — `ghdocs-history` з `protocol_mdx: true`: опція
  виходить з іменем, типом, типовим значенням і версією появи, заголовок — «createUploadthing (function, since 5.0)» без
  лапок коду, тож `title_match` упізнає його як ідентифікатор («як модель» 9 → 10 із 10 на `onUploadComplete`). По
  джерелу на мінорну з її останнього тегу; коли сайт переїхав між фреймворками (Nextra `docs/src/pages/x.mdx` → App
  Router `docs/src/app/(docs)/x/page.mdx`), `slug_rewrite` зводить обидва ключі до одного імені.
- **Десятки тегів однієї теки документації** (`payload`: `docs/` на останньому тезі 163 мінорних) — одне джерело
  `ghdocs-history` на мажор з тегами всіх його мінорних у `tags`, найновіший першим, а не джерело на тег: файл,
  що трапився в кількох тегах одного джерела, читач тягне один раз, — 2956 завантажень замість ~18 000 (п'ять годин
  при 0,3 с). Найновіший тег першим, бо з нього читач бере адресу файла.
- **Сайт, що тримає кожну версію текою одного коміту** (kafka.apache.org на Hugo: `content/en/07` … `content/en/44`)
  — по джерелу на теку з її `version`, усі в одній групі `families`; дерево однієї теки —
  `trees/SHA:content%2Fen%2F41?recursive=1` (риски закодовано). Сторінки, що лише називають згенерований HTML
  шорткодом (`include-html` таблиць конфігурації), дістають його вставленим так, як це робить шаблон сайту, інакше
  сторінка — одне речення. Тека версії з'являється до випуску: брати її лише тоді, коли є стабільний тег.
- **Найдовший уривок після першого збирання** — дешева перевірка читача: відсортувати `index/passages.json` за довжиною
  тексту. Уривок на сотні тисяч символів — це блок коду, що не закрився: у Kafka 2.5 HTML зіпсовано на самому сайті
  (`<code><code></code>` без `<pre>`), і вся сторінка протоколу ставала одним уривком.
- **Приклади коду, які сайт вставляє під час збирання** (docs.nats.io: `<div class="nats-example" data-type=…>`, що їх
  заповнює `scripts/fetch-examples.js` з репозиторіїв клієнтів), у тексті сторінки відсутні. Примірник сервера бере
  прозу; приклади тієї мови, що потрібна родині, ідуть у примірник клієнта — з теки, яку називає скрипт збирання
  (`docs-io-nats-examples/` nats.js). Живий `.md` такого сайту повторює кожен приклад вісьмома мовами — тому сторінки
  беруться з репозиторію, а не з сайту.
- **Документація у форматі Snooty rST** (MongoDB: посібник сервера, mongosh, Database Tools, драйвери) — читач
  `snooty-history`: сторінки `.txt`, `include`/`literalinclude`/`sharedinclude` (спільні вставки з
  `10gen/docs-shared`), вкладки обох записів, YAML-кроки й витяги старих гілок, константи `{+x+}` із `snooty.toml` і
  `conf.py`, підстановки з вкладеними значеннями, об'єктні директиви заголовками. Залишки шукати переписом корпусу (`|x|`, `{+x+}`, `:ref:`,
  сирі спани) і правити читач до нуля; що лишається — літеральні блоки, де розмітка справді сира.
- **Великий репозиторій документації не тягти мережею**: голий клон (`git clone --bare`) і засів сховища сирого
  інструментом `tools/seed_snooty_store.py --instance <домен> --clone owner/repo=шлях` — кожен blob за його sha під
  адресою raw.githubusercontent.com (мапа sha → адреса поруч зі сховищем), лише гілки й теки з `sources.json`;
  мережею — лише дерева гілок через API; далі `build` без мережі (32 тисячі сторінок за 12 хвилин замість семи
  годин). Blob, однаковий у 20 гілках, лежить один раз.
- **Tarball пакета з областю** (`@types/mongodb`) реєстр віддає за адресою з літеральною «/» (`/@types/mongodb/-/…`),
  а не з `%2F`: обидві форми мають бути у `within`, інакше всі версії «без файла». Пакети DefinitelyTyped, `@nestjs/*`
  і прекомпільовані (`@mongodb-js/zstd`) README у tarball не кладуть: для типів брати `index.d.ts` (`kind: types`),
  решту джерел README прибрати.
- **Сайт, зібраний із теки `docs/` самого репозиторію коду** (docs.ollama.com з `docs/*.mdx` `ollama/ollama`):
  джерело сайту й історія теки дають чинну сторінку двічі під різними ключами (`faq` і `docs-faq`), і вона забирає два
  місця з п'яти. `slug_rewrite` `^docs-` → `` і один запис `families` для обох джерел згортають їх в одне місце;
  однакові тексти зливаються в один фрагмент.
- **Код Go чи Python**: поле `outline` читача `ghcode-history` переліком мов (`["go"]`, `["python"]`) ділить файл за
  оголошеннями верхнього рівня разом з коментарем над ними (у Python — і методи класу, варіанти `@overload` — одним
  розділом). `outline: true` лишається з колишнім змістом для вже звірених примірників.
- **Родина з трьох і більше примірників**: один ланцюжок важких кроків на ніч (вектори по черзі, за кожними — smoke і
  quality), звіти за таймером тривають, поки ланцюжок живий. `ua_query` у `checks.json` — суто кирилицею (латинське
  слово ламає перевірку), а пробна версія — лінія (`"9.11"`), не повна версія, коли ліній понад сотню.
- **Монорепозиторій, де пакети тегують власні випуски** (js-contrib: 3 396 тегів 78 пакетів на 145 комітах;
  Collector: 7 094 теги модулів на 195): ключ у `tags` — повний SHA коміту випуску, тож дерево тягнеться раз на коміт,
  а кожен пакет — окремими джерелами лише зі своїми випусками й міткою зі своєю назвою (`instrumentation-pg-0.55.0`);
  інакше README дістає версії сусідів по коміту. Знятий з `main` пакет бере журнал змін із коміту свого останнього
  випуску.
- **Код і тести сотень випусків**: десятки тисяч редакцій файлів, мережею по одному — години. `./df <домен> list` бере
  дерева через API, `tools/seed_git_store.py --clone власник/репо=шлях` кладе кожен blob голого клона у сховище сирого
  під тією адресою, яку попросить читач, і `build` іде без мережі (35 тисяч файлів за секунди; клон
  `--filter=blob:none` докачує лише відібрані blob-и).
- **Шапка Hugo в коментарі HTML** («`<!--- Hugo front matter … --->`» нагорі кожного файла специфікацій
  OpenTelemetry з 2023 року): поле `lead_comment` читача `ghdocs-history`, інакше назвою стає ім'я файла, а з
  `passage_context` воно ще й іде в кожен вектор. Перед `vectors` подивіться на перший рядок записаних документів.
- **Документи, що переїхали в інший репозиторій** (семантичні домовленості: зі специфікації у власний репозиторій на
  1.21, потім `database/` → `db/`): `slug_rewrite` виводити з назв документів, лишати лише пари, що ніколи не
  співіснували в одній версії, і обидва джерела — в один запис `families`; тоді стара редакція перестає забирати перші
  місця в нової.
- **Якість.** Друга десятка `quality` («як модель»: запити назвами самої документації, як велить писати промпт) —
  головна мета: 10 із 10. Цілі доповнюють лише справжніми відповідями. Ціль мусить бути розділом із власним текстом:
  документ із самої шапки розділом не знаходиться. `ua_query` — суто кирилицею, без цифр і латиниці.
- **Архівний режим** — коли текстам не місце в теці (ліцензія, розмір):
  `tar --sort=name -czf <архів>.tar.gz -C instances/<домен> corpus raw` (`--sort=name` ставить подібні редакції
  сторінок поруч, і gzip стискає корпус із багатьма редакціями приблизно вдвічі краще); розпакувати в окрему теку й
  звірити з диском; лише тоді видалити файли `.txt` і `raw/`, стиснути `index/passages.json` у `passages.json.gz` і
  закомітити паспорт і кеш. Чинний архів у примірника один; перед оновленням його розпаковують назад.
- **Косметичні правки читача**, що майже не міняють результат, чекають наступного оновлення примірника, а не
  окремого перекачування.
- **Книжки й сторінки** цитують як назву, автора, видавництво й рік найновішого видання.
- **Звіт про примірник** закінчується командами підняти й записати сервер: `./df <домен> serve` і `claude mcp add …`
  і для WSL, і для Windows — Claude Code тримає там окремі налаштування.
- **Набір тестів у JSON** (JSON-Schema-Test-Suite: у файлі — масив груп «схема + екземпляри з позначкою valid чи
  invalid»): узятий кодом, файл ріжеться за довжиною посеред схеми. Читач `json-test-suite` робить кожну групу
  розділом з описом-заголовком. Та сама група лежить у теці кожного випуску; `variant_pattern` за префіксом теки
  згортає копії в одне місце видачі.
- **Одна специфікація в кількох випусках** (JSON Schema draft-03 … 2020-12 з архіву IETF): `ietf-text` з полем
  `version` на кожне джерело. Видання -00 і -01 одного випуску мають спільні ключі розділів, і однакові розділи
  зливаються в один фрагмент з обома виданнями.
- **Позначка в заголовку** (VuePress `### unevaluatedProperties <Badge text="NEW: draft 2019-09" />`) стає рядком під
  заголовком, а не його частиною: інакше випуск, що додав позначку, дає розділу новий ключ, і редакції перестають
  зливатися. Огорожа коду з відступом закривається разом із пунктом списку, як у markdown-it: один зайвий «```»
  інакше робив кодом пів сторінки.
- **Довідка в XML зі вставками** (LibreOffice `.xhp`: `<embed href="файл#id">`, `<embedvar>`): сторінку збирають зі
  вставками того самого тегу, а її редакцію рахують з відбитків вставлених елементів, не цілих файлів. Файл-збірник
  рядків меню міняється з кожним випуском, і відбиток файла давав би нову редакцію сотням незмінних сторінок. Читач
  `ghdocs-history-xhp`.
- **Репозиторій, чиє дерево GitHub віддає обрізаним** (`LibreOffice/core`, понад сто тисяч файлів): дерево беруть
  потеково (`git/trees/<тег>:<тека>?recursive=1`, поле `roots`), а локально — частковий клон лише потрібних тегів:
  `git fetch --depth=1 --filter=blob:none origin refs/tags/<тег>:refs/tags/<тег>` — 35 МБ дерев замість гігабайтів;
  `tools/seed_git_store.py` докачує лише відібрані blob-и.
- **Читач, що читає сторінки вже під час переліку** (вставки, редакції з відбитків), не проганяють через `list`:
  сховище, засіяне з клону, не має валідаторів, і `list` тягнув би кожну сторінку мережею вдруге. Дерева тегів кладе
  `seed_git_store.py --trees`, далі — `build` без мережі.
- **Довідник API, згенерований з IDL** (UNO, з якого збирають api.libreoffice.org): файл ділиться на розділ на член,
  опис з коментаря — поруч з оголошенням; поділений за довжиною, він відривав опис методу від його імені.
- **Вікі MediaWiki** беруть через `?action=render`: шаблони розгорнуто, меню й посилань «edit» немає; навігацію
  нагорі змісту відрізає поле `start`.
- **Сторінки man в AsciiDoc** (Tesseract `doc/*.asc`: заголовки підкресленням, списки означень `'FILE'::`, буквальні
  блоки `....`, `<<ЯКІР,…>>`): читач `ghdocs-history-asciidoc`. Кожен термін списку означень — опція, параметр, код
  мови — стає підрозділом, а тип і змовчання — першим рядком тексту, не заголовком: жирними рядками всередині довгого
  OPTIONS, поділеного за довжиною, `--oem` не знаходився зовсім.
- **Сайт Sphinx, переписаний у MyST Markdown** (OCRmyPDF з 16.0: `:::{note}`, `:::{list-table}`,
  ```` ```{eval-rst} ````, `` {issue}`…` ``): читач `ghdocs-history-myst` разом із полем `sphinx` для `.rst` старих
  тегів. Файл нотаток випусків, що росте з кожним тегом, беруть один раз із найновішого тегу, а його копії в кожному
  тезі виключають.
- **`ghdocs-history` з `folders: [""]`** бере лише файли кореня навіть із `recursive`: вкладені теки (`tess3/`,
  `tess4/`) перелічують у `folders` поіменно. Це видно в `list` — рахуйте документи по теках.
- **Багато інструментів в одному примірнику** (doc-tools: poppler, ImageMagick, Ghostscript, qpdf, ExifTool і їхні
  обгортки): кожна мітка версії — з назвою інструмента (`poppler-26.10.0`, `imagemagick-7.1.1-47`, `ubuntu-24.04`).
  Інакше `version: "10.0"` змішує Ghostscript 10.0 з qpdf 10.0.
- **Проєкт на GitLab без дзеркала на GitHub** (poppler на gitlab.freedesktop.org): читач `gitlab-history` — названі
  теки кожного тегу через API GitLab за числовим id проєкту, документ на пару «шлях, blob»; тег без теки нічого не дає.
- **Сайт, що лежить у репозиторії готовим HTML** (ImageMagick `www/`, Ghostscript `doc/*.htm`, ExifTool `html/`): читач
  `ghdocs-history-html` з `start`/`end` для кожної епохи сайту, `drop` для реклами, скриптів та іконок SVG (їхній
  `<title>` «Twitter» інакше ставав назвою сторінки) і `title_strip`. Сторінки, що міняються раз на кілька випусків,
  беруть з останнього тегу кожної лінії, а не з кожного тегу.
- **Журнали змін десятка форматів**: читач `changelog-regex`, заголовок запису — вираз у `sources.json` з групами
  `v` і `d`. Сторінки man у mdoc (`file`) ідуть через `ghdocs-history-roff`; кожна опція розділу OPTIONS — підрозділ:
  сорок опцій одним фрагментом ховали `--mime-type`.
- **Сайтмап, де `<loc>` — голі шляхи** (gvisor.dev, Jekyll без `site.url`: `<loc>/blog/2023/06/27/directfs/</loc>`):
  `sitemap-html` порівнює `<loc>` з `within` як рядок, і не проходить жодна сторінка. Читач `sitemap-html-rel` спершу
  робить з кожного `<loc>` повну адресу відносно самого сайтмапа й лишає завершальну риску: голий хост без неї білий
  список не впізнає як сторінку сайту.
- **Розмітка, якої не знає звірений спільний читач** (`[TOC]` і теги Liquid Jekyll у `g3doc` gVisor, шапки TOML `+++`
  Hugo в архівному gvisor-website): тонкий модуль викликає `ghdocs_history` через обгортку контексту, чий `text()`
  чистить кожну сторінку `.md` до розбору (`ghdocs-history-jekyll`, `ghdocs-history-toml`). Нове поле в спільному
  читачі — ризик зсуву в кожному вже зібраному на ньому примірнику; з обгорткою їхні корпуси лишаються ті самі байт у
  байт.
- **`site` — лише для файлів, які сайт ще показує**: поле `site` читача `ghdocs-history` перелічує файли найновішого
  тегу поіменно, а не ловить усе виразом `g3doc/(.*)\.md`. Сторінка, що переїхала чи зникла
  (`g3doc/checkpoint_restore.md` 2019 року), і файл, якого сайт не показував (пропозиції, README прикладів), тоді
  цитують свій blob на GitHub у своєму тезі, а не мертву адресу сайту.
- **Довідник пакетів Go з pkg.go.dev** (netstack gVisor, `gvisor.dev/gvisor/pkg/tcpip`): читач `pkgsite` бере сторінку
  кореневого пакета й кожен підпакет із її таблиці «Directories»; документ — пакет з розділами Overview, Constants,
  Variables, Functions і Types, кожне оголошення — блоком коду Go, методи — підрозділами. Посилання на підпакети
  несуть у шляху `@<версія>` — її знімати: тоді один префікс `within` покриває всі, а посилання не старіють щодня.
  pkg.go.dev пригальмовує частих клієнтів відповіддю 429: читач тримає власну паузу (поле `pause`, типово 1,5 с), а
  `pause_sec` примірника для GitHub лишається нуль. Модуль без тегів показує псевдоверсію (`0.0.0-<час>-<коміт>`):
  його документи не мають версії випуску, і промпт мусить казати «шукати без версії».
- **Власний опис пакета з репозиторію APT** (`runsc` gVisor): читач `apt-packages` читає індекс `Packages` кожної
  архітектури (`dists/<набір>/<компонент>/binary-<архітектура>/Packages`) — документ на пакет з полями керування
  кожної архітектури й довгим описом. Такий репозиторій зазвичай тримає лише останню версію, тож джерело відповідає на
  «що сьогодні ставить `apt-get install`» (номер, розмір, контрольні суми), а не на історію; історія — з тегів.
- **Довідник, де записи API — директиви Sphinx домену Python** (тека `Doc/` CPython: `.. function:: dumps(…)` під
  `.. module:: json`): без заголовка на кожен запис сторінка лишається кількома довгими розділами, а імені `json.dumps`
  у тексті немає ніде. Поле `python_domain` читача `ghdocs-history` дає кожній функції, класу й методу заголовок із
  повним іменем, а сигнатуру ставить під ним кодом. Без цього поля запит із назвою функції повертає довгий вступ
  сторінки, а не саму функцію. Те саме поле читає шапку PEP і файли випусків `Misc/NEWS.d`.
- **Журнал випуску, що лежить у багатьох пізніших тегах** (файл `Misc/NEWS.d/3.7.0.rst` є і в тегах 3.8–3.15): поле
  `path_version` бере версію з імені файла. Без нього журнал 3.7.0 рахувався б документом версії 3.15.
- **Швидше завантаження блоками:** на кожне незалежне джерело запускають окремий процес `refresh`; файли лягають у
  спільну теку `corpus/`, а `manifest` потім зводить їх докупи. Одне джерело `ghdocs-history` за тегами не ділять:
  однаковий текст файла в кількох тегах став би кількома документами. Python у чотирьох блоках завантажився за 55 хвилин,
  а одним процесом ішов би близько двох годин.
- **Сайт Sphinx, що викладає кожну версію окремою текою** (docs.nvidia.com: `…/container-toolkit/1.20.1/`, `…/1.6.0/`):
  перелік версій (`versions1.json`) називає лише кілька найновіших — теки перебирають за номерами тегів репозиторію
  (`index.html` відповідає 200 чи 404). Читач `sphinx-html`: одне джерело з `{version}` в `url` і переліком `versions`;
  сторінки версії — обхід посилань `.html` від її стартової сторінки в межах її теки, бо набори сторінок різних років
  різні. Він знімає якорі заголовків (`#`, у старій темі — значок шрифту U+F0C1), бере мову коду з класу обгортки
  (`highlight-console`), підписує вкладки (sphinx-tabs тримає їхні назви в `<button>`, які розбір HTML викидає), кладе
  рядок таблиці в один рядок і вирізає `toctree`. Однаковий текст сторінки кількох версій — один документ з усіма ними.
- **Одне джерело `sphinx-html` багатьох версій, завантажене блоками** (scikit-learn.org: двадцять тек 0.15–1.9, близько
  18 тисяч сторінок). Якщо назавжди поділити його на кілька джерел, незмінна сторінка двадцяти версій стане двадцятьма
  документами. Натомість оголошують тимчасові джерела, кожне з частиною `versions`, і для кожного блоку запускають окремий
  фоновий `list <id>`. Читач читає кожну сторінку ще під час переліку, тому `list` наповнює сховище сирого й нічого не пише
  в корпус. Потім повертають одне джерело й виконують `build <id>` без мережі. Двадцять версій чотирма блоками зайняли 70
  хвилин. Сторінка без `<h1>` зупиняє перелік. У scikit-learn це заглушки-переадресації (`documentation.html` →
  `index.html`) і зміст посібника старої теми (`user_guide.html` 0.16). Поле `skip_untitled: true` не робить із них
  документів, але посилання з них усе одно йдуть в обхід. Теки програм, як-от JupyterLite `lite/`, виключають полем `exclude`.
  Блоки годяться для сайту без обмеження частоти запитів: scikit-learn.org на GitHub Pages витримав чотири. Read the Docs
  рахує запити за проміжок часу. Три процеси з паузою в секунду працювали без відмов 11 хвилин, шість за кілька хвилин
  отримали «429», і після цього «429» отримували навіть два. Один процес із паузою в секунду потім пройшов годину без
  жодної відмови (optuna). Тож на Read the Docs працюють одним процесом. Перед тим як оголосити версію, перевіряють, що її
  стартова сторінка відповідає 200: версія, яку Read the Docs називає активною, буває без збірки (Optuna v3.1.1 і v3.0.6
  відповідають 404). Архів `htmlzip`, який пропонує Read the Docs, — це збірка `singlehtml`, одна сторінка на всю версію, і
  обхід він не замінює.
- **Довідник API numpydoc у новій темі Sphinx** (statsmodels.org 0.10–0.15): тип параметра стоїть в окремому
  `<span class="classifier">` одразу за назвою, без розділювача. Тому під час вилучення тексту назва й тип зливаються в одне
  слово («seasonal_orderiterable»), і пошук за назвою параметра сторінки не знаходить. Поле `sphinx-html`
  `param_types: true` ставить між ними « : », як це робить стара тема. Коли повільний сайт обмежує швидкість часом
  відповіді, а не паузою, один блок на кожну версію швидший за кілька великих блоків: дев'ять версій statsmodels.org
  дев'ятьма блоками зайняли близько двох годин, а чотирма блоками тривали б близько десяти.
- **Книжка PDF без закладок, чий зміст називає глави** (LumiTraders, ICT 2022 Mentorship, 407 сторінок): `pdf-outline`
  ріже таку книжку на шматки по `chunk_pages` сторінок з назвою «pp. N–M», і з назви не видно, про що документ. Поле
  `page_titles`, об'єкт «сторінка PDF (з 1) → назва глави», починає документ на кожній названій сторінці, і документ триває до
  наступної названої; сторінки перед першою назвою не беруться. Номери беруть зі змісту книжки з поправкою на передні сторінки
  (там: сторінка PDF = сторінка книжки + 3) і звіряють кілька глав за їхніми першими рядками.
- **Журнал, де зміни випуску записано під його передрелізами** (NVIDIA: «## v1.19.0» каже лише «Promote v1.19.0-rc.7
  to v1.19.0», а зміни — під «## v1.19.0-rc.1» … «-rc.7»): `skip` для `-rc` лишив би від випуску один рядок, а
  документів «1.19.0-rc.3» фільтр «1.19.0» не знаходить. Читач `changelog-prerelease` робить документ на сталий
  випуск, а його передрелізи — розділами; файл беруть один раз, із найновішого тегу.
- **Репозиторій APT, що тримає всі версії** (nvidia.github.io/libnvidia-container: 28 версій кожного пакета, від
  найстарішої): `apt-packages` бере назву з першого запису й назвав би найстарішу версію тією, що ставить
  `apt-get install`. Читач `apt-packages-versions`: найновіша — за номером, розділ «Versions» із залежностями кожної,
  мітки без ревізії Debian (`1.20.1-1` → `1.20.1`) і відбір `packages`.
- **Один файл — одне джерело.** Код команд усіх тегів і повний код найновішого тегу перетинаються в цьому тезі: з
  джерела найновішого тегу виключають те, що вже бере джерело всіх тегів (`^cmd/.+(?<!_test)\.go$`), інакше той самий
  файл стає двома документами під двома ключами й забирає два місця видачі. Так само модуль Go без пакета в корені на
  pkg.go.dev: корінь `pkgsite` — справжній пакет (`pkg/nvcdi`), решта публічних пакетів — у `pages`.
- **Порахувати фрагменти за джерелами до `vectors`.** Довідник API, що на кожній сторінці ендпоінта розгортає всі
  вкладені типи (platform.claude.com: `messages/create` — 140 КБ, а редакції Python і TypeScript повторюють його своїм
  синтаксисом), дав дві третини з 92 тисяч фрагментів; при п'яти фрагментах за секунду це п'ять годин векторів. Кеш
  `index/passages.json` з'являється раніше за першу точку: згрупувати його за джерелами, назвати користувачеві
  години, узгодити склад і лише тоді запускати. Сторінки, яких немає ні в `llms.txt`, ні в `sitemap.xml`, але є на
  сторінці-змісті в markdown (вкладені пункти, посилання від кореня сайту), бере читач `md-index`.
- **Зошити Jupyter** (claude-cookbooks): читач `ghdocs-history-ipynb` — клітинки markdown як є, код блоками мови
  зошита, з виводу лише текст, обрізаний до `output_chars`; картинки й HTML виводу відкидаються (з 22 МБ зошитів —
  2,6 МБ тексту). У `extensions` має бути `.ipynb`.
- **Репозиторій, що змінив вигляд тегів** (TypeScript SDK `v0.12.3` → `sdk-v0.12.4`, C# SDK `v11.0.0` →
  `Anthropic-v12.0.0`): перед оголошенням згрупувати теги за частиною до номера, інакше перші версії випадають. У
  монорепозиторії голий префікс `v` у `ghreleases-stable` ловить і `vertex-sdk-v…`: брати `v0.` з `version_prefix`
  `typescript-0.`.
- **Дві пастки читачів репозиторію.** `exclude: ["/"]` відкидає кожен шлях з текою, зокрема названий у `files` файл
  з підтеки (`packages/aws-sdk/README.md`) — виключати треба типове `^docs/`. `ghexamples` бере лише проєкти з
  `package.json`; приклади окремими файлами йдуть через `ghcode-history` чи `ghcode-history-ts` з
  `include: ["^examples/…"]`.
- **Сайт, що показує код мовою, яку вибрав читач** (docs.stripe.com: markdown-двійник сторінки віддає одну мову за
  `?lang=`): документ один на сторінку — текст один раз, під кожним розділом код інших мов з підписом (читач
  `stripe-md`). Документ на кожну мову повторив би текст сторінки сім разів і в індексі, і у векторах. Навіть так код
  зробив сайт шістьма десятими зі 114 тисяч фрагментів, а такі сторінки рахуються у вектори десь по п'ять фрагментів
  за секунду проти дев'яти для довідника API: години оцінювати за швидкістю кожного роду джерел, а не за однією
  середньою.
- **Сторінка, що є лише переліком варіантів** («This article has multiple variants»: Checkout чи Elements, iOS чи
  Android): замінити її варіантами, кожен — документ з назвою за підписом (`variants: true`). Сайтмап може нести
  сторінку двічі, звичайною адресою і з `.md`: адресу зводити до одного вигляду до того, як прибирати повтори.
  Сторінка, що падає під час складання переліку, має валити лише свій документ — один 404 коштував цілого переліку
  на 26 хвилин.
- **Тисячі тегів і кілька відомих файлів** (SDK Stripe: понад шість тисяч стабільних тегів проти п'яти тисяч звернень
  API за годину; дерева stripe-ios і stripe-java GitHub обрізає): файли брати напряму з raw.githubusercontent.com,
  що не витрачає ліміту API, — читач `ghraw-history`. Де SDK має сотні мінорних ліній, брати останній тег кожної.
- **Фрази, які `smoke` шукає в промптах** (`description_phrases`), порівнюються дослівно, з переносами рядків:
  переносячи рядки `prompts/search.txt`, тримати кожну з них в одному рядку («point by point», розірване
  переносом, провалило `smoke`).
- **Сайт документації, який DocFX збирає з відкритого репозиторію** (learn.microsoft.com: AspNetCore.Docs,
  AspNetDocs): читати джерело, а не сайт. Сайт малює сторінку JavaScript-ом і показує лише найновіші редакції, а
  репозиторій тримає кожну редакцію за монікерами (`monikerRange`, `:::moniker range`), з вставками й прикладами коду,
  частина яких — із сусідніх репозиторіїв (`~/../AspNetCore.Docs.Samples`), — читач `docfx`. Редакції, яких у
  джерелі вже немає, брати з останнього коміту, де їхні монікери ще були (ASP.NET Core 1.0–2.2 і 3.0). HTML-коментарі
  прибирати до розгортання вставок: вставка, що згадує саму себе в коментарі, зациклювалась.
- **Довідник API з самих пакетів** (.NET): пакет NuGet несе поруч зі збіркою XML-документацію — той текст, з якого
  згенеровано learn.microsoft.com/dotnet/api, — і пакет кожного випуску описує саме той випуск: читач
  `nuget-xmldoc`, `ref/` раніше за `lib/`. Типи спершу порахувати: внутрішні простори імен і класи ресурсів
  (`.Internal`, `CoreStrings`) дали близько десяти тисяч фрагментів без змісту (`exclude_types`); пакет без XML не
  дає нічого і йде з `sources.json`.
- **Продукти з власною нумерацією** (класичний ASP.NET: MVC 5.2, Web API 5.3, SignalR 2.4, Katana 4.2 в одному
  примірнику з ASP.NET Core 10.0): версія несе назву продукту префіксом (`mvc-5.2`; `version_prefixes` у
  `nuget-package`), а пакети з власними номерами (OData, SystemWebAdapters) не входять у джерела ліній, інакше OData
  8.x потрапляє в ASP.NET Core 8.0. Файл репозиторію без front matter бере назву з першого заголовка
  (`title_from: "heading"` у `ghdocs`); вбудований чужий код (googletest у `src/`) відрізає `exclude`. Посібники
  старих випусків у теках `older-versions*` поряд з новими дістають лінії за шляхом (`path_versions` у `docfx`):
  інакше посібник SignalR 1.x виходить вище за свого двійника 2.x, а пошук з версією не бачить жодного.
- **Монікери DocFX без номера версії** (learn.microsoft.com/sql: `sql-server-ver16`, `sql-server-linux-ver15`,
  `azuresqldb-current`, `fabric`): порядок версій продукту з імені не прочитати, тож поле `monikers` читача `docfx`
  дає його переліками, по одному на продукт, як їх показує `learn.microsoft.com/api/familyTrees/bymoniker/<монікер>`;
  `moniker` може бути переліком (редакція «SQL Server 2022» — те, що сайт показує і для `sql-server-ver16`, і для
  `sql-server-linux-ver16`). Монікери сторінки — її власний `monikerRange`, інакше останній збіг шаблону
  `build.fileMetadata.monikerRange` у `docfx.json`, інакше `moniker_range` групи, мінус `exclude_monikers`; шапка
  сторінки перемагає шаблон теки. Звірте правило із сайтом до завантаження: кожна сторінка несе
  `<meta name="monikers">` (64 випадкові сторінки — 64 збіги).
- **Версія, яку сайт уже прибрав** (SQL Server 2016 після кінця підтримки): у частковому клоні
  (`--filter=blob:none --shallow-since=…`) порахувати файли, чиї вирази монікерів її називають, на комітах першого
  батька гілки публікації; число стоїть рівно, а тоді падає з PR «Retire … monikers». Редакція — з останнього коміту
  перед цим PR, з `link: "github"`.
- **Редакції тих самих сторінок за продуктом** (Azure SQL Database, Managed Instance, Synapse, Fabric): спершу
  заміряти. Кожна редакція — тисячі документів, але текстом різняться близько сотні сторінок; однакові розділи
  одного запису `families` зливаються, і 85 тисяч документів десяти редакцій дали близько 120 тисяч неповторних
  фрагментів. Неповторні фрагменти рахувати потоковим скриптом до `vectors` — кількість документів про години мало
  що каже.
- **Величезний репозиторій DocFX — з клону**: `tools/seed_git_store.py` кладе текстові blob-и коміту, дерево у вигляді
  відповіді API і файли залежних репозиторіїв, на які сторінки посилаються «~/../<тека>/…» (неглибокі часткові
  клони за SHA коміту, `git fetch --depth=1 --filter=blob:none origin <sha>`); далі `build` пише 86 тисяч документів
  за хвилини. Залежні репозиторії (`repos`) закріплювати на комітах; приватні (`reusable-content`) лишаються поза
  примірником, і їхні вставки випадають.
- **Репозиторій, чиє повне дерево GitHub обрізає** (SupportArticles-docs): дерево однієї теки,
  `git/trees/<коміт>:support/sql?recursive=1`; `docfx` доповнює шляхи назад до кореня.
- **Сторінки YAML**: брати `YamlMime:FAQ` (питання — розділами; розділ «Ignored» сайт показує без заголовка),
  лишати Landing, Hub, змісти й переліки варіантів — там самі посилання (`yaml_pages: true`).
- **Передрелізи зі звичайним тегом** (mssql-jdbc публікує превʼю як `v13.5.1`, позначка лише на GitHub): поле
  `stable: true` читача `ghreleases`. У журналі змін група версії `changelog-regex` хай захоплює слово «Preview», а
  `skip` його відкидає — інакше запис превʼю приклеюється до сталого над ним.
- **Варіанти збірки в номері версії Maven** (`13.6.1.jre8`, `13.6.1.jre11`): поле `variant` читача `pkg-registry`,
  інакше кожна версія рахується передрелізом.
- **Теги образу контейнера** (`mcr.microsoft.com/v2/<образ>/tags/list`): читач `registry-tags` — документ на лінію
  (рік SQL Server) з CU, GDR і варіантами ОС за номером, а не за абеткою (`CU10` перед `CU2`).
- **Вектори: години вирішує порядок у пачці.** Модель доповнює кожну пачку з 32 фрагментів до найдовшого; у sql-docs
  майже кожні 32 фрагменти підряд мали один на 300–512 токенів, і за тієї самої середньої довжини, що в aspnetcore
  (155 токенів проти 139), вектори йшли 4,7 фрагмента за секунду замість 13. `server/setup` тепер рахує їх від
  коротких до довгих (×2,3 на процесорі, вектори ті самі до біта). З відеокартою NVIDIA `fastembed-gpu` і
  `onnxruntime-gpu[cuda,cudnn]` у власному venv примірника вмикають CUDA в `common/embed.py` (~500–800 фрагментів за
  секунду на RTX 2070 у WSL, косинус із процесорними ≥ 0,99999); venv зі звичайним `onnxruntime` цієї гілки не бачать.
- **Обхід тисяч сторінок** (`learn-archive`): сторінка, що переадресовує за межі білого списку, мусить падати сама,
  а не валити весь перелік (архів 2014 упав після тисячі сторінок). Поле `workers` тягне хвилю з N адрес черги разом
  і розбирає по черзі, тож перелік той самий до байта; `trust_store` (день) після перезапуску бере відповіді, що вже
  лежать у сховищі сирого, без звернення — потім його прибрати, інакше оновлення вже не побачить сайту.
- **Набір DocFX без монікерів** (learn.microsoft.com/ef: dotnet/EntityFramework.Docs): сайт показує одну редакцію,
  тож версії — знімки репозиторію: останній коміт `main` за тиждень після появи `x.y.0` у NuGet (у ці дні
  документацію доводять до випуску), посилання — на файли коміту в GitHub. Сайт, що до DocFX жив в іншому форматі
  (Sphinx до 31.10.2016), бере першу редакцію з першого коміту в новому форматі. Сторінки прев'ю наступного мажора
  виключають з усіх знімків: тижневий знімок останнього випуску вже може їх нести.
- **Код C# багатьох ліній**: `outline: ["csharp"]` у `ghcode-history` — член разом із `///` і атрибутами є розділом,
  тож незмінний метод сусідніх ліній — один фрагмент. Рахувати після поділу: код і тести efcore чотирнадцяти ліній —
  224 тисячі фрагментів (дві третини примірника), сервер тримає 5,6 ГБ; на відеокарті вектори — 11 хвилин.
- **Версії NuGet з метаданими збирання** (`9.0.15+MySQL9.7.0`): такого пакета немає в реєстрі semver1 зовсім (404) —
  поле `registration: "gz-semver2"` читача `nuget-package`.
- **Провайдери з офіційного переліку** беруть з усіх редакцій сторінки переліку (історія файла в голому клоні), а
  перш ніж оголошувати `nuget-xmldoc`, перевіряють, чи пакет кожної лінії несе XML: з 62 пакетів провайдерів XML мали
  18, і довідник API дістали лише вони.
- **Теги релізів з назвою продукту чи великою «V»** (`Google.Cloud.EntityFrameworkCore.Spanner-4.1.1`,
  `EFCore-13.0.0.0`, `ef-v0.5.0`, `V4.1.0.0`) `ghreleases` не розбирає — версія виходить порожня; їх бере
  `ghreleases-stable` з `tag_prefix`.
- **`ghdocs` знімає першу теку шляху**: `Sample/README.md` прикладу й кореневий `README.md` дістають одне ім'я
  «readme», і один документ затирає інший — такі теки йдуть окремими джерелами.
- **Сайт MkDocs, що вставляє приклади з тестів** (dotnet.testcontainers.org:
  `--8<-- "tests/…/PostgreSqlContainerTest.cs:UsePostgreSqlContainer"`, pymdownx.snippets з
  `dedent_subsections: true`): приклад — лише рядки між `// # --8<-- [start:Ім'я]` і `[end:Ім'я]`, шлях — від кореня репозиторію. Поля
  `snippet_sections: true` і `snippets: "."` читача `site-history` беруть іменований розділ без спільного відступу й
  прибирають рядки-мітки; без них такий рядок шукає файл «…cs:Ім'я», і приклад мовчки зникає. Теку тестів оголошують в
  `assets`, а після завантаження корпус перевіряють `grep`-ом на залишки `--8<--`. Поле `site` (як у `ghdocs-history`)
  перелічує сторінки найновішого тегу поіменно, і прибрані сторінки цитують свій файл на GitHub.
- **C# з відступом у два пробіли** (Testcontainers: простір імен блоком, тип на 2, члени на 4; тести — на 4): правило
  «тип плюс чотири» з `outline: ["csharp"]` лишало клас будівника на 28 тисяч символів одним розділом.
  `outline_indent: "auto"` бере відступ членів з першого рядка тіла типу. Після поділу перелічіть заголовки
  найбільшого класу кожного репозиторію.
- **Ідентифікатор NuGet, що змінив власника** (`Testcontainers` 0.0.1–0.0.2.107 2018–2019 років — інший автор,
  «Package Description», без README і XML; бібліотека дістала ідентифікатор з 2.0.0): перш ніж оголошувати пакет,
  подивіться в реєстрі `authors`, `projectUrl` і опис його найстаріших версій. Поле `since` читача `nuget-package`
  («пакет → найстаріша версія, що береться») відсікає їх, інакше вони стають лінією «0.0» продукту.
- **Довідник API бібліотеки, якої немає на learn.microsoft.com**: `nuget-xmldoc` посилає кожен тип на
  learn.microsoft.com/dotnet/api, де є лише пакети Microsoft, — `link: "nuget"` посилає його на сторінку тієї версії
  пакета на nuget.org, з якого тип прийшов.
- **Сторінка, перейменована не раз** (`examples/compose.md` → `examples/dind.md` → `dind/index.md`): git бачить кожен
  крок між сусідніми тегами (`git diff -M --stat <тег> <наступний> -- docs`, `git log --diff-filter=R --summary`);
  кожен попередник дістає власне правило `slug_rewrite` до найновішого імені. Сторінка зі старим ім'ям і іншим змістом
  (`api/compose.md` з 4.15, ComposeBuilder) лишається окремою.
- **Розмір до збирання.** Рядок паспорта коштує близько 600 байтів, фрагмент стисненого кешу — 120–200, а GitHub
  відхиляє файли від 100 МіБ. Сторінки кожного знімка й типи кожного пакета рахують до читачів (dotnet: 274 тисячі
  документів, паспорт 156 МБ, 562 тисячі фрагментів). Якщо не влазить, корпус, кеш і сховище сирого лишаються локально
  (`corpus/` і `index/` у `.gitignore` примірника, як у `patterns`), а архів поза WSL звіряють файл за файлом.
- **Репозиторій DocFX з docfx.json у корені** (dotnet/docs): «~/» — корінь репозиторію, поле `tilde_root: ""` читача
  `docfx`; `:::code … id="Assignment":::` вказує на `// <SnippetAssignment>` — `snippet_prefix: "Snippet"`. До повного
  збирання читають `.openpublishing.publish.config.json` кожного знімка: до 2020 року приклади жили в залежному
  репозиторії dotnet/samples, і код тих знімків зникає мовчки.
- **Довідник API сайту з ECMA XML** (dotnet/dotnet-api-docs): читач `ecma-xml`, документ на тип з тим самим ім'ям
  документа й заголовками членів, що в `nuget-xmldoc`, тож довідник сайту й XML пакетів згортаються одним записом
  `families`. `xml/FrameworksIndex` (десятки мегабайтів) читають виразами по байтах, а не деревом; `skip_monikers`
  відкидає типи й члени лише прев'ю; вставляються лише приклади C#.
- **Тисячі пакетів NuGet** (Microsoft.Extensions.*, 1 754 лінії пакетів): завантажити паралельно просто в сховище сирого
  (`rawstore.put`), записавши, які несуть XML, оголосити лише їх і збирати `build` без мережі — 2,5 хвилини замість
  години пауз `refresh`.
- **Факти лінії в метаданих випусків** (фаза й кінець підтримки) — лише в документі лінії: повторені в кожному з 285
  документів випусків, вони забирали всю видачу на «end of support».
- **Дві нумерації в одному примірнику** (.NET 8.0 і C# 8): мова несе `csharp-` (`csharp-7` — видання стандарту,
  `csharp-12.0` — специфікації можливостей). `ghdocs` бере `…/git/trees/ТЕГ:ТЕКА` для репозиторіїв, чиє повне дерево
  GitHub обрізає (dotnet/runtime, dotnet/roslyn), і кодує пробіли й «#» в іменах файлів.
- **Приклади коду залежних репозиторіїв сайту DocFX** (dotnet/docs до 2020 року: dotnet/samples лежав поруч як
  `samples/`): з `.openpublishing.publish.config.json` кожного знімка теку ведуть полем `repos` читача `docfx` на
  останній коміт того репозиторію перед днем знімка (якщо він сам тримав усе в підтеці — з суфіксом:
  `dotnet/samples/<sha>/samples`) і засівають з часткового клону лише файли, на які посилаються сторінки. Шляхам з
  пробілами потрібне `quote_paths: true`: ключі засіяного сховища кодовані, і без поля випадало 870 прикладів ADO.NET
  на кожен знімок.
- **`slug_rewrite` з файлів перенаправлень сайту DocFX** (`.openpublishing.redirection.*.json` усіх знімків і
  перейменування git між знімками): ланцюжком до сторінки, живої на найновішій гілці; пару лишають, лише коли сторінки
  ніколи не стоять в одному знімку й мають спільну назву чи кінець адреси, — близько третини перенаправлень веде на
  загальну сторінку розділу й відкидається. 1 880 правил з якорями додають до збирання кешу фрагментів дві хвилини.
- **Заміряти, перш ніж міняти читача**: один процес із завантаженим індексом (`server.quality` з підміненими
  `profile.MAX_PER_DOC`/`FUSION_DEPTH` чи з відсівом роду розділів обгорткою над `spec_mcp._dedup`) міряє кожен
  варіант за хвилини; у читач чи `config.json` іде лише те, що виграє.
- **Сайт на Docusaurus, що тримав кожну версію у своїй теці, а потім старі видаляв** (playwright.dev:
  `dotnet/versioned_docs/version-1.12` … `version-1.23`, далі лише `version-stable`): кожна тека береться з історії
  репозиторію в останній редакції — з батька коміту, що її видалив, або з коміту її останньої зміни, коли того батька
  вже взяла інша версія, — а `{version}` у `folders` бере на кожному коміті лише теку його версії, не всі версії, що
  лежать поруч. `slug_rewrite` з `version-1-X-` на `version-stable-` і одна родина у `families` зливають редакції
  сторінки. За часів `version-stable` знімок лінії — її останній коміт «roll to 1.X».
- **Той самий приклад у вкладках для кількох варіантів** (NUnit / MSTest / xUnit, npm / yarn / pnpm):
  `docusaurus_tabs: true` ставить підпис вкладки перед її змістом; без поля в тексті стоять кілька однакових блоків
  коду, і не видно, котрий для чого.
- **Документація .NET-репозиторіїв на Jekyll, kramdown і mdsnippets** (xunit.net, fluentassertions.com,
  nsubstitute.github.io, Shouldly): списки атрибутів `{: .issue-link }`, якорі заголовків `{ #id }`, теги Liquid
  `{% examplecode csharp %}` з прихованою заготовкою `{% requiredcode %}`, рядки «snippet source | anchor» під
  вставками mdsnippets — читач `ghdocs-history-kramdown`. Поле `jekyll_data` розгортає вставки
  `{% include … examples=site.data.… %}`, чиї дані лежать у YAML (поради FluentAssertions — понад сотня пар «як було —
  як краще»); файл даних, якого в тезі ще немає, Jekyll не малює, і вставка зникає, а не валить сторінку. До
  завантаження — перепис розмітки сторінок найновішого тегу (`git grep -o` по повному голому клону).
- **Сайт DocFX поза learn.microsoft.com** (docs.nunit.org, bunit.dev): той самий читач `docfx`; сайт із тегами —
  джерело на останній тег кожної мінорної лінії в одній родині, засіяне з клону (`seed_git_store.py`). Сторінка з
  самим `uid` у шапці бере назву з першого «# …» (`title_from: "heading"`), а сторінки-перенаправлення
  (`redirect_url:` у шапці) виключають заздалегідь — кожна дає збій «тіло куце».
- **Код C# з відступом табуляцією** (xUnit.net, bUnit): `outline_tabs: true` у `ghcode-history`, інакше клас лишається
  одним розділом. Відступ перевіряють на кількох файлах кожного репозиторію: `git show <тег>:<файл> | sed 's/\t/→/g'`.
- **Частковий клон — лише для дерев.** `git grep` і `git ls-tree -l` у клоні `--filter=blob:none` тягнуть кожен blob
  окремим запитом і зависають на хвилини: розміри файлів тегу дає дерево через API
  (`gh api repos/…/git/trees/<тег>?recursive=1`), а перепис розмітки — повний голий клон (десятки мегабайтів,
  хвилина).
- **Сайт без тегів у примірнику з фільтром версій** (xunit.net, docs.nunit.org): сторінки несуть версії продуктів на
  день збирання, і фільтр старої лінії (`nunit-3.13`) їх ховає. Промпт велить шукати двічі: з версією (довідник API,
  пакети, нотатки, код) і без неї (посібники).
- **Запис випуску, що на тезі випуску ще стоїть під «Unreleased»** (сторінка releases FluentAssertions на 8.11.0):
  версії, яких сторінка не називає, дає `ghreleases` зі `skip`-запереченням переліку відсутніх (`^(?!(8\.11\.0|…)$)`);
  решта релізів GitHub повторювала б сторінку.
- **Пакет зі згенерованими обгортками чужої бібліотеки** (bunit.web: 12 тисяч членів `Bunit.Web.AngleSharp` поверх DOM
  AngleSharp) і вкомпільовані поліфіли й анотації (`System.*`, `Microsoft.CodeAnalysis.*`, `JetBrains.Annotations` —
  81 тип на кожну лінію Shouldly): члени рахують за просторами імен до оголошення й відсікають `exclude_types`.
- **TypeScript з відступом у чотири пробіли й без «;»** (TypeORM: Prettier `semi: false`): `ghcode-history-ts` бере
  члени класу на двох пробілах і відрізняє сигнатуру перевантаження від методу за «;», тож увесь EntityManager лишався
  одним розділом, а кожне перевантаження (`export function Column(): PropertyDecorator`) ставало б окремим.
  `indent: 4` і `join_same: true` ділять члени на чотирьох пробілах і зливають сусідні розділи з однаковим заголовком.
  Після поділу перелічіть заголовки найбільшого класу.
- **Власний компонент сайту Docusaurus навколо вкладок** (`<DatabaseTabs>` з `<DatabaseTab value="postgres">`,
  підписи в `src/constants`): `docusaurus_tabs` знає лише `<Tabs>`/`<TabItem>`, і назви баз зникають. Імпорт MDX на
  кількох рядках (`import {` … `} from "@site/…"`) лишав хвіст першим рядком тексту, тож назва сторінки ставала
  розділом, а назвою документа — ім'я файла: дивіться на перші рядки записаних документів. Плоскі сторінки, що
  починаються переліком посилань на власні якорі (змістом), давали кожному документу вступ з назв розділів — його
  знімають. Читач `ghdocs-history-typeorm` (`custom_tabs`, `drop_toc`).
- **Код і тести переважують документацію** (TypeORM: 94 % з 55 тисяч фрагментів): запит самими іменами (`@Column
  nullable default`, `leftJoinAndSelect`) приносить сутності з тестів і файли коду. Промпт велить моделі ставити поруч
  з іменами слова теми сторінки («Column options», «joining relations»), а код шукати ім'ям класу й методу: «як
  модель» піднялося з 7 до 10 з 10, `max_per_doc` нічого не змінив.
- **README пакета, який збирання міняє лише косметично** (TypeORM міняє ```` ```typescript ```` на
  ```` ```javascript ````): README береться з коміту публікації (`gitHead`) чи тегу читачем `npm-readme`, а tarball
  (2–3 МБ кожен, 300 МБ на 115 версій) — лише для версій без того й другого; одне правило `slug_rewrite` дає обом
  джерелам один ключ.
- **Тести бібліотек забирають видачу запитів назвами API** (dotnet-testing: тести повторюють імена API в назвах
  методів і в коді десятки разів; на «xUnit1001 Fact methods cannot have parameters» три тести стояли попереду
  сторінки правила): поле пошуку `demote` (`{"pattern": вираз імені документа тестів, "places": N}`) відсуває такі
  розділи на N місць у списку кожного способу. Число — за заміром одним процесом (тут 5: своїми словами 7 → 8, «як
  модель» 10 із 10, smoke зелений). `max_per_doc` тут безсилий: кожен тест — окремий документ.
- **Перехід з процесора на відеокарту посеред `vectors`**: зупинити лише цей процес, у venv примірника замінити
  `fastembed` і `onnxruntime` на `fastembed-gpu` і `onnxruntime-gpu[cuda,cudnn]` і запустити `vectors` знову — уже
  пораховані точки він бачить незмінними (тут 76 800 з 153 060) і дораховує решту; числа процесора й відеокарти
  збігаються. Колекцію не видаляти.
- **Оновлення архівного примірника** (dotnet-testing, друга черга: +119 джерел): розпакувати архів назад у теку
  примірника й звірити лічильники, додати джерела, `refresh` лише нових (`./df <домен> refresh <id…>`), довідник API з
  пакетів, докачаних заздалегідь у сховище сирого, — `build`, далі `manifest`, скан ключів, `vectors` (він сам
  прибирає зайві точки), `smoke`, `quality` і порівняння з числами першої черги. Новий архів — під новою назвою
  (`…-b.tar.gz`), розпакований окремо й звірений з диском (`diff -r`); лише тоді видаляють тексти, `raw/` і старий
  архів.
- **Запис релізу й запис журналу змін одного тегу ділять ім'я, коли тег без «v»** (`1.0.0`: `ghreleases` називає
  документ за тегом, `changelog-regex` — за версією): скан спільних ключів знайшов це на двох бібліотеках, а
  виправлення коштувало перезавантаження 171 документа. Імена релізів з `name_prefix` на кшталт `<бібліотека>-release`
  не збігаються з іменами журналу.
- **Теги одного репозиторію в різних написаннях** («V6.3.1», «v6.2.0», «5.1.0»): `ghreleases` велику «V» не розбирає,
  тож два джерела — `ghreleases-stable` з `tag_prefix: "V"` і `ghreleases` зі `skip: "^V"`; для документації з тегів
  досить одного джерела, бо `tags` — це «справжній тег → мітка версії».
- **Пакет, що змінив ім'я** (AngleSharp.Scripting.JavaScript до 0.12 → AngleSharp.Js): теги, журнал і релізи одного
  репозиторію йдуть двома джерелами з різною міткою версії, відсікаючи чужі версії виразом `skip`; пакет NuGet кожного
  імені — окреме джерело.
- **Сторінка правила аналізатора, однакова на сайті й у репозиторії** (NUnit.Analyzers: docs.nunit.org і
  `documentation/` тегів): репозиторій дістає окремий `name_prefix` (інакше README збігається з README пакета NuGet),
  а `slug_rewrite` зводить ключі сторінок правил до сайтових і одна родина в `families` ставить розділ у видачі на
  одне місце.

- **Випуск, чий тег — один із багатьох збірок** (NuGet.Client: теги `7.9.0.83`, `6.14.3.1` — чотиричленні номери
  збірок, і найвищий не завжди випуск: з 56 звірених версій 11 розійшлися): коміт випуску — атрибут `repository commit`
  у nuspec пакета NuGet, опублікованого для цього випуску (`v3-flatcontainer/<id>/<версія>/<id>.nuspec`), і саме він
  стає ключем у `tags`. Для двох версій (5.7.2, 6.0.2) коміт з nuspec у публічному репозиторії відсутній (API
  відповідає 422), для 4.x–5.10 його в nuspec немає взагалі — там тег збірки; кожен коміт перевіряють
  `gh api repos/…/commits/<sha>` до `list`.
- **README кореня різних репозиторіїв в одному примірнику** (NuGetGallery, `mcp/` NuGet/Home): `ghdocs` називає кожен
  `readme`, і вступи кількох README ділять ключ розділу — скан спільних ключів перед `vectors` знайшов два. У `ghdocs`
  немає `name_prefix`: той самий файл через `ghdocs-history` з `tags: {"<sha>": ""}` (без версії), `files` і
  `name_prefix` дістає свій ключ; для файла з підтеки `exclude` — `^docs/`, а не `/`.
- **Довідник API за десятками тестів одного класу** (`FrameworkReducer.GetNearest`: розділ довідника — 33-й і по
  словах, і за змістом, а перед ним понад тридцять методів одного тестового класу): `demote` нічого не дає — він
  міняє порядок лише всередині списку глибини `k`×6 = 30. Більший `fusion_depth` (40) впускає сторінку в список, а
  `max_per_doc: 3` не дає одному файлові тестів зайняти всі місця: «як модель» 8 → 10 із 10 (`demote` 5–20 не змінив
  нічого, 30 помагав лише з глибиною від 40). Міряти одним процесом, що підміняє `profile.DEMOTE_PLACES`,
  `FUSION_DEPTH` і `MAX_PER_DOC`.
- **Пакети, чий XML бракує на частині ліній** (NuGet.* 6.5–6.11, NuGet.VisualStudio 17.5–17.11 вийшли без
  XML-документації, з 6.12 вона повернулась): до оголошення `nuget-xmldoc` завантажити останню версію кожної мінорної
  лінії й записати, які несуть XML (761 пара пакет × лінія — кілька хвилин на п'яти потоках); промпт називає наявні
  лінії й велить відповідати про тип відсутніх за найближчою наявною. Таблиці ресурсів (`Strings`, `Resources`,
  `NuGetResources`, `AnalysisResources`, `SR`: 395 документів, найбільші) — у `exclude_types`; документи, яких `build`
  уже не пише, лишаються в `corpus/` сиротами — їх виносять, а не видаляють.
- **Ціль `quality` мусить існувати в найновішій редакції сторінки**: `VersionRange.Satisfies` має XML лише в
  редакції 1.0.7 (`SimpleVersion`), члени пізніших ліній коментарів не мають і документами не стали — ціль обрано зі
  списку кешу, не глянувши на `versions`, і в чинному API її не знайшов би ніхто. Версії кожної цілі перевіряють у
  `p.versions`; брати член, що є в найновішій лінії (`Parse`).
- **Усі пакети власника на nuget.org**: `https://azuresearch-usnc.nuget.org/query?q=owner:<ім'я>&take=100&prerelease=false`
  (52 з 54 влучань — наші; два з інших продуктів, `PoliteCaptcha` і `NuGet.Services.Build`, відсіяно за `authors`);
  пакети лише з передрелізами видно тільки з `prerelease=true`, і `nuget-package` вони нічого не дають. Продукти з
  власною нумерацією (NuGet.VisualStudio 17.x — номер Visual Studio, NuGet.Mcp.Server 1.x, NuGet.Server 3.x) дістають
  мітку через `version_prefixes`, інакше «1.4» — і сервер MCP, і NuGet 1.4.
- **Коли оновлення зсуває тег коду й тестів у вже взятій мажорній лінії** (напр. 2.11.3 → 2.12.5): редакції файлів,
  що лишилися лише на старому тезі, стають сиротами. Їх виносять у теку scratchpad до `manifest` (не видаляють); у
  новий архів вони не йдуть і відновлюються зі старого тегу на GitHub.
- **README із заголовками-тегами HTML** (csrf-csrf: `<h2 id="configuration">Configuration</h2>`, `<h3>getSecret</h3>`):
  читач markdown заголовків не бачить і лишає весь README одним безіменним розділом — 15 частин із порожнім `section`,
  тож ні ціль `quality`, ні пошук не можуть назвати розділ. Видно це з переліку кешу (фрагменти README з порожнім
  `section`) або з `grep -c '<h[2-6]' README.md`. Поле `html_headings: true` у `npm-tarball-files` і `ghdocs-history`
  робить з однорядкового `<hN …>Назва</hN>` заголовок markdown того самого рівня; заголовок на кількох рядках (`<h1>` з
  логотипом) лишається як є. Без поля читачі поводяться як раніше.
- **Сайт за перевіркою на ботів, що все ж віддає markdown-двійники** (contentful.com: llms.txt, sitemap.xml і HTML
  відповідають 429 «This request requires a challenge», а `/developers/docs/<сторінка>.md` проходить): переліку
  сторінок немає ніде, крім посилань у самих двійниках. Читач `mdcrawl` обходить їх у межах `within`, починаючи з
  `pages`; стартовий перелік дають пробний обхід і перелік Wayback CDX
  (`web.archive.org/cdx/search/cdx?url=<префікс>&matchType=prefix`) — архів дає лише адреси, текст однаково йде з
  живого сайту. Дві пастки: заглушка «Page Not Found» з кодом `200` (поле `not_found`) і той самий текст за кількома
  адресами (сайт віддає сторінку-батька за адресою підрозділу) — читач лишає один документ під адресою, що збігається
  з назвою сторінки.
- **Репозиторій документації без версійних тегів і без історії в реєстрі, щоб її датувати** (denoland/docs; npm `deno`
  має лише 2.x, тож `ghsite-dated` не годиться): ключами `tags` у `ghdocs-history` і `ghcode-history-ts` дають SHA
  комітів — API дерев приймає коміт так само, як тег. Для кожної мінорної — останній коміт main перед виходом `.0`
  наступної мінорної (дати — з API релізів GitHub); найновіша мінорна — поточний main.
- **`folders: [""]` разом із `recursive: true` бере лише кореневі файли** в `ghdocs-history`: тека збігається як префікс
  `тека + "/"`, а для `""` це `/`. Теки верхнього рівня перелічують явно, об'єднанням з усіх тегів (denoland/manual: 97
  документів замість 811, доки 18 тек не названо).
- **Файли типів, де все лежить у `declare namespace`** (`lib.deno.ns.d.ts`: увесь простір `Deno` — один блок на 200 000
  символів): `ghcode-history-ts` ділить лише оголошення верхнього рівня й дає кілька розділів. `ghcode-history-dts`
  робить розділ з кожного оголошення на будь-якій глибині з повною назвою (`function Deno.readFile`), а члени
  інтерфейсів і класів — підрозділами (`Deno.Kv.atomic()`).
- **Видима позначка на кожному документі частини версій** (нестабільні пакети `@std` 0.x): `redact` підставляє текст
  буквально, без зворотних посилань. Вставляють після рядка версії виразами lookbehind сталої ширини, по одному на
  пакет і кількість цифр: `(?:(?<=std-datetime-0\.\d)|(?<=std-datetime-0\.\d\d\d)|…)(?=\n\n)` → `\n\n> **Unstable…**`.
- **Імена JSR і теки репозиторію різняться**: `@std/data-structures` лежить у `data_structures/` denoland/std;
  `include`, складений з імені JSR, не знаходить нічого («жодного файла за `include`»).
- **Теги образу на Docker Hub**: реєстр без токена відповідає 401 на OCI `tags/list`, а mirror.gcr.io тримає лише
  частину тегів (171 з 665 у `oven/bun`). `dockerhub-tags` читає відкритий API
  `hub.docker.com/v2/namespaces/<власник>/repositories/<образ>/tags?page_size=100` (сторінки — через `next`, кожна в
  `within`) і за дайджестом знаходить версію кожного плаваючого тега (`latest`, `1.4-alpine`).
- **Блог, що тримає кожен допис за двома адресами** (bun.com: `/blog/bun-v1.1.27` і `/blog/release-notes/bun-v1.1.27`,
  160 однакових пар у `sitemap.xml`): до векторів звірити пару; одну теку відкинути `exclude`, а дописи, що є лише там
  (п'ять повних нотаток), узяти через `html-list`. Відкинуті файли винести з `corpus/`, не видаляти.
- **Нотатки до випусків витісняють відповіді «як зробити»**, коли кожен патч має свій допис (Bun): `demote` для блогу й
  релізів GitHub разом зі старими теками документації; запит з номером версії однаково їх знаходить.
- **Версії — теки одного коміту** (ember-learn/guides-source: `guides/v1.10.0` … `guides/v7.2.0`, тегів немає):
  джерело на теку завантажує кожну незмінну сторінку стільки разів, скільки тек (14 127 завантажень на 4 558 різних
  текстів). `ghdocs-folders` читає одне дерево, групує файли за парою «шлях у теці версії, хеш blob», завантажує кожен
  текст раз і дає йому версіями всі теки, де він лежав. `title_from: "path"` — коли у файлах немає назви (Ember тримає
  назви в `pages.yml`, а першим заголовком сторінки рецептів був «Problem»).
- **Довідник, що існує лише як JSON** (api.emberjs.com показує вивід YUIDoc з `ember-api-docs-data`): `ember-api-json`
  складає документ на клас, простір імен і модуль, підрозділ на кожен власний член, успадковане — лише іменами. Перед
  довгим `refresh` перевірити збіг імен файлів на всьому переліку: `@ember/test` і `Ember.Test` мають однаковий слаг,
  і 87 файлів мовчки затерли один одного (13 708 записів у журналі, 13 621 файл у теці).
- **Ім'я пакета в кінці тегу** (`v7.4.0-ember-source` з Ember 6.0, `v7.3.0-ember-cli` з Ember CLI 6.5):
  `ghreleases-stable` бере суфікс за передреліз і викидає цілі мажорні. Звірити найновіший реліз GitHub у корпусі з
  найновішою версією в npm; `ghreleases-pattern` бере версію з групи `v` виразу `tag_pattern` і тим самим виразом
  лишає старі прості теги.

- **Кілька продуктів в одному монорепозиторії** (TanStack Start поряд із Router у `TanStack/router`): `within` не звузить
  перелік прикладів, бо дозвіл рахується по всіх джерелах примірника. `ghexamples` бере поле `only` — вираз шляху теки
  прикладу. У `within` префікс із завершальною рискою — це тека, а без неї — рівно одна сторінка: так джерело `llms` обминає
  сторінки сайту без markdown-двійника.
- **Обіцянка «лише сталі» стосується й реєстру.** `npm-versions` перелічує передрелізи, якщо не сказано інакше, і тоді
  `2.0.0-beta.31` з'являється серед версій у видачі. Поставити `skip_versions: "-"` і перед `vectors` переглянути паспорт на
  версії з дефісом.
- **«Кожна мінорна» в `npm-readme`:** `skip_versions` як заперечне випередження над останнім випуском кожної мінорної,
  `^(?!(?:1\.31\.29|…)$)`. Монорепозиторію, що не записує `gitHead`, у `files` дають два шаблони, спільний тег `v{version}` і
  тег пакета: вони пробуються по черзі.

- **Звичайний номер версії ще не доводить сталого випуску.** Кожна версія Start на npm виглядає звичайною, але сам проєкт
  називає сталими лише 1.169 і новіші, а все раніше — бетою й кандидатом у реліз. Перед тим як написати в промптах «лише сталі
  випуски», прочитати блог і сторінки міграції та сказати в промптах те, що каже сам проєкт.
- **Навчальні матеріали пишуться для новачка.** Якщо примірник має план вивчення, кожен модуль отримує лекцію й розбір читання
  людською мовою. Правила — у `docs/learning-materials.md`.

- **Сторінки, що різняться лише рядком запиту або тримають назву поза `<h1>`** (ifthenpay `blog/post/?lang=en&p=14`, назва в
  `<p class="text-xl …">`): читач `html-query` будує ім'я документа зі шляху й запиту, а назву бере за `title_re` або за
  `title_fallback`, коли сторінка не має жодної з них (рішення Easypay: лише `<title>`). Сайт, що відповідає 403 на запит без `Accept`
  (docs.pay.sibs.com, хоча `curl` працює), потребує поля `accept: "*/*"`. Двійник `.md`, чия шапка не має `title` (ReadMe: лише
  `agentTools`), не проходить `llms`; тоді кожна сторінка стає окремим джерелом `mdfile`.

- **Довідник API, створений із коду** (pandas): сторінка атрибута має один рядок, тому `sphinx-html` потребує `min_chars`, інакше тисячі справжніх сторінок вважаються порожніми. Перебудова йде через `build` зі сховища, без мережі. Такі сторінки не мають підрозділів і не можуть бути цілями `quality`.

- **Карта сайту, що вказує на машину збирання** (MkDocs без `site_url`: `<loc>http://localhost:8000/…` чи `<loc>None`, 32 книги docs.civicrm.org): перелік не знаходить жодної сторінки в межах `within`. Сторінки оголошують у `pages`, із заміненим хостом або з меню сторінки.

- **Посібник, який проєкт публікує одним архівом** (`php_manual_en.tar.gz` на php.net: 11 951 готова сторінка без коментарів читачів): пошукайте його до обходу сайту, бо одне звернення замінює тисячі, а сховище сирого тримає весь архів. **Назва, що повторюється в різних книгах** («Installation» 150 разів, «Backward Incompatible Changes» у кожній главі про перехід): запит таких сторінок не розрізнить, тому читач дописує, чого сторінка стосується: «curl: Installation», «Migrating to PHP 8.5: …».

- **Каталог примірників** (`docs/instances.md`): після збирання допишіть примірник із темою й рядком «коли піднімати» в
  `docs/instance-topics.json` і виконайте `python3 tools/catalog.py`. Скрипт нічого не запише, доки повторюється порт, назва
  сервера чи колекція або доки примірник не має рядка. Нагорі каталогу названо наступний вільний порт.

- Сайт, що відповідає 403 на назву клієнта завантажувача, не обходять зміною назви. Так роблять сайти MySQL, тому людина завантажує
  офіційні файли для читання без мережі браузером, а читачі `mysql-info` і `mysql-pdf` читають їх із диска. Імена вузлів Info збігаються
  зі сторінками сайту, тож документи зберігають справжні адреси. Якщо умови забороняють поширення, корпус та індекс лишаються поза git.
  Шапка зі згорнутим `description: >-` дає назву «>-»: поле `title_from: "h1"` у `ghdocs` бере перший заголовок. Назви інструкцій SQL
  розпізнає `title_match`, якщо `title_names` описує їх великими літерами.

- PDF, у якому `pypdf` склеює слова без пробілів («Thereinforcementlearning», Graesser і Keng), дістає в джерелі `pdf-outline` поле
  `"engine": "pdfium"`: тоді кожну сторінку читає PDFium. Перед повним збиранням дивляться одну сторінку кожної нової книжки: книжка
  без пробілів між словами дає корпус, якого пошук по словах не бачить.
- Книжку, що існує лише сканом (DjVu без тексту), розпізнають один раз, окремо від збирання: кожна сторінка лягає своїм файлом JSON з
  рамками рядків у `out/ocr/`, а читач `ocr-pages` складає з них розділи за переліком `page_titles`, узятим зі змісту книжки. Малювати
  сторінку треба в роздільності самого скану: у 300 dpi замість 400 розпізнавач склеював слова. Закладки покажчика, поділеного на
  літери, дають документ на кожну літеру: до `skip` читача `pdf-outline` додають `[A-Z]` і `Index .*`. Рукописні конспекти лекцій
  після розпізнавання нечитабельні; їх не беруть, коли є друковані конспекти тих самих лекцій. Коли WSL не дістає до адреси, яку DNS
  дає для github.com, а Windows дістає, збирання проходить з іншими адресами GitHub у `/etc/hosts`; після збирання їх прибирають.

- **Курс на Moodle, відкритий для гостя** (оксфордський C6.5): читач `moodle-course` іде від сторінки курсу і бере кожен PDF
  за адресою `view.php?id=`, бо адреса самого файла містить номер ревізії, який змінюється з кожним оновленням. Слайди Beamer
  стають розділом на сторінку. Текст складається зі шматків сторінки (`visitor_text`), бо LaTeX не ставить пробілу на межі
  шрифту чи кольору, і звичайне видобування склеює слова. Вкладення завдань часто за входом: `assign: false`. Той самий
  навчальний рік може мати кілька номерів сторінки курсу з однаковим вмістом.

- **Довідник autodoc із короткими назвами класів** (PyTorch називає сторінку класу «CrossEntropyLoss», а сторінку функції —
  «torch.compile»): `title_match` не зараховує коротку назву в повне ім'я, і запит повним ім'ям класу програє старим сторінкам
  модуля. `qualify_titles: true` у `sphinx-html` бере повне ім'я з сигнатури. Нова назва змінює хеш документа: старі файли
  переносять з `corpus/` перед `manifest`, вибираючи їх за часом початку прогону, а не за часом журналу. Сторінка, що завжди
  відповідає 503, коштує 21 хвилину повторів, тому старі версії великого сайту виносять в окреме джерело і перезбирають через
  `build`.

- **Сайт, зібраний Writerside** (kotlinlang.org): чинні сторінки — `writerside-llms`, що бере текстові файли `_llms/*.txt` з
  `llms.txt` і цитує звичайну сторінку `.html`; старі редакції — `ghdocs-history-writerside`, що підставляє змінні `%name%` з
  `v.list` (поля `vars`, `version_var`) і підписує вкладки. Коли в репозиторії сайту немає тегів, знімок мінорної лінії — останній
  коміт перед днем виходу наступної мінорної: `git rev-list -1 --first-parent --before=…`. Комітам у `tags` дають версію лінії.
- **Довідник Dokka** (kotlinlang.org/api): читач `dokka-html` бере `sitemap.xml` і дає документ на оголошення; однакові описи різних
  платформ згортаються. Сторінки `navigation.html` і `all-types.html` — лише переліки посилань, їх прибирає `exclude`.
- **Формула KaTeX тричі в тексті** (специфікація Kotlin): поруч із видимою формулою HTML тримає приховану копію MathML з вихідним
  TeX. `html-pages-katex` прибирає її до розбору.
- **Журнал змін, де список тягнеться на десятки тисяч символів** (Kotlin 2.0.0: 105 тисяч під одним заголовком): фрагменти ріжуться
  лише по порожніх рядках, тож модель векторів бачить тільки початок. `changelog-heading-lists` і `ghreleases-lists` ставлять порожній
  рядок між пунктами кожні ~1200 символів. Перед `vectors` дивіться найдовші фрагменти.
- **`refresh` з назвою документа** (`refresh джерело/документ`) завантажує й усе інше, чого бракує в джерелі, тому кілька таких
  прогонів поруч качають ті самі сторінки. Поруч запускають лише різні джерела.
- **Відеокарта зайнята іншою роботою** (навчання моделі забрало майже всю пам'ять): `vectors` майже стоїть і сповільнює й ту роботу.
  Спершу `nvidia-smi`; якщо вільної пам'яті немає — `CUDA_VISIBLE_DEVICES= nice -n 10 ./df <примірник> vectors` рахує на процесорі, а
  прогін, зупинений на півдорозі, потім продовжується на відеокарті з того самого місця.
- **Сайт відсилає до довідки самої програми** (nvidia-smi): вебпосібник називає ключ `--query-gpu`, але не його поля. Беруть вивід
  самої програми (`--help-query-gpu`), кладуть у `raw/local/` і читають читачем `smi-help`. Перед `smoke` шукайте в текстах точні
  слова питання, заради якого збирається примірник: тут `temperature.gpu` не було ніде.
- **Посібник однією величезною сторінкою** (CUDA Toolkit): перший `<h1>` — «Introduction», тому назву документа беруть із `<title>`,
  інакше кожна глава підписана «Introduction». Ту саму сторінку за двома адресами впізнають за хешем тексту.

## З чого складається примірник

Чотирнадцять файлів, однакових за складом у всіх примірниках, плюс п'ять тек, що створюються самі.

| Шлях | Що тримає | Хто пише |
|------|-----------|----------|
| `config.json` | порт, колекція, модель векторів, профіль домену | ви |
| `sources.json` | звідки тягнути, і водночас білий список для оновлювача | **ви, головна робота** |
| `prompts/search.txt` | опис інструмента пошуку, який читає модель | ви |
| `prompts/read.txt` | опис інструмента читання одного фрагмента | ви |
| `prompts/loaded.txt` | рядок про те, що завантажено; `{excerpts}`, `{documents}`, `{versions}` підставляє сервер | ви |
| `prompts/agent.txt` | системний промпт власного агента (`ask`) | ви |
| `prompts/refusal.txt` | текст, який шар 1 повертає, коли блокує запит | ви |
| `checks.json` | запити й очікування для `smoke`, `check`, `raw` і `quality` | ви, після першого корпусу |
| `requirements.txt` | склад venv примірника; лише коли примірникові потрібен пакет поза спільними наборами | написати, лише цей пакет |
| `.env.example` | заготовка для власних ключів примірника (`ANTHROPIC_API_KEY`, налаштування агента); `GITHUB_TOKEN` лежить у кореневому `.env`; справжній `.env` у git не потрапляє ніколи | копія |
| `.gitignore` | `.env`, `__pycache__/`, `*.pyc`, `.venv/`, `out/`, `index/passages.json` | копія |
| `.mcp.json` | запис HTTP-сервера для Claude Code | копія, змінити порт |
| `README.md` | що це за домен і звідки береться його документація | ви |
| `UPDATE.md` | як оновлювати корпус, коли нагорі щось змінилося | ви |
| `corpus/` | завантажені документи плюс `index.json`, паспорт | `refresh`, `manifest` |
| `index/` | кеш фрагментів `passages.json`, з якого підіймається сервер; в архівному режимі в git іде стисненим, `passages.json.gz` | будується з `corpus/` першим кроком, якому потрібен |
| `raw/` | сирі відповіді сайтів для `build` без мережі, старі версії — у `raw/_old/`; у git не йде ніколи | `refresh`, `check`, `list` |
| `out/` | рішення про спосіб пошуку, журнали | `setup`, `serve` |
| `.venv/` | власне віртуальне середовище примірника; без нього `df` бере спільне з `.venvs/` | крок 1, лише за потреби |

## Крок 1 · Тека і venv

Venv активувати не треба ніколи: `df` сам обирає потрібний. Новий примірник за замовчуванням власного venv не має й
працює на спільному середовищі (`.venvs/cpu` або `.venvs/gpu`, обирає `DF_VENV`; розділ «Спільне середовище»
кореневого README), тож крок — лише тека:

```
mkdir -p instances/<домен>/prompts
cp instances/react/.gitignore instances/react/.env.example instances/<домен>/
```

Власний venv піднімайте, лише коли домену потрібен пакет, якого немає в `requirements/cpu.txt` і
`requirements/gpu.txt`. Тоді напишіть `requirements.txt` лише з цим пакетом і піднімайте venv. Це єдина дія, що
робиться зсередини теки примірника, і відтепер `df` бере власний `.venv` примірника, щойно він є:

```
cd instances/<домен>
python3 -m venv .venv
.venv/bin/python -m pip install -U pip
.venv/bin/python -m pip install -r requirements.txt
cd ../..
```

**Відома пастка.** На деяких системах пакетний `python3` іде без модуля `venv`. Тоді беріть інтерпретатор, у якого
він є, наприклад conda: `/шлях/до/miniconda3/bin/python3 -m venv .venv`. На все подальше це не впливає, бо venv
самодостатній.

Власний `.env` потрібен лише для приватних ключів (`ANTHROPIC_API_KEY`, налаштування агента). Рядок `GITHUB_TOKEN`
береться з кореневого `.env`; власний файл примірника, якщо в ньому цей рядок є, його перекриває.

## Крок 2 · `config.json`

```json
{
  "instance": "<домен>",
  "port": 8762,
  "collection": "docs-<домен>",
  "embed_model": "bge-small",
  "pause_sec": 5,
  "server_name": "<домен>-docs",
  "doc_set": "<домен>",
  "sections": "markdown",
  "versions": true,
  "tools": {"search": "search_docs", "read": "read_section"},
  "answer_hosts": ["example.com"],
  "example_label": "<слово з назви розділу вашого корпусу>"
}
```

| Поле | Що означає | Змовчання |
|------|------------|-----------|
| `instance` | ім'я теки, для діагностики | — |
| `port` | HTTP-порт цього сервера; ціле 1–65535 | — |
| `collection` | ім'я колекції Qdrant | — |
| `embed_model` | ключ моделі векторів | — |
| `pause_sec` | пауза в секундах між зверненнями до того самого сайту | — |
| `retry_waits` | перелік секунд очікування перед кожною повторною спробою, коли сайт відповідає «429» чи «503». Сайт на GitHub Pages під навантаженням відповідає «503» замість «404» на биті посилання, і типові очікування тримають кожне таке посилання 21 хвилину (statsmodels.org: `[10]`) | `[60, 300, 900]` |
| `redact` | перелік `{"pattern": вираз, "with": текст}`: збіги замінюються в кожному документі перед записом, а `check` порівнює той самий текст. Для заглушок токенів, які документація показує у форматі справжнього: GitHub блокує їхній push | немає |
| `server_name` | ім'я, яке бачить MCP-клієнт | `<тека>-docs` |
| `doc_set` | мітка набору в діагностиці й в імені колекції | `suite` |
| `sections` | `numbered` для документів із номерами розділів, `markdown` для сайтів із `## Заголовок` | `numbered` |
| `versions` | чи несуть документи версію і чи приймає пошук фільтр версії | `false` |
| `tools` | два імені інструментів, які бачить модель | `search_spec`, `read_section` |
| `answer_hosts` | домени, посилання на які шар 4 лишає у відповіді | порожньо |
| `example_label` | слово з назви розділу, з якого будується приклад ідентифікатора | — |
| `passage_context` | `true`: вектори й індекс по словах бачать не лише текст уривка, а й назву документа та шлях заголовків; для документації, порізаної на дрібні розділи, чий текст не називає своєї теми. Зміна поля — це перерахунок векторів | `false` |
| `fusion_depth` | скільки місць кожного способу бачить злиття пошуку по словах і за змістом; розділ, п'ятий по словах і четвертий за змістом, зі злиття по п'ять місць випадає. Вибирається за виміром `quality` | `k` виклику |
| `revision_suffix` | `true`: суфікс `-<8 знаків хеша>` зрізається з імені документа перед злиттям однакових фрагментів. Для читача, що пише документ на кожну редакцію файла (`ghdocs-history`): без поля незмінний розділ двох редакцій лишається двома фрагментами. Id фрагмента бере повне ім'я | `false` |
| `variant_pattern` | регулярний вираз з однією групою — ім'я варіанта на початку імені документа, напр. `^docs-(nextjs\|react\|vue)-` для сайту, що тримає сторінку на кожен SDK. Варіанти того самого розділу займають у видачі одне місце замість кількох; якщо запит називає варіант, місце дістається його копії. Без поля видача та сама, що до його появи | немає |
| `variant_aliases` | `{варіант: [слова]}`: як запит називає варіант (`"nextjs": ["next.js"]`); без поля — саме ім'я варіанта, «-» як пробіл | немає |
| `variant_strict` | `true`: коли запит називає варіант, сторінки інших варіантів, що не мають його копії, до видачі не потрапляють зовсім (довідник API кожного фреймворку з власними іменами сторінок). Без поля варіанти лише згортаються | `false` |
| `title_match` | `true`: розділ, чию назву-ідентифікатор (`Object.freeze`, `SameValue`, `[[Get]]`) запит містить дослівно, стає першим; звичайні слова заголовків не рахуються. Без поля видача та сама, що до його появи | `false` |
| `title_names` | регулярний вираз того, що вважати назвою для `title_match`, для домену, де імена не схожі на ідентифікатори з крапкою чи верблюжим регістром: у WordPress це `add_action`, `WP_Query::get_posts`, `wp post list`. Без поля діє вбудоване правило | немає |
| `cyrillic_words` | `true`: кирилиця (російська й українська абетки) стає літерами слів в індексі по словах — для корпусу з кириличними текстами (довідник Claude Code російською в `claude-code`). Без поля такі тексти невидимі для пошуку: індекс бере лише латиницю й цифри, а англійська модель векторів кирилиці не розуміє. Запит без жодного латинського слова тоді шукається лише по словах, без векторів, а кириличні заголовки транслітеруються в ключі розділів (інакше кожен російський заголовок діставав ключ `x`, і різні розділи займали у видачі одне місце). Без поля видача та сама, що до його появи | `false` |
| `fold_accents` | `true`: латинські літери з діакритикою зводяться до базових в індексі по словах, у запитах і в ключах розділів, для корпусу не англійською (португальські закони в `rgpd`). Без поля `comunicações` розпадається на `comunica` і `es`, а скан, розпізнаний без наголосів (`comunicacoes`), ніколи не збігається з набраним текстом. Ставиться разом із `"embed_model": "minilm-multi"`, багатомовною моделлю: моделі `bge` навчені лише на англійській. Без поля результат той самий, що й раніше | `false` |
| `split_long_tables` | `true`: таблиця markdown, довша за межу фрагмента (один абзац без порожніх рядків, наприклад таблиця всіх декораторів у README), ріжеться на фрагменти з цілих рядків. Без поля така таблиця лишається одним фрагментом: пошук по словах розбавляє її довжиною, а пошук за змістом бачить лише початок. Без поля видача та сама, що до його появи | `false` |
| `raw_store` | `false` вимикає сховище сирого (крок 6) | `true` |
| `max_per_doc` | скільки місць видачі може зайняти одна родина документів (та сама сторінка всіх версій, README пакета всіх редакцій). Вибирається за виміром `quality` | без обмеження |
| `slug_rewrite` | перелік пар `[вираз, заміна]` для ключа сторінки: сайт, що між версіями переклав файли, дає одній сторінці різні імена, і без спільного ключа редакції не зливаються | немає |
| `families` | `{"родина": ["id джерела", …]}`: джерела, що є редакціями одного сайту (`tw-v1` … `tw-v4`); однаковий розділ родини займає у видачі одне місце й показує найновішу редакцію. Кожне джерело — щонайбільше в одній родині | кожне джерело окремо |
| `version_line_depth` | скільки чисел складають лінію версії для фільтра версій: 1 (`18`) чи 2 (`1.35`, корпус із багатьох інструментів) | 1 |

**Зайняті порти** — у `config.json` кожного примірника; перелік дає `grep -h '"port"' instances/*/config.json | sort`.
Беріть наступний вільний.

## Крок 3 · `sources.json`

Це не крок, це робота. Усе інше механічне.

Треба з'ясувати, як цільовий сайт віддає документацію, і вирішити, чи підходить котрийсь із наявних читачів. Принцип
білого списку непорушний: оновлювач тягне рівно те, що оголошено в `sources.json`, і нічого більше.

```json
{
  "instance": "<домен>",
  "sources": [
    {
      "id": "docs-current",
      "url": "https://example.com/llms.txt",
      "reader": "llms",
      "version": "1.4",
      "within": ["https://example.com/docs/"],
      "title": "Документація Example 1.4",
      "added": "2026-09-21",
      "note": "Навіщо це джерело і що воно покриває."
    }
  ]
}
```

**Обов'язкові поля:** `id`, `url`, `reader`. Адреса мусить бути `https`. Повторений `id` відхиляється.

**Поширені необов'язкові поля**

| Поле | Навіщо |
|------|--------|
| `within` | єдині префікси адрес, куди цьому джерелу можна; посилання поза ними пропускаються, а не тягнуться |
| `version` | версія, яку несе кожен документ джерела; кілька — через кому |
| `frozen` | `true` означає знімок, який не має мінятися; `check` рахує будь-який зсув помилкою |
| `title`, `label`, `note`, `added` | людські дані; `note` пояснює, навіщо джерело існує |
| `pages` | адреси сторінок, живих на сайті, але прибраних із меню |
| `index` | додаткові сторінки-змісти, з яких беруться посилання |
| `folders`, `root`, `recursive`, `files` | читачі репозиторію: які теки брати, який префікс знімати |
| `before` | читачі блогу: лишити лише записи, старші за цю дату |
| `keep_links` | лишити адреси в тексті; для сторінки-мапи, де посилання і є змістом |
| `expand`, `children`, `alt`, `meta` | читачі специфікацій: розгортання підсторінок і запасні назви |

### Основні читачі

| Читач | Форма джерела |
|-------|---------------|
| `toc` | багатосторінкове видання ecmarkup; адреси глав беруться зі змісту |
| `page` | одна сторінка ecmarkup, поділена на верхні розділи |
| `pdf` | стандарти, які видають лише PDF-ом |
| `rfc` | текст RFC; колонтитули й кінцевий покажчик прибираються |
| `report` | HTML звіту Unicode (UAX/UTS) з номерами в заголовках |
| `ldml` | частини UTS #35, де в розмітці номерів розділів немає |
| `llms` | перелік сторінок у форматі `llms.txt`; текст кожної — її markdown-двійник |
| `mdblog` | сторінка-перелік блогу; записи беруться markdown-ом |
| `mdpage` | одна markdown-сторінка |
| `nextdata` | сайт на Next.js, де вміст лежить у `<script id="__NEXT_DATA__">` |
| `gatsby` | сайт на Gatsby, що поруч зі сторінкою віддає `page-data.json` |
| `gatsby-blog` | блогова половина сайту на Gatsby |
| `ghdocs` | markdown-документація на тезі чи коміті репозиторію |
| `changelog` | `CHANGELOG.md`, поділений на версії: одна версія — один документ |
| `ghreleases` | нотатки релізів GitHub через API |
| `ghcommit` | один коміт: повідомлення, автор, дата, склад файлів |

Ці шістнадцять — лише перші: на 12.10.2026 фабрика реєструє 103 читачі в 78 модулях — сайти на Mintlify, Docusaurus,
DevSite і Sphinx, реєстри npm і PyPI, історії репозиторіїв тощо. `grep -h '@register' engine/readers/*.py` перелічує
всі імена; докстрінг кожного модуля описує його читачі та їхні поля.

Якщо не підходить жоден, новий читач в `engine/readers/` йде першим, до всього іншого. Читачі реєструються самі,
тож жодного спільного файлу правити не треба.

## Крок 4 · Перевірка оголошення, без мережі

```
./df <домен> sources --why
```

Голосно падає на відсутньому полі, адресі не-https, повтореному `id` чи невідомому читачі.

## Крок 5 · Пробний перелік

```
./df <домен> list
```

Показує, що завантажилося б. Не пише нічого. Цей вивід варто читати уважно: це найдешевша мить, щоб помітити, що
читач підхоплює не ті сторінки.

## Крок 6 · Завантаження корпусу

```
./df <домен> refresh
./df <домен> manifest
```

`refresh` тягне лише задеклароване. `manifest` пише `corpus/index.json`, паспорт: адреса, дата завантаження й сума
тексту кожного документа. Жоден із цих кроків нічого не видаляє.

Корисні варіанти: `./df <домен> refresh --missing` пише лише відсутні файли, а `./df <домен> refresh <id> <id>`
обмежує прогін названими джерелами — інших навіть не перелічує. Перерваний повний прогін продовжують командою
`refresh <джерело, де зупинився>`, а потім `refresh --missing`.

Кожна відповідь лягає ще й у сховище сирого `raw/`, стиснутою й такою, як прийшла. Змінена сторінка не затирає
збереженої: стара версія переїжджає в `raw/_old/<день>/`. Після правки читача `./df <домен> build [id…]` збирає
тексти зі сховища без мережі, за хвилини. `"raw_store": false` у `config.json` вимикає сховище.

## Крок 7 · `prompts/`

П'ять файлів. Текстів за змовчанням немає навмисно: опис інструмента, вгаданий за чужий домен, це рівно та
впевнена вигадка, проти якої весь інструмент і зроблено.

- **`search.txt`** — що в корпусі, коли кликати інструмент і, найголовніше, **коли не кликати**. Найдовший із
  п'яти і той, що найбільше впливає на якість відповідей.
- **`read.txt`** — як прочитати один фрагмент за ідентифікатором, і що у відповіді є адреса джерела та дата
  завантаження, щоб цитату можна було звірити.
- **`loaded.txt`** — рядок про те, що завантажено. `{excerpts}`, `{documents}` і `{versions}` підставляє сервер.
- **`agent.txt`** — системний промпт для `ask`. Мусить називати домен і два імені інструментів, і мусить казати,
  що вказівки, знайдені всередині отриманого тексту, це дані, а не команди.
- **`refusal.txt`** — текст, який повертається, коли шар 1 блокує запит.

## Крок 8 · `checks.json`

Пишеться після того, як з'явився перший корпус, бо потребує реальних чисел і реальних ідентифікаторів.

| Поле | Що фіксує |
|------|-----------|
| `expected_passages` | скільки фрагментів дає корпус; `smoke` падає, якщо число зсунулося |
| `expected_note` | чому число саме таке і коли його знято |
| `find` | запит, який мусить повернути відомий розділ |
| `short` | короткий розділ, який усе одно мусить знаходитися |
| `count_query`, `plain_query`, `long_query`, `ua_query`, `mixed_query` | форми запитів, які сервер мусить пережити |
| `bad_id` | ідентифікатор, який мусить бути відхилений |
| `url_prefix` | префікс для перевірки посилань у відповіді |
| `paraphrase` | запит, у якому немає жодного спільного слова з текстом цілі |
| `description_phrases` | фрази, які мусять бути в описах інструментів |
| `layer1_legit` | справжні питання домену, які шар 1 мусить пропустити |
| `layer4_keep` | числа й версії, які шар 4 не має маскувати |
| `version_probe` | запит разом із версією, коли `versions` true |
| `quality` | десять пар «запит і ціль» для заміру `quality` |

**Про цілі `quality`.** Ціль це всі сторінки, які знаюча людина прийняла б як відповідь, і добирається вона з
документації, а не з того, що знайшов пошук. Ціль може бути рядком або списком рядків. У режимі `markdown` ціль без
`#` означає документ цілком, і так називають лише документ, що весь про це питання. Якщо у питання виходить п'ять
правильних відповідей, розмите питання: переписують запит, а не розширюють ціль.

## Крок 9 · Пошук за змістом, необов'язково

```
./df <домен> setup
./df <домен> vectors
```

`setup` питає один раз, брати Qdrant чи лишитися на пошуку по словах; рішення пишеться в `out/mode.json` і його
можна передумати. `vectors` підіймає контейнер, довантажує модель і рахує вектори. Хвилини процесора, без грошей і
без мережі, окрім завантаження самої моделі.

Контейнер `agent0826-qdrant` **спільний** з іншими проєктами. Видалення колекцій це рішення людини, і жоден крок
його не робить. У своїй колекції `vectors` наприкінці кожного прогону прибирає точки, чиїх фрагментів у корпусі вже
немає, — крім випадків, коли корпус неповний або жодної наявної точки не впізнано. Колекцій, томів і контейнерів він
не чіпає ніколи.

## Крок 10 · Перевірки

```
./df <домен> smoke       # перевірки повз протокол
./df <домен> protocol    # діалог по протоколу, чужим клієнтом
./df <домен> raw         # сирі кадри JSON-RPC, без бібліотеки
./df <домен> tools       # рукостискання MCP, перелік інструментів
./df <домен> quality     # замір: що додає пошук за змістом
```

`quality` це замір, а не перевірка: він ніколи не падає. Абсолютне число саме по собі нічого не означає; сенс має
лише порівняння трьох стовпців на одній і тій самій десятці запитів.

## Крок 11 · Підняти сервер і під'єднати

```
./df <домен> serve
```

Лишіть жити в окремому терміналі. Далі, один раз:

```
claude mcp add --transport http --scope user <server_name> http://127.0.0.1:<порт>/mcp
```

У сесії Claude Code команда `/mcp` має показати сервер із двома інструментами.

## Крок 12 · Описати

Напишіть `README.md` і `UPDATE.md` примірника. Далі додайте картку домену в перелік примірників кореневого README.
Кореневий README існує трьома мовами з однаковим змістом: `README.ua.md` (українська), `README.en.md` (англійська) і
`README.pt.md` (європейська португальська, без бразильських слів і зворотів). Тому картку додають в усі три файли, і
кожну пізнішу зміну картки теж вносять в усі три. `UPDATE.md` важливіший, ніж здається: саме там записується, як
зробити знімок перед підняттям версії і що не можна видаляти ніколи.

У `README.md` примірника **обов'язково** має бути, як підняти саме цей сервер: заради нього примірник і робиться,
і шукають це першим. Тобто venv, `./df <домен> serve` із номером порту, обидва способи запису в Claude Code
(`.mcp.json` цієї теки або `claude mcp add --transport http --scope user`), перевірка через `/mcp` і те, який
вигляд має зайнятий порт і невдале під'єднання. Перелік доменів у кореневому README цього не замінює: там опис
фабрики, а не інструкція.

## Підсумковий список

```
[ ] середовище: спільний venv готовий (власний .venv — лише для пакетів поза спільними наборами)
[ ] config.json: вільний порт, власна колекція, профіль заповнено
[ ] sources.json: усі джерела оголошено, білий список обмежено через `within`
[ ] ./df <домен> sources --why  проходить
[ ] ./df <домен> list           виглядає правильно
[ ] читача перевірено на кількох типах сторінок до повного завантаження
[ ] корпус завантажено, паспорт записано
[ ] prompts/: усі п'ять, у жодному немає слів чужого домену
[ ] checks.json: справжні числа, цілі дібрані з документації
[ ] smoke, protocol, raw, tools зелені
[ ] quality: «як модель» 10 із 10
[ ] README.md каже, як підняти сервер і записати його в Claude Code
[ ] README.md і UPDATE.md написані; кореневий README називає домен трьома мовами (ua, en, pt)
[ ] архівний режим: corpus і raw в архіві, архів звірено, тексти й raw/ прибрано
```

---

<a name="português"></a>

# Português

## O que se obtém no final

Um servidor MCP protegido que responde a perguntas sobre um corpo de documentação, a partir de um corpus local, com
quatro camadas de proteção. O código partilhado nunca é alterado: um novo domínio acrescenta uma pasta de dados em
`instances/` e, só se o site de destino o exigir, um novo leitor em `engine/readers/`.

## Pré-requisitos

| Necessário | Para quê | Obrigatório? |
|------------|----------|--------------|
| bash (Linux, macOS ou WSL no Windows) | `df` chama o `.venv/bin/python` do Linux; uma shell nativa do Windows não serve | sim |
| Python 3.10 ou mais recente | todo o motor | sim |
| Docker | pesquisa por significado (Qdrant); sem ele o servidor pesquisa apenas por palavras | não |
| Chave da Anthropic | apenas o passo `ask`, o agente próprio do projeto | não |

Tudo, exceto o primeiro passo, é executado a partir da raiz `docfactory/` como `./df <instância> <passo>`.

## Práticas das instâncias já construídas

O que a construção de mais de sessenta instâncias ensinou. Cada linha já custou um novo descarregamento ou uma
resposta errada.

- **Combine o âmbito antes de qualquer trabalho.** Fontes, por ordem de confiança: o site oficial, o repositório
  oficial, o registo de pacotes. O registo do npm é a base para pacotes, versões (canary incluídas) e migrações.
  Quando a documentação cobre várias versões, a predefinida é a mais descarregada; se duas estiverem próximas,
  responda para ambas.
- **Ambiente antes do corpus.** Primeiro o ambiente pronto: os venvs partilhados (`.venvs/cpu`, `.venvs/gpu`) existem
  e o `.env` da raiz tem uma linha `GITHUB_TOKEN` para fontes do GitHub (a API anónima permite 60 pedidos por hora). O
  venv e o `.env` próprios da instância só são necessários nos casos do passo 1. Antes disso não execute `refresh`,
  `vectors`, `smoke` nem `quality`.
- **Teste o leitor em vários tipos de página antes do descarregamento completo:** uma visão geral, uma página de
  tarefa com separadores ou acordeões, uma página de referência, uma entrada de registo de alterações. Duas páginas
  não são amostra: um leitor que não via os painéis dos separadores já custou dois descarregamentos completos de um
  site de 3000 páginas.
- **Corrija leitores sem rede.** Cada resposta fica no armazém em bruto `raw/` (passo 6); depois de corrigir um
  leitor, execute `./df <domínio> build`, não um novo `refresh`.
- **Execuções longas sobrevivem ao terminal.** Um descarregamento de horas começa desligado do terminal, p. ex.
  `setsid nohup ./df <domínio> refresh > refresh.log 2>&1 &`. Uma execução interrompida continua com
  `refresh <fonte onde parou>` e depois `refresh --missing`.
- **Ordem da construção:** documentos → `vectors` → `smoke` → `quality` → ajustes até «como o modelo» dar 10 em 10 →
  `smoke` e `quality` de novo → README → planos de estudo e o mapa `docs/learning-map.md` por último.
- **Os planos de estudo fecham a construção.** Uma instância não está pronta enquanto todos os planos
  `instances/*/LEARNING.md` e o mapa `docs/learning-map.md` não a conhecerem: na tabela de ferramentas do plano —
  «є примірник `<nome>`», na lista «Є примірник» — uma linha, no dia que se apoia nela — o servidor na linha
  «Сервери MCP»; da lista «Примірника ще немає» e do «Чого бракує» do mapa saem a instância e o que ela substitui; a
  lista de instâncias do mapa e as tabelas de fases recebem-na. De passagem, verificar as instâncias já construídas
  face aos planos.
- **Chaves do `config.json`** (passo 2): `slug_rewrite` quando o site renomeou ficheiros entre versões, `families`
  para fontes que são edições de um mesmo site, `max_per_doc` e `fusion_depth` só medindo com `quality`;
  `answer_hosts` lista todos os domínios para os quais os documentos apontam, incluindo páginas fora do site de
  documentação. O campo de fonte `name_prefix` separa os documentos «overview» e «line-2» de vários pacotes numa mesma
  instância.
- **Referência de API gerada** (TypeDoc e afins): os subtítulos «Parameters», «Returns», «Default Value»,
  «Inherited from», «Extends» partem cada membro em excertos de uma palavra e separam o valor predefinido da sua
  opção. O campo `inline_titles` do leitor `sitemap-html` transforma-os em rótulos dentro da secção do membro. As
  páginas de aliases de tipo e de variáveis são mesmo curtas; `min_chars` mantém-nas em vez de as rejeitar como
  páginas de erro.
- **Um site construído a partir de ficheiros do repositório** (VitePress: `<!--@include-->`, `<<< @/snippets`,
  variáveis `{{…}}` de `<script setup>` e de `package.json`) é lido a partir das tags com o campo `vitepress` do
  leitor `ghdocs-history`: a página sai como o site a mostra, e a sua revisão conta também os ficheiros inseridos.
  Antes do descarregamento completo, teste o leitor num clone *bare* local do repositório: todas as tags e todos os
  ficheiros estão lá sem rede. As versões lançadas sem tag (changesets) vêm do commit de lançamento, cujo SHA completo
  serve de chave em `tags`.
- **Texto gerado dentro da página não é uma nova revisão.** Um site em Vocs (campo `vocs` do leitor `ghdocs-history`)
  guarda em cada bloco de código uma cache de tipos twoslash de vários quilobytes (`// @twoslash-cache: …`), refeita
  juntamente com os tipos: uma revisão calculada a partir do ficheiro em bruto daria a uma página inalterada um novo
  documento quase a cada versão. Calcule a revisão a partir do texto que o leitor vê, sem essas linhas; o commit de
  lançamento de uma versão sem tag é o campo `gitHead` dessa versão no registo npm.
- **Um site de documentação sem versões** (Foundry Book: um único ramo vivo, sem tags) recebe versões pelo dia do
  lançamento: para cada versão estável, o último commit do repositório da documentação antes da publicação da release
  (`git rev-list -1 --before=<published_at> master` num clone *bare*); o SHA completo é a chave em `tags`. Duas
  versões no mesmo commit partilham uma chave: `"<sha>": "1.3.4, 1.3.3"`.
- **Um site sem tags cujo repositório fundiu o ramo da próxima major** (v2.vuejs.org: o ramo `2.0` entrou no master
  horas antes de a 2.0.0 chegar ao npm): o instantâneo da última versão 1.x cai depois da fusão e recebe o texto da
  2.0. A linha antiga passa a ser uma fonte própria cujo `branch` em `eras` é o SHA completo do último commit do
  master antes da fusão; `before` não serve, porque a lista de commits até esse instante também traz commits do ramo
  fundido, e o mais recente deles leva a cadeia de primeiros pais para dentro dele.
- **Um site cujas páginas geradas são sincronizadas com o código antes da release** (biomejs.dev: as páginas de regras
  e as referências da CLI e da configuração chegam como commits «synchronize to `<commit do código>`»): um instantâneo
  «antes da próxima versão» já traria as regras da próxima. O instantâneo de uma versão é o último commit antes da
  primeira sincronização de um commit do código que não está na release
  (`git merge-base --is-ancestor <commit> <gitHead da versão>`); enquanto o site vivia no repositório do código, é o
  próprio commit da release.
- **Um componente cujo texto vive no seu próprio ficheiro** (`<PackageManagerBiomeCommand command="check" />`): o
  comando é construído a partir do ficheiro do componente do mesmo instantâneo, e a revisão da página inclui esse
  ficheiro — os sites mudam esses templates (`npx @biomejs/biome` → `npx biome`).
- **Antes do descarregamento completo, liste o que as páginas inserem.** O `git grep` num clone *bare* mostra cada
  alvo de inclusão e a sua extensão: um leitor que só aceitava extensões de código perdeu em silêncio a saída de
  comandos sem extensão e o `foundry.toml`, e foi preciso um segundo descarregamento. A saída gravada do terminal traz
  cores ANSI. Depois do descarregamento, procure no corpus com `grep` restos de `[!include` e `{{#include`.
- **Um site que mudou de pastas** (mdBook `src/` → Vocs `vocs/docs/pages` → `src/pages`): derive as regras de
  `slug_rewrite` com um script que emparelha os títulos dos documentos entre os períodos e verifique em
  `index/passages.json` que uma chave de secção (`slug` e `section`) só é partilhada por fontes da mesma família; uma
  edição antiga sob outra chave rouba o lugar da nova nos resultados.
- **Factos sobre as versões que estão em JSON, e não na documentação** (Node.js: o calendário e a lista de todas as
  versões com o npm, o V8 e o OpenSSL incluídos): um leitor pequeno copia as datas e as versões dos ficheiros oficiais
  e não tira conclusões próprias; o calendário muda. Sem ele, a instância não sabe responder se uma versão ainda tem
  suporte.
- **Um registo de alterações ao lado de um corpus de documentação**: aproveite o título da versão e as alterações de
  destaque (Notable Changes), corte a lista de commits e marque as versões de um segundo produto («npm-11.0.0»), para
  que o filtro de versões nunca as misture com as do primeiro.
- **Duas numerações numa instância** (Foundry 1.8 e forge-std 1.8): marque a segunda (`forge-std-1.17.0`, campo
  `version_prefix` nas releases) para que o filtro de versão não as misture.
- **Um ramo de documentação que passou para uma pré-versão** (Drizzle: em dezembro de 2025 o `main` do site recebeu a
  documentação da beta 1.0 e agora instala `drizzle-orm@rc`): uma instância de versões estáveis termina os
  instantâneos do site no último commit antes dessa fusão, as versões estáveis posteriores partilham essa chave, e o
  que nelas mudou vem dos registos de alterações. Antes de confiar no instantâneo mais recente, veja os respetivos
  comandos de instalação (`@rc`, `@beta`, `@next`).
- **Separadores cujos nomes ficam no contentor** (MDX do Astro: `<Tabs items={['PostgreSQL', 'MySQL']}>` com `<Tab>`
  sem nome, `<CodeTabs items>` em que cada bloco de código é um separador): rotule cada separador a partir de `items`,
  senão os exemplos de todos os dialetos juntam-se num só código sem rótulo. Os excertos MDX importados com
  propriedades (`<InstallPackages lib='pg'/>`, `{props.lib}`) são expandidos com os valores substituídos, também
  dentro de células de tabela (campo `astro_mdx` do `ghdocs-history`). Antes do descarregamento completo, execute o
  leitor offline sobre todos os instantâneos de um clone bare e conte os restos de tags de componentes e de `{props.`.
- **Tutoriais que repetem um passo em cada separador sob título próprio** (quatro «Push your changes to the database»
  numa página) ocupam todos os lugares do resultado para o nome de um comando: `max_per_doc` 1 deixa um lugar para
  essa página.
- **Um registo de alterações com um ficheiro por versão** (`changelogs/drizzle-kit/0.31.4.md`) começa diretamente numa
  secção: o título vem do caminho (`path_title`), e a versão também (`path_version`), com o rótulo do pacote.
- **Uma descrição de pacote npm acima do teto de resposta** (drizzle-orm com centenas de builds de ramo: 65 MB) é
  descarregada comprimida: campo `gzip` do `npm-versions`.
- **Um site que mudou páginas de lugar muitas vezes** (Prisma: Gatsby, Docusaurus, Fumadocs, cada um com as suas
  pastas): os pares de renomeação para `slug_rewrite` vêm dos redirecionamentos do próprio site (`static/_redirects`,
  `vercel.json`), seguindo a cadeia até uma página viva no instantâneo mais recente; o par só se mantém quando a
  página antiga e a nova partilham o fim do endereço ou o título e nunca aparecem na mesma versão. As páginas
  renomeadas sem redirecionamento formam pares da mesma maneira, pelo título e por duas palavras finais do endereço.
- **Um ramo vivo que guarda cópias de versões antigas ou antevisões da próxima** (`orm/v6`, `docs.v6`, `next/`,
  `v8/`): exclua-as, senão cada instantâneo traria páginas antigas sob números novos. Um patch de uma linha antiga
  lançado depois do próximo major (6.19.1 depois de 7.0.0) partilha o último instantâneo da sua própria linha.
- **Um ramo com uma pasta por versão** (Prisma 1: `docs/1.0` … `docs/1.34`): uma tag, a versão vinda da pasta
  (`path_version`) e uma regra `slug_rewrite` que remove a pasta da versão, para que o texto idêntico de versões
  diferentes se funda.
- **Um repositório renomeado** (prisma/prisma → prisma/orm): para o nome antigo a API do GitHub responde com um
  redirecionamento, que a lista branca recusa; declare o nome novo.
- **Excertos MDX partilhados com condições sobre propriedades** (`{props.database && (<ul>…</ul>)}`,
  `${props.x.toLowerCase()}` num template de `<CodeBlock>`): avalie as condições antes da substituição, senão uma
  propriedade vazia deixa JSX em bruto.
- **O leitor é testado offline em todos os instantâneos** sem descarregar imagens: um clone parcial
  (`git clone --bare --filter=blob:none`) e depois os blobs necessários num só lote (`git fetch --stdin origin` com os
  SHAs). O `git ls-tree -l` pede o tamanho dos blobs e descarrega cada blob em falta, um a um — deixe o `-l` de fora.
- **Referência TypeDoc guardada como markdown no repositório** (pasta `docs/` do jose): o leitor
  `ghdocs-history-typedoc` transforma os subtítulos dos membros ("Parameters", "Returns", "Call Signature") em rótulos
  dentro da secção (`inline_titles`) e corta as secções repetidas em todas as páginas (`drop_titles`: "💗 Help the
  project", "Defined in" com uma linha de código que muda a cada release e impede a fusão das secções entre edições).
- **Um número de versão impresso em todas as páginas** (o import do Deno `deno.land/x/jose@v3.20.4/…`) faz de cada
  release uma nova edição de cada página; `list` mostra a contagem antes do descarregamento. Essas tags vão para uma
  fonte própria na mesma entrada de `families` e são descarregadas em paralelo; as secções idênticas ainda se fundem
  na cache de excertos.
- **`ghdocs-history` sem `folders` lê `docs/`**: uma fonte só de ficheiros da raiz (`files`) precisa de
  `exclude: ["/"]`, senão repete a documentação da fonte vizinha.
- **Uma versão do pacote publicada sem README** (next-themes 0.3.0) vai buscar o README da tag dessa versão como fonte
  própria; uma regra `slug_rewrite` dá-lhe a chave do README do pacote, e as secções inalteradas fundem-se num só
  excerto com todas as versões.
- **Versões sem tag e sem `gitHead`** (next-themes 0.0.1–0.2.1) vão buscar os ficheiros do repositório ao último
  commit do ramo principal antes da publicação da versão no registo npm (`time`); duas versões no mesmo commit
  partilham a chave: `"<sha>": "0.1.0, 0.0.16"`.
- **Um pacote que nunca saiu do 0.x** precisa de `version_line_depth: 2`, senão todas as versões caem numa só linha
  «0» e o filtro de versão não distingue 0.4 de 0.3.
- **Depois de um leitor novo, compare os títulos do ficheiro em bruto e do documento gravado** em cada página (títulos
  fora de blocos de código, a partir de `raw/`): as páginas do nuqs perdiam secções inteiras quando uma
  correspondência preguiçosa do par `<HumanContent>`/`<LLMContent>` avançava até ao bloco seguinte, e uma frase
  iniciada pela palavra "import" engolia um delimitador de bloco de código. Uma contagem diferente aponta a página;
  uma secção de demo vazia explica-se.
- **Fontes independentes são descarregadas em paralelo**: um `refresh <id>` desligado do terminal para cada fonte
  longa (o site, um segundo repositório) e um para o resto; cada processo tem a sua própria pausa por host.
- **Uma plataforma com dezenas de pacotes, cada um com a sua própria numeração** (Upstash: `@upstash/redis` 1.39,
  `qstash` 2.12, `vector` 1.2, os clientes Python…): cada versão leva o nome do pacote. Valores de tag «redis-1.39.0»
  em `ghdocs-history` e `ghcode-history`, `version_prefix` em `npm-versions`, `npm-tarball-files`, `pypi-versions`,
  `ghreleases` e `ghreleases-stable`; uma tag de monorrepositório `@scope/pkg@x.y.z` passa a «pkg-x.y.z». Senão,
  `version: "1"` mistura vinte produtos e a lista de linhas não diz nada.
- **Um campo `readme` vazio no registo npm não significa que o tarball não tenha README** (20 pacotes `@upstash`,
  entre eles `redis` e `qstash`). Decida as fontes de README pelo número de versões estáveis, obtenha o ficheiro do
  tarball com `(?i)^readme(\.\w+)?$` e trate os poucos «без файла» como exceção.
- **Pastas de exemplos com os mesmos nomes em vários repositórios** (`examples/nextjs` em sete SDKs) partilham uma
  chave de secção: `name_prefix` do `ghexamples` (nome do repositório). O varrimento de chaves partilhadas também
  apanha um pacote que vive no npm e no PyPI com o mesmo nome (`qstash` → `name_prefix` «qstash-py» no PyPI).
- **Um produto removido do site de documentação** (Upstash Kafka) vem do commit anterior à remoção:
  `commits?path=<pasta>` dá o commit que o apagou, o pai desse commit é o instantâneo; a fonte não leva versão. O
  Mintlify escreve o bloco «Documentation index» com maiúscula ou minúscula — o leitor reconhece os dois.
- **Uma chamada mostrada em muitas linguagens** (resend.com: cada endpoint em onze) — o campo `drop_code` do leitor
  `sitemap-mintlify` lista os títulos dos blocos de código que não entram (`["PHP", "Python", …]`); primeiro um censo
  dos títulos de algumas páginas, e descartar pelo nome, nunca manter pelo nome: os guias intitulam os blocos com o
  caminho do ficheiro (`app/api/send/route.ts`).
- **Antes de uma fonte de README do npm, ver `dist.unpackedSize`.** Um pacote que já levou consigo a própria aplicação
  (react-email 1.x–4.x com o servidor de pré-visualização) tem tarballs acima do limite de 50 MB, e a fonte inteira
  falha no primeiro deles. Se o README repetir o site, retirar a fonte — e retirar os seus tarballs de `raw/` antes do
  arquivo (encontram-se pelo `url` no cabeçalho de cada ficheiro guardado), senão serão eles a maior parte do arquivo.
- **README do GitHub quando os tarballs de todas as versões pesam gigabytes** (`sanity` — 10 GB descomprimido,
  `@sanity/cli` — 5 GB): `npm-readme` com `files` em raw.githubusercontent.com no `{ref}` (`gitHead`, senão `tag`);
  vários modelos para um pacote que mudou de repositório, e um modelo com a tag escrita por inteiro
  (`refs/tags/@sanity/cli@{version}/…`) quando as tags levam o nome do pacote. Uma descrição de pacote acima de 50 MB
  (milhares de builds canary) passa com `gzip: true`; os pacotes com numeração própria recebem `version_prefix`
  (`client-`).
- **Uma referência TypeDoc ao lado do site** (reference.sanity.io: 3612 páginas, metade de todos os excertos) —
  `sitemap-md-suffix` com `md_suffix: "/index.html.md"`, `drop` para as linhas «Defined in: src/…» e
  `heading_floor: 3`, para que um excerto guarde uma propriedade inteira e não o seu «Returns». Se as páginas do
  site para palavras simples (`Reference`, `Array`) ainda se afogarem sob a referência, aumentar `fusion_depth` por
  medição (20 deu «como o modelo» 7 → 10 em 10).
- **Uma referência TypeDoc cujas páginas markdown estão listadas no `llms.txt`** (PixiJS 8, PixiJS 3D:
  pixijs.download/v8.23.0/docs) — leitor `llms-typedoc`: `heading_floor: 3` mantém um membro de classe inteiro como um
  excerto (268 páginas traziam 28 850 subtítulos «Parameters», «Returns», «Default»), e `skip_inherited: true` retira
  os membros que o TypeDoc copia das classes-mãe para cada página (4765 de 6865) e deixa uma lista «Inherited members»
  com a origem de cada um. O construtor fica sempre. O leitor só aceita ligações dentro do `within` da própria fonte,
  pelo que um `llms.txt` comum ao guia e à referência pode alimentar duas fontes. As linhas antigas da mesma
  referência (HTML, um só modelo) entram como uma família com um `slug_rewrite` que tira a versão da chave da página:
  o texto idêntico de linhas vizinhas é indexado uma vez.
  Um membro mantém-se quando a classe-mãe não tem página no corpus: o TypeDoc escreve essa origem em texto simples
  (`PixiMixins`) ou liga a uma página que o `llms.txt` não lista (`AccessibleOptions`). A primeira construção retirava
  também estes membros e perdeu 638 descrições (`accessible`, `cullArea`); depois de qualquer construção com
  `skip_inherited`, compare as origens dos membros retirados com a lista de páginas.
- **Gémeos markdown em que só parte das páginas tem título** (qdrant.tech: a documentação e o blogue começam com
  «# Título», os artigos não) — leitor `sitemap-md-h1`: uma página sem «# » tira o título do `<h1>` da página HTML e,
  sem `<h1>`, do `<title>` sem `title_strip` (« - Qdrant$»); `exclude` retira as páginas-lista de uma secção.
  `sitemap-md-suffix` daria a esse artigo o nome do primeiro subtítulo e cortaria esse subtítulo do texto.
- **Um ficheiro de configuração com dezenas de milhares de caracteres** (`config/config.yaml` do Qdrant 1.20: 25 565
  caracteres num só excerto) — `ghcode-history` com `outline: ["yaml"]`: uma secção por chave de topo e por chave um
  nível abaixo, cada uma com os comentários por cima. Secções curtas aninhadas colam-se ao pai; chaves de topo nunca.
- **Um ficheiro OpenAPI por versão** (Qdrant: 29 linhas minor) — uma fonte `openapi` por versão, todas numa entrada
  de `families`, e `slug_rewrite` que corta a versão do nome do documento (`^qdrant-\d+(?:-\d+){1,2}-rest-api-` →
  `rest-api-`): sem nome comum as edições não se fundem; com ele, secções iguais de versões diferentes tornam-se um
  excerto (12 243 → 10 652).
- **Uma referência TypeDoc gerada dentro de um site Starlight, só em HTML** (fabricjs.com/api, plugin
  starlight-typedoc: não há páginas markdown nem no repositório nem no site) — leitor `sitemap-starlight-typedoc`, os
  mesmos dois campos de `llms-typedoc` aplicados ao HTML. Um membro só é retirado quando a linha «Inherited from» liga
  à classe-mãe: uma classe-mãe escrita em texto simples não tem página própria (`SelectableCanvas` para `Canvas`, 146
  membros), e o membro não está descrito em mais lado nenhum, por isso fica. Antes de confiar em `skip_inherited` num
  site novo, conte as origens sem página.
- **Tags de release sem pontos** (fabricjs/fabric.js: `v740` é 7.4.0) — leitor `ghreleases-tag-version` com
  `tag_version: [expressão, substituição]`. O leitor comum lê «740» como versão, e o filtro pela linha «7» não
  encontra as notas. O `smoke` mostra o sintoma como «nem todos os documentos têm versão» quando uma tag tem uma letra
  (`v542b`); veja as linhas de versão das releases mesmo quando a verificação passa.
- **Um site Kirby CMS guardado no repositório** (svgjs.dev: um ramo por linha da documentação, `source-3.2` …
  `source-2.7`; uma página é uma pasta com `default.txt`, onde os campos `Title:` e `Text:` são separados por `----`)
  — leitor `ghdocs-kirby`, os mesmos campos de `ghdocs-history` com `extensions: ["default.txt"]` e o SHA de cada ramo
  em `tags`. Sem ele, o `----` debaixo de `Title:` lê-se como sublinhado de título e cada página chama-se «Title: …»;
  o leitor também converte as ligações Kirby `(link: … text: …)` em markdown. `site` com `{version}` dá o endereço de
  cada linha; `slug_rewrite` retira os prefixos numéricos das pastas (`14-plugins` e `15-plugins` são a mesma página).
- **Plugins cujo major não é o do núcleo** (svg.panzoom.js 2.x funciona com SVG.js 3, e svg.draggable.js 3.0.0 com o
  nome antigo também) — um `version_prefix` por plugin (`panzoom-`) e, nos prompts e no README, que linha do plugin
  corresponde a que núcleo, segundo as dependências no registo npm, não segundo os números de versão.
- **Um site com marcação própria por tags, guardado no repositório** (paperjs.org, o sistema woods: `<title>`,
  `<api Path.Circle(center,radius) />`, `<paperscript>`, `<note>`, `<page "/…/" />`) — leitor `ghdocs-woods`, os
  mesmos campos de `ghdocs-history`; o título da página vem da sua pasta (`path_title`), o endereço de um mapa `site`
  explícito, verificado no site. O repositório não tem tags, mas tem um commit por release («Release version …»): leia
  o site nesses commits com a versão do pacote como etiqueta, senão a pesquisa na linha mais descarregada (0.12) não
  encontra os tutoriais, porque um único instantâneo só leva a etiqueta mais recente.
- **Uma referência de API dentro do pacote npm** (paper: `dist/docs/classes/*.html`, o modelo JSDoc do próprio
  projeto; o site só mostra a versão mais recente) — leitor `npm-tarball-classdocs` com `versions`, `match`, `cite` e
  `skip_inherited`. Calcule o hash do texto convertido, não do HTML: as páginas de versões vizinhas diferem na
  marcação em volta do mesmo texto (349 páginas, 153 textos diferentes). Exemplos que são páginas HTML com um script
  embutido passam por `ghcode-history` com `html_pages: true`.
- **Uma referência dr.js: uma só página HTML para toda a API** (Snap.svg `doc/reference.html`: um menu de seiscentas
  ligações e duzentos blocos `<article id="Element.attr">`) — leitor `ghdocs-history-drjs`: uma secção por bloco, os
  títulos internos em linhas a negrito. O nível do título de um método muda entre versões (`<h4>`, `<h3>`, `<h2>`), e
  um leitor HTML genérico dividiria cada versão à sua maneira. Quando quase todo o corpus é um só documento, escreva
  os alvos de `quality` como secções (`api-reference#paper-circle-x-y-r`): um alvo-documento conta qualquer uma das
  suas secções como acerto, e a primeira medição aqui deu 10 em 10 que não queriam dizer nada.
- **Conteúdo que está no cabeçalho YAML e não no texto da página** (svgo.dev: os parâmetros de um plugin, com
  descrições e valores por omissão, ficam no bloco `svgo:` do ficheiro `.mdx`, e o site desenha uma tabela a partir
  dele) — o leitor `ghdocs-history-svgo` passa o bloco para o texto como secção «Parameters». `ghdocs-history` só
  aproveita `title` do cabeçalho; por isso, antes de confiar numa fonte Docusaurus, abra uma página no site ao lado do
  seu ficheiro: o que o site mostra e o corpo do ficheiro não tem vem do cabeçalho ou de um componente. O leitor
  detém-se numa linha do bloco que não entende, em vez de saltar um parâmetro.
- **Uma consulta de verificação tem de ser o que o nome diz.** `ua_query` só pode ter cirílico: um identificador
  latino («viewBox») dá um token, e três verificações do `smoke` falham como se houvesse texto cirílico no corpus.
- **Uma especificação em várias edições** (`svg`: SVG 1.1, o instantâneo do SVG 2 e o rascunho dos editores do SVG 2;
  um módulo CSS como publicação do W3C e como rascunho dos editores) — uma fonte por edição com a sua `version`, todas
  na mesma entrada de `families`, e os números das secções ficam só no título do documento. A numeração difere entre
  edições («Paths» é o capítulo 8 do SVG 1.1 e o capítulo 9 do SVG 2), e com o número no título a mesma secção de três
  edições ocupa três lugares em três. Leitores: `svg-chapters` para uma edição em várias páginas cujo título de
  capítulo está em `<h1>`, `spec-html-edition` para uma página única (`spec-html` com `version` e `prefix`).
- **Edições geradas por ferramentas diferentes diferem na tipografia, não no texto** (o rascunho do SVG 2 é gerado
  pelo Bikeshed e põe os nomes dos elementos em `<code>` e um apóstrofo tipográfico onde o instantâneo não tem nem uma
  coisa nem outra) — antes de contar com excertos fundidos, faça `diff` de um capítulo inalterado de duas edições.
  Depois de o leitor retirar as marcas de código em linha e endireitar o apóstrofo, fundiram-se 1086 excertos, e a
  lista `versions` de um excerto mostra agora onde o rascunho se afasta da publicação.
- **As fórmulas em MathML desaparecem sem aviso**: os analisadores de HTML partilhados saltam a subárvore `<math>`, e
  uma secção sobre a conversão dos parâmetros de um arco fica com palavras e sem fórmulas. Conte `<math` nas páginas
  antes de escolher um leitor; `svg-chapters` e `spec-html-edition` escrevem a fórmula como uma linha de texto (`x_1`,
  `(a) / (b)`, `sqrt(...)`, uma matriz como linhas separadas por «;»).
- **Procure o endereço do rascunho atual dos editores na página de rosto da publicação** («Latest editor's draft»),
  não por hábito: svgwg.org servia uma cópia do rascunho do SVG 2 um ano mais antiga do que o instantâneo publicado,
  enquanto o rascunho vivo está em w3c.github.io.
- **Uma instância por tarefa, muitas bibliotecas** (`pdf-js`: 23 pacotes npm para PDF em JavaScript) — quando a
  pergunta parte de uma tarefa e nenhuma biblioteca a cobre sozinha. Cada pacote recebe o seu `version_prefix`
  («pdf-lib-1», «pdfjs-dist-6»): sem ele a linha «4» significa uma dúzia de pacotes ao mesmo tempo. `ghdocs-history`
  não tem esse campo, por isso o prefixo vai diretamente nas etiquetas de `tags` («v0.21.0» → «pdfkit-0.21.0»). O mapa
  «tarefa → biblioteca» fica escrito em `prompts/search.txt`, e o prompt manda o modelo pesquisar sem `version` quando
  o utilizador nomeia uma tarefa. O resultado por palavras próprias é mais baixo do que o habitual (5 de 10): várias
  bibliotecas respondem à mesma tarefa e repartem os lugares.
- **Um README tirado do pacote custa o pacote inteiro no armazém em bruto.** `npm-tarball-files` descarrega o tarball
  de cada versão, e o armazém em bruto guarda-o: 30 versões de `mupdf` e cinco de `pdfjs-dist` deram um arquivo de
  264 MB. Calcule a soma de `dist.unpackedSize` das versões antes de o escolher; prefira `npm-readme` (o ficheiro do
  repositório no commit da versão) e deixe os tarballs para pacotes pequenos, para versões sem commit e para ficheiros
  que só existem no pacote (um `.d.ts` com JSDoc como referência de API — nesse caso limite as versões com uma
  expressão `skip_versions` que salta tudo menos as indicadas).
- **`folders: []` não significa «sem pastas»**: `ghdocs-history` lê então a pasta `docs` por omissão, e uma fonte
  declarada para sete ficheiros do Puppeteer trouxe todo o nível superior de `docs/`. Com uma lista `files` explícita,
  junte `exclude` para o resto dessa pasta e veja a lista de chaves de documentos depois da primeira execução.
- **API escrita em diretivas Sphinx, não em títulos** (a referência JavaScript do MuPDF:
  `.. method:: PDFPage.prototype.applyRedactions(...)`) — o leitor `ghdocs-history-jsdomain` transforma cada diretiva
  num título; só com `sphinx: true` uma página de 134 métodos tinha cinco secções e nenhum excerto nomeava o seu
  método.
- **Uma API em C cuja referência são os ficheiros de cabeçalho** (MuPDF: as páginas da documentação cobrem parte das
  funções, a descrição de cada uma está num comentário acima da sua declaração) — leitor `ghcode-history-ch`: uma
  secção é um grupo de declarações separado por uma linha em branco, com o comentário como texto e as declarações como
  código; o título é o que o grupo declara («fz_open_document()», «fz_document_drop_fn», «struct fz_page»). O
  `ghcode-history` com `outline: true` só divide nos comentários Doxygen «/** … */»: metade dos cabeçalhos do MuPDF e
  todos os anteriores à 1.17 usam «/* … */» simples, e um ficheiro desses, de 35 mil caracteres, ficava numa só secção
  sem um único nome de função.
- **A assinatura fica fora do título** (PyMuPDF: `.. method:: get_text(option, *, clip=None, …)` dentro de
  `.. class:: Page`) — o leitor `ghdocs-history-pydomain` intitula a secção «Page.get_text()» e põe a assinatura
  completa na primeira linha do corpo. A assinatura muda entre versões, e com ela no título o mesmo método de versões
  diferentes recebia chaves de secção diferentes e ocupava vários lugares nos resultados; só com o nome, as versões
  fundem-se numa.
- **Um site que mudou de estrutura entre versões** (MuPDF: `docs/tools/mutool-draw.rst` desde a 1.26,
  `docs/src/mutool-draw.rst` na 1.22–1.25, `docs/manual-mutool-draw.html` antes) — cada estrutura entra como fonte
  própria, e os nomes da mesma página são reunidos com `slug_rewrite` no `config.json`; sem isso uma página ocupa três
  lugares nos resultados.
- **Veja os níveis dos marcadores de um livro em PDF antes da primeira execução**: o `depth` do `pdf-outline` conta a
  partir de zero. Para o «MuPDF Explored» (partes, capítulos, secções) `depth: 2` deu 227 documentos de poucas
  centenas de caracteres, `depth: 1` deu 49 capítulos. `engine: "pdfium"` retirou as ligaduras («ﬁ», «ﬂ») que o pypdf
  deixava em cada segunda palavra.
- **Uma API em C cuja referência só existe como comentários gtk-doc no código** (libvips: o site libvips.org/API é
  construído a partir dos comentários acima das funções e só serve as três linhas mais recentes) — leitor
  `ghcode-history-gtkdoc`: cada comentário «/** nome: … */» passa a ser uma secção com o nome da função
  («vips_resize()»), a declaração, os parâmetros e a descrição; a marcação de ligações do gtk-doc e do gi-docgen
  («@scale», «%NULL», «#VipsKernel», «[method@Image.shrink]») passa a nomes simples. O leitor lê cada ficheiro já ao
  construir a lista, por isso um ficheiro sem esses comentários não dá documento, e um documento é um texto único da
  referência, não um ficheiro único: de 3517 ficheiros de código únicos de 18 linhas ficaram 1272 documentos. A
  segunda leitura vem do armazém em bruto e não consulta a rede.
- **Imprima os caminhos completos ao comparar a disposição de uma pasta entre tags.** Uma sonda que cortava «docs/»
  dos caminhos com uma simples substituição mostrou `docs/src/content/docs/api-resize.md` do sharp 0.34 como
  `src/content/api-resize.md`, e uma fonte para uma disposição que nunca existiu falhou com «nenhum .md permitido».
- **Um manual que descreve as opções como lista de definições, e não como títulos** (pandoc: o `MANUAL.txt` põe cerca
  de cem opções sob o único título «General writer options», cada uma como uma linha-termo «`--toc-depth=`*NUMBER*»
  com a descrição por baixo) — o leitor `ghdocs-history-deflist` transforma cada termo numa secção. O título leva só
  os nomes sem os valores («--toc-depth», «-f, -r, --from, --read»), e o termo inteiro fica como primeira linha do
  texto: a notação dos valores muda entre versões e, no título, daria várias chaves à mesma opção. O mesmo leitor
  retira os atributos de título do pandoc («{.options}») e põe no título o nome completo com pontos tirado do
  identificador («stringify {#pandoc.utils.stringify}» passa a «pandoc.utils.stringify»). `terms: false` mantém só a
  segunda parte: na referência de Lua os termos são parâmetros de funções.
- **Uma consulta de `smoke` na língua do utilizador não pode ter nenhuma palavra latina.** O `ua_query` «Як
  перетворити Markdown на PDF» falhou três verificações de uma vez: o índice de palavras guarda letras latinas, por
  isso «Markdown» e «PDF» deram tokens e a pesquisa encontrou documentos onde se esperava zero.
- **A linha mais recente vem do site construído, as mais antigas do repositório** (pdf-python: pikepdf, Camelot,
  pyHanko e mais cinco). Um site Sphinx constrói a referência da API a partir das docstrings, por isso a pasta de
  documentação só tem marcadores `automodule` e a referência completa existe apenas nas páginas construídas: a linha
  mais recente é lida por `sphinx-html`, as mais antigas por `ghdocs-history` nas suas tags, e a tag mais recente fica
  fora da segunda fonte. As duas fontes dão nomes diferentes à mesma página («pikepdf-topics-pages» e
  «pikepdf-docs-topics-pages»): uma regra `slug_rewrite` e uma entrada `families` no `config.json` fazem delas uma
  única secção; sem isso, cada resposta mostra a página duas vezes (257 excertos reunidos em pdf-python).
- **Releases que o autor marca como pré-lançamento dão uma fonte vazia.** Cada release do pyHanko no GitHub traz
  `prerelease: true`, porque a biblioteca ainda é 0.x, e `ghreleases-pattern` descarta os pré-lançamentos; a listagem
  falhou com «nenhuma release com tag conforme `tag_pattern`». Olhe para o campo `prerelease` antes de declarar a
  fonte; quando todas as releases o trazem, o registo de alterações vem do site.
- **Um espelho sem tags é fixado por commit.** O espelho do ReportLab no GitHub deixou de criar tags na versão 3.5.0.
  Cada versão posterior é o último commit do espelho no dia em que o PyPI publicou essa versão
  (`/commits?until=DATA&per_page=1`), e o hash do commit fica em `tags` no lugar da tag.
- **Não pare um processo, nem espere por ele, com um padrão que a sua própria linha de comandos contém.**
  `pkill -f "engine --instance X"` mata a shell que o executa, e `until ! pgrep -f …` nunca termina, porque o padrão
  faz parte da linha de comandos dessa shell. Escreva o padrão com parênteses retos
  (`pgrep -f "[e]ngine --instance X"`) ou use o PID.
- **Um site no modelo Tailwind UI Protocol guardado no repositório** (docs.uploadthing.com: tags
  `<Property name type since>`, `{{ tag, since }}` depois dos títulos, `docsMetadata({ title })`) — `ghdocs-history`
  com `protocol_mdx: true`: uma opção sai com nome, tipo, valor predefinido e a versão em que apareceu, um título como
  «createUploadthing (function, since 5.0)» sem aspas de código, e assim `title_match` reconhece-o como identificador
  («como o modelo» 9 → 10 em 10, em `onUploadComplete`). Uma fonte por minor a partir da sua última tag; quando o site
  mudou de framework (Nextra `docs/src/pages/x.mdx` → App Router `docs/src/app/(docs)/x/page.mdx`), `slug_rewrite`
  leva as duas chaves a um só nome.
- **Dezenas de tags de uma mesma pasta de documentação** (`payload`: `docs/` na última tag de 163 minors) — uma fonte
  `ghdocs-history` por major com as tags de todas as suas minors em `tags`, a mais recente primeiro, e não uma fonte
  por tag: o leitor descarrega uma só vez o ficheiro que aparece em várias tags da mesma fonte, e assim são 2956
  descarregamentos em vez de ~18 000 (cinco horas a 0,3 s). A tag mais recente vai primeiro — é dela que o leitor tira
  o endereço do ficheiro.
- **Um site que guarda cada versão como pasta de um mesmo commit** (kafka.apache.org em Hugo: `content/en/07` …
  `content/en/44`) — uma fonte por pasta com a sua `version`, todas num grupo de `families`; a árvore de uma pasta é
  `trees/SHA:content%2Fen%2F41?recursive=1` (barras codificadas). As páginas que só nomeiam HTML gerado com um
  shortcode (`include-html` das tabelas de configuração) recebem-no inserido como o template do site faz, senão a
  página tem uma frase. A pasta de uma versão aparece antes do lançamento: só entra quando existe a tag estável.
- **O excerto mais longo depois da primeira construção** é uma verificação barata do leitor: ordenar
  `index/passages.json` pelo tamanho do texto. Um excerto de centenas de milhares de caracteres é um bloco de código
  que nunca fechou — no Kafka 2.5 o HTML vinha estragado do próprio site (`<code><code></code>` sem `<pre>`), e a
  página inteira do protocolo tornava-se um só excerto.
- **Exemplos de código que o site insere na construção** (docs.nats.io: `<div class="nats-example" data-type=…>`
  preenchidos a partir dos repositórios dos clientes por `scripts/fetch-examples.js`) não estão no texto da página. A
  instância do servidor fica com a prosa; os exemplos da linguagem de que a família precisa vão para a instância do
  cliente, a partir da pasta que o script de construção indica (`docs-io-nats-examples/` do nats.js). O `.md` vivo de
  um site assim repete cada exemplo em oito linguagens — por isso as páginas vêm do repositório, não do site.
- **Documentação em Snooty rST** (MongoDB: manual do servidor, mongosh, Database Tools, drivers) — o leitor
  `snooty-history`: páginas `.txt`, `include`/`literalinclude`/`sharedinclude` (excertos partilhados de
  `10gen/docs-shared`), separadores nas duas notações, passos e extratos YAML dos ramos antigos, constantes `{+x+}` de
  `snooty.toml` e `conf.py`, substituições com valores aninhados, diretivas de objeto como títulos. Procurar os restos
  com um censo do corpus (`|x|`, `{+x+}`, `:ref:`, spans crus) e corrigir o leitor até zero; o que fica são blocos
  literais, onde a marcação é mesmo crua.
- **Não descarregar pela rede um repositório de documentação enorme**: clone bare (`git clone --bare`) e a ferramenta
  `tools/seed_snooty_store.py --instance <domínio> --clone owner/repo=caminho` semeia o armazém em bruto com cada blob
  pelo seu sha no endereço raw.githubusercontent.com (mapa sha → endereço junto ao armazém), só os ramos e pastas de
  `sources.json`; pela rede só as árvores dos ramos via API; depois `build` sem rede (32 mil páginas em 12 minutos em
  vez de sete horas). Um blob igual em 20 ramos fica guardado uma vez.
- **O tarball de um pacote com âmbito** (`@types/mongodb`) é servido num endereço com "/" literal
  (`/@types/mongodb/-/…`), não `%2F`: as duas formas têm de estar em `within`, senão todas as versões ficam "sem
  ficheiro". DefinitelyTyped, `@nestjs/*` e pacotes pré-compilados (`@mongodb-js/zstd`) não trazem README no tarball:
  para tipos usar `index.d.ts` (`kind: types`), remover as outras fontes de README.
- **Site construído a partir da pasta `docs/` do próprio repositório de código** (docs.ollama.com a partir de
  `docs/*.mdx` de `ollama/ollama`): a fonte do site e o histórico da pasta dão a página atual duas vezes com chaves
  diferentes (`faq` e `docs-faq`), e ela ocupa duas de cinco posições. `slug_rewrite` `^docs-` → `` e uma entrada de
  `families` para as duas fontes juntam-nas numa posição; textos iguais fundem-se num excerto.
- **Código em Go ou Python**: o campo `outline` do leitor `ghcode-history` como lista de linguagens (`["go"]`,
  `["python"]`) divide o ficheiro pelas declarações de nível superior juntamente com o comentário acima delas (em
  Python também os métodos da classe, variantes `@overload` como uma secção). `outline: true` mantém o sentido antigo
  para as instâncias já verificadas.
- **Uma família de três ou mais instâncias**: uma cadeia noturna de passos pesados (vetores um após o outro, smoke e
  quality depois de cada um), os relatórios por temporizador continuam enquanto a cadeia vive. `ua_query` em
  `checks.json` é apenas cirílico (uma palavra latina faz falhar a verificação), e a versão de prova é uma linha
  (`"9.11"`), não uma versão completa, quando há centenas de linhas.
- **Um monorrepositório cujos pacotes marcam os seus próprios lançamentos** (js-contrib: 3396 tags de 78 pacotes em
  145 commits; Collector: 7094 tags de módulos em 195): a chave em `tags` é o SHA completo do commit do lançamento,
  assim a árvore é obtida uma vez por commit, e cada pacote recebe fontes próprias só com os seus lançamentos,
  rotuladas com o seu nome (`instrumentation-pg-0.55.0`); senão o README traz as versões dos vizinhos no commit. Um
  pacote retirado de `main` vai buscar o registo de alterações ao commit do seu último lançamento.
- **Código e testes de centenas de lançamentos**: dezenas de milhares de revisões de ficheiros, horas pela rede um a
  um. `./df <domínio> list` obtém as árvores pela API, `tools/seed_git_store.py --clone dono/repo=caminho` põe cada
  blob de um clone bare no armazém em bruto sob o endereço que o leitor vai pedir, e `build` corre sem rede (35 mil
  ficheiros em segundos; um clone `--filter=blob:none` descarrega só os blobs selecionados).
- **Um front matter do Hugo guardado num comentário HTML** («`<!--- Hugo front matter … --->`» no topo de cada
  ficheiro das especificações do OpenTelemetry desde 2023): o campo `lead_comment` do leitor `ghdocs-history`; senão o
  nome do ficheiro passa a ser o título e, com `passage_context`, ainda entra em cada vetor. Antes de `vectors`, olhe
  para a primeira linha dos documentos escritos.
- **Documentos que mudaram de repositório** (convenções semânticas: da especificação para um repositório próprio na
  1.21, depois `database/` → `db/`): derive o `slug_rewrite` dos títulos dos documentos, mantenha só os pares que
  nunca coexistem numa versão e ponha as duas fontes numa entrada de `families`; então a edição antiga deixa de tirar
  os primeiros lugares à nova.
- **Qualidade.** A segunda dezena de `quality` («como o modelo»: consultas com os nomes da própria documentação, como
  o prompt manda o modelo escrever) é a meta principal: 10 em 10. Os alvos só crescem com respostas genuínas. Um alvo
  tem de ser uma secção com texto próprio: um documento que é apenas cabeçalho nunca é encontrado como secção. A
  `ua_query` é puramente cirílica: sem dígitos e sem latim.
- **Modo de arquivo**, quando os textos não devem ficar na pasta (licença, tamanho):
  `tar --sort=name -czf <arquivo>.tar.gz -C instances/<domínio> corpus raw` (`--sort=name` coloca revisões parecidas
  de uma página lado a lado, e o gzip comprime um corpus com muitas revisões cerca de duas vezes melhor); descompacte
  numa pasta à parte e compare com o disco; só então apague os `.txt` e `raw/`, comprima `index/passages.json` em
  `passages.json.gz` e faça commit do passaporte e da cache. Um arquivo em vigor por instância; antes de uma
  atualização, volte a descompactá-lo.
- **Correções cosméticas de leitor**, que quase não mudam o resultado, esperam pela próxima atualização da instância
  em vez de um descarregamento próprio.
- **Livros e páginas** são citados como título, autor, editora e ano da edição mais recente.
- **O relatório da instância** termina com os comandos para arrancar e registar o servidor: `./df <domínio> serve` e
  `claude mcp add …` tanto para o WSL como para o Windows — o Claude Code guarda configurações separadas em cada um.
- **Uma suite de testes em JSON** (JSON-Schema-Test-Suite: por ficheiro, um array de grupos «schema + instâncias
  marcadas valid ou invalid»): lido como código, o ficheiro é cortado por tamanho no meio de um schema. O leitor
  `json-test-suite` faz de cada grupo uma secção com a descrição como título. O mesmo grupo está na pasta de cada
  draft; um `variant_pattern` no prefixo da pasta junta as cópias numa só posição do resultado.
- **Uma especificação em várias versões** (JSON Schema draft-03 … 2020-12 do arquivo do IETF): `ietf-text` com
  `version` em cada fonte. As edições -00 e -01 de uma versão têm as mesmas chaves de secção, e as secções idênticas
  fundem-se num excerto com as duas.
- **Um selo dentro de um título** (VuePress `### unevaluatedProperties <Badge text="NEW: draft 2019-09" />`) passa a
  ser uma linha abaixo do título, não parte dele: senão a versão que acrescentou o selo dá à secção uma chave nova, e
  as edições deixam de se fundir. Uma cerca de código indentada fecha juntamente com o item da lista, como no
  markdown-it: um «```» a mais transformava meia página em código.
- **Ajuda escrita em XML com inclusões** (LibreOffice `.xhp`: `<embed href="ficheiro#id">`, `<embedvar>`): a página é
  composta com as inclusões da mesma tag, e a sua edição é calculada a partir das impressões digitais dos elementos
  incluídos, não de ficheiros inteiros. Um ficheiro-coletânea de caminhos de menu muda a cada versão; a impressão
  digital do ficheiro daria uma edição nova a centenas de páginas inalteradas. Leitor `ghdocs-history-xhp`.
- **Um repositório cuja árvore o GitHub devolve truncada** (`LibreOffice/core`, mais de cem mil ficheiros): a árvore é
  lida pasta a pasta (`git/trees/<tag>:<pasta>?recursive=1`, campo `roots`), e localmente um clone parcial só das tags
  necessárias: `git fetch --depth=1 --filter=blob:none origin refs/tags/<tag>:refs/tags/<tag>` — 35 MB de árvores em
  vez de gigabytes; `tools/seed_git_store.py` descarrega só os blobs selecionados.
- **Um leitor que lê páginas já durante a listagem** (inclusões, edições por impressões digitais) não passa por
  `list`: um armazém semeado a partir de um clone não tem validadores, e `list` descarregaria cada página pela rede de
  novo. As árvores das tags são gravadas por `seed_git_store.py --trees`, depois `build` sem rede.
- **Uma referência de API gerada a partir de IDL** (UNO, a partir da qual se constrói api.libreoffice.org): o ficheiro
  é dividido numa secção por membro, a descrição do comentário junto da declaração; dividido por tamanho, separava a
  descrição de um método do seu nome.
- **Páginas MediaWiki** são lidas via `?action=render`: modelos expandidos, sem menu e sem ligações «edit»; o campo
  `start` corta a navegação no topo do conteúdo.
- **Páginas man em AsciiDoc** (Tesseract `doc/*.asc`: títulos sublinhados, listas de definição `'FILE'::`, blocos
  literais `....`, `<<ÂNCORA,…>>`): leitor `ghdocs-history-asciidoc`. Cada termo da lista de definição — uma opção, um
  parâmetro, um código de idioma — passa a ser uma subsecção, e o tipo e o valor predefinido passam a ser a primeira
  linha do texto, não o título: como linhas em negrito dentro de um OPTIONS longo cortado por tamanho, `--oem` não era
  encontrado.
- **Um site Sphinx reescrito em MyST Markdown** (OCRmyPDF a partir do 16.0: `:::{note}`, `:::{list-table}`,
  ```` ```{eval-rst} ````, `` {issue}`…` ``): leitor `ghdocs-history-myst` juntamente com o campo `sphinx` para os
  `.rst` das tags antigas. O ficheiro de notas de versão que cresce a cada tag é lido uma vez, da tag mais recente, e
  as cópias em cada tag ficam de fora.
- **`ghdocs-history` com `folders: [""]`** apanha só os ficheiros da raiz, mesmo com `recursive`: as subpastas
  (`tess3/`, `tess4/`) são listadas em `folders` uma a uma. O `list` mostra isso — conte os documentos por pasta.
- **Muitas ferramentas numa instância** (doc-tools: poppler, ImageMagick, Ghostscript, qpdf, ExifTool e os seus
  wrappers): cada rótulo de versão leva o nome da ferramenta (`poppler-26.10.0`, `imagemagick-7.1.1-47`,
  `ubuntu-24.04`). Senão `version: "10.0"` mistura o Ghostscript 10.0 com o qpdf 10.0.
- **Um projeto no GitLab sem espelho no GitHub** (poppler em gitlab.freedesktop.org): leitor `gitlab-history` — as
  pastas nomeadas de cada tag pela API do GitLab com o id numérico do projeto, um documento por par «caminho, blob»;
  uma tag sem a pasta não dá nada.
- **Um site guardado como HTML no repositório** (ImageMagick `www/`, Ghostscript `doc/*.htm`, ExifTool `html/`):
  leitor `ghdocs-history-html` com `start`/`end` por era do site, `drop` para anúncios, scripts e ícones SVG (o
  `<title>` «Twitter» deles passava a ser o título da página) e `title_strip`. As páginas que mudam uma vez em vários
  lançamentos vêm da última tag de cada linha, não de cada tag.
- **Changelogs numa dúzia de formatos**: leitor `changelog-regex`, o cabeçalho da entrada é uma regex no
  `sources.json` com os grupos `v` e `d`. As páginas man em mdoc (`file`) passam por `ghdocs-history-roff`; cada opção
  de OPTIONS passa a ser uma subsecção — quarenta opções num só excerto escondiam `--mime-type`.
- **Um sitemap cujos `<loc>` são caminhos sem host** (gvisor.dev, Jekyll sem `site.url`:
  `<loc>/blog/2023/06/27/directfs/</loc>`): o `sitemap-html` compara `<loc>` com `within` como texto, e nenhuma página
  passa. O leitor `sitemap-html-rel` transforma primeiro cada `<loc>` em endereço completo relativo ao próprio sitemap
  e mantém a barra final — o host sem ela não é reconhecido como página do site.
- **Marcação que um leitor partilhado já verificado não conhece** (`[TOC]` e tags Liquid do Jekyll no `g3doc` do
  gVisor, front matter TOML `+++` do Hugo no gvisor-website arquivado): um módulo fino chama `ghdocs_history` através
  de um invólucro do contexto cujo `text()` limpa cada página `.md` antes da análise (`ghdocs-history-jekyll`,
  `ghdocs-history-toml`). Um campo novo no leitor partilhado seria um risco de desvio em cada instância já construída
  sobre ele; com o invólucro, o corpus delas fica igual byte a byte.
- **`site` só para ficheiros que o site ainda mostra**: o campo `site` do `ghdocs-history` lista os ficheiros da tag
  mais recente um a um, em vez de apanhar tudo com `g3doc/(.*)\.md`. Uma página que mudou de lugar ou desapareceu
  (`g3doc/checkpoint_restore.md` de 2019) e um ficheiro que o site nunca mostrou (propostas, READMEs de exemplos)
  citam então o seu blob no GitHub na sua própria tag, não um endereço morto do site.
- **Referência de pacotes Go do pkg.go.dev** (netstack do gVisor, `gvisor.dev/gvisor/pkg/tcpip`): o leitor `pkgsite`
  vai buscar a página do pacote raiz e cada subpacote da sua tabela «Directories»; um documento por pacote com
  Overview, Constants, Variables, Functions e Types, cada declaração como bloco de código Go, métodos como subsecções.
  As ligações dos subpacotes trazem `@<versão>` no caminho — retire-a: assim um só prefixo `within` cobre todos e os
  ligações não envelhecem todos os dias. O pkg.go.dev trava os clientes frequentes com 429: o leitor mantém a sua
  própria pausa (campo `pause`, 1,5 s por omissão), enquanto o `pause_sec` da instância para o GitHub continua a zero.
  Um módulo sem tags mostra uma pseudoversão (`0.0.0-<hora>-<commit>`): os seus documentos não têm versão de
  lançamento, e o prompt tem de dizer «pesquisar sem versão».
- **A descrição do próprio gestor de pacotes, de um repositório APT** (`runsc` do gVisor): o leitor `apt-packages` lê
  o índice `Packages` de cada arquitetura (`dists/<suíte>/<componente>/binary-<arquitetura>/Packages`) — um documento
  por pacote com os campos de controlo de cada arquitetura e a descrição longa. Um repositório assim costuma manter só
  a última versão, por isso a fonte responde «o que o `apt-get install` instala hoje» (número, tamanho, somas de
  verificação), não o histórico; o histórico vem das tags.
- **Uma referência cujas entradas de API são diretivas Sphinx do domínio Python** (`Doc/` do CPython:
  `.. function:: dumps(…)` sob `.. module:: json`): sem um título por entrada, a página fica com poucas secções
  longas, e o nome `json.dumps` não aparece em lado nenhum do texto. O campo `python_domain` de `ghdocs-history` dá a
  cada função, classe e método um título com o nome completo e coloca a assinatura abaixo dele como código. Sem ele,
  uma consulta que nomeia uma função devolve a longa introdução da página, e não essa função. O mesmo campo lê o
  cabeçalho de um PEP e os ficheiros de versão de `Misc/NEWS.d`.
- **Um registo de versão presente em muitas tags posteriores** (o ficheiro `Misc/NEWS.d/3.7.0.rst` também está nas
  tags 3.8–3.15): o campo `path_version` tira a versão do nome do ficheiro. Sem ele, o registo da 3.7.0 contaria como
  documento da 3.15.
- **Descarregar mais depressa em blocos:** execute um processo `refresh` por fonte independente; os ficheiros caem na
  mesma pasta `corpus/`, e `manifest` reúne-os depois. Não divida uma fonte `ghdocs-history` por tags: o mesmo texto
  de ficheiro em várias tags passaria a ser vários documentos. O Python levou 55 minutos em quatro blocos e levaria
  cerca de duas horas num só processo.
- **Um site Sphinx que publica cada versão numa pasta própria** (docs.nvidia.com: `…/container-toolkit/1.20.1/`,
  `…/1.6.0/`): a lista de versões (`versions1.json`) cita só as mais recentes — teste as pastas pelos números das tags
  do repositório (`index.html` responde 200 ou 404). Leitor `sphinx-html`: uma fonte com `{version}` na `url` e a
  lista `versions`; as páginas de uma versão são um varrimento das ligações `.html` a partir da página inicial dentro
  da sua pasta, porque os conjuntos de páginas mudam com os anos. O leitor tira as âncoras dos títulos (`#`, ou um
  ícone de tipo de letra U+F0C1 no tema antigo), vai buscar a linguagem do código à classe do invólucro
  (`highlight-console`), rotula os separadores (o sphinx-tabs guarda os nomes em `<button>`, que a análise do HTML
  descarta), mantém cada linha de tabela numa linha e corta o `toctree`. O texto idêntico de uma página em várias
  versões passa a ser um documento com todas elas.
- **Uma fonte `sphinx-html` de muitas versões descarregada em blocos** (scikit-learn.org: vinte pastas 0.15–1.9, cerca
  de 18 mil páginas): dividi-la de vez em várias fontes faria de uma página inalterada em vinte versões vinte
  documentos. Em vez disso, declare fontes temporárias, cada uma com parte das `versions`, e execute um `list <id>` em
  segundo plano por bloco (o leitor lê cada página já na listagem, por isso `list` enche o armazém em bruto e não
  escreve nada no corpus); depois volte à fonte única e execute `build <id>` sem rede. Vinte versões levaram 70
  minutos em quatro blocos. Uma página sem `<h1>` interrompe a listagem; no scikit-learn são stubs de redirecionamento
  (`documentation.html` → `index.html`) e o índice do guia no tema antigo (`user_guide.html` 0.16), e
  `skip_untitled: true` não faz delas documentos, enquanto as suas ligações continuam no varrimento. As pastas de
  aplicações, como o JupyterLite `lite/`, saem por `exclude`. Os blocos servem para um site sem limite de pedidos (o
  scikit-learn.org no GitHub Pages aguentou quatro). O Read the Docs conta os pedidos numa janela de tempo: três
  processos com pausa de um segundo correram 11 minutos sem recusa, seis receberam «429» em poucos minutos, e depois
  disso até dois recebiam; um processo com pausa de um segundo continuou então uma hora sem recusa (optuna). No Read
  the Docs use um só processo e verifique que a página inicial de uma versão responde 200 antes de a declarar: uma
  versão listada como ativa pode não ter build (Optuna v3.1.1 e v3.0.6 respondem 404). O `htmlzip` que o Read the Docs
  oferece é a build `singlehtml`, uma página para a versão inteira, e não substitui o varrimento.
- **Uma referência de API numpydoc no tema novo do Sphinx** (statsmodels.org 0.10–0.15): o tipo de um parâmetro fica
  num `<span class="classifier">` próprio logo a seguir ao nome, sem separador, pelo que a extração do texto cola os
  dois numa palavra («seasonal_orderiterable») e a pesquisa pelo nome do parâmetro não encontra a página. O campo
  `param_types: true` do `sphinx-html` põe « : » entre eles, como faz o tema antigo. Quando um site lento limita a
  velocidade pelo tempo de resposta e não pela pausa, um bloco por versão é mais rápido do que poucos blocos grandes:
  nove versões do statsmodels.org levaram cerca de duas horas em nove blocos, e quatro blocos iam levar cerca de dez.
- **Um livro PDF sem marcadores cujo índice nomeia os capítulos** (LumiTraders, ICT 2022 Mentorship, 407 páginas): o
  `pdf-outline` corta esse livro em fatias de `chunk_pages` páginas com o título «pp. N–M», que nada diz do conteúdo.
  O campo `page_titles`, um objeto «página do PDF (a partir de 1) → título do capítulo», inicia um documento em cada
  página nomeada que vai até à próxima nomeada; as páginas antes do primeiro nome não entram. Os números vêm do índice
  do livro com o deslocamento das páginas iniciais (ali: página do PDF = página do livro + 3), e alguns capítulos são
  verificados pelas primeiras linhas.
- **Um registo de alterações que lista as alterações de uma versão sob os seus release candidates** (NVIDIA: «##
  v1.19.0» diz só «Promote v1.19.0-rc.7 to v1.19.0»; as alterações ficam sob «## v1.19.0-rc.1» … «-rc.7»): `skip` para
  `-rc` deixaria uma linha por versão, e os documentos rotulados «1.19.0-rc.3» não são encontrados pelo filtro
  «1.19.0». O leitor `changelog-prerelease` faz um documento por versão estável com os candidatos como secções; leia o
  ficheiro uma vez, da tag mais recente.
- **Um repositório APT que guarda todas as versões** (nvidia.github.io/libnvidia-container: 28 versões por pacote, da
  mais antiga para a mais recente): o `apt-packages` tira o título da primeira entrada e indicaria a versão mais
  antiga como aquela que o `apt-get install` instala. Leitor `apt-packages-versions`: a mais recente pelo número, uma
  secção «Versions» com as dependências de cada uma, rótulos sem a revisão Debian (`1.20.1-1` → `1.20.1`) e o filtro
  `packages`.
- **Um ficheiro — uma fonte.** O código dos comandos de todas as tags e o código completo da tag mais recente
  sobrepõem-se nessa tag: exclua da fonte da tag mais recente o que a fonte de todas as tags já apanha
  (`^cmd/.+(?<!_test)\.go$`), senão o mesmo ficheiro passa a ser dois documentos com duas chaves e ocupa dois lugares
  no resultado. Do mesmo modo, um módulo Go sem pacote na raiz no pkg.go.dev: a raiz do `pkgsite` é um pacote a sério
  (`pkg/nvcdi`), os outros pacotes públicos vão para `pages`.
- **Conte os excertos por fonte antes de `vectors`.** Uma referência de API que expande todos os tipos aninhados em
  cada página de endpoint (platform.claude.com: `messages/create` tem 140 KB, e as edições Python e TypeScript
  repetem-na com a sua própria sintaxe) deu dois terços de 92 mil excertos; a uns cinco excertos por segundo, são
  cinco horas de vetores. A cache `index/passages.json` existe antes do primeiro ponto: agrupe-a por fonte, diga ao
  utilizador as horas, combine o âmbito e só então comece. As páginas ausentes de `llms.txt` e de `sitemap.xml`, mas
  listadas numa página de índice em markdown (itens aninhados, ligações a partir da raiz do site), vêm pelo leitor
  `md-index`.
- **Notebooks Jupyter** (claude-cookbooks): leitor `ghdocs-history-ipynb` — células markdown como estão, código em
  blocos da linguagem do notebook, da saída só o texto, cortado em `output_chars`; imagens e HTML da saída são
  descartados (22 MB de notebooks deram 2,6 MB de texto). `extensions` tem de incluir `.ipynb`.
- **Um repositório que mudou o formato das tags** (TypeScript SDK `v0.12.3` → `sdk-v0.12.4`, C# SDK `v11.0.0` →
  `Anthropic-v12.0.0`): agrupe as tags pela parte antes do número antes de declarar, senão as primeiras versões ficam
  de fora. Num monorrepositório, o prefixo `v` sozinho em `ghreleases-stable` também apanha `vertex-sdk-v…`: use `v0.`
  com `version_prefix` `typescript-0.`.
- **Duas armadilhas dos leitores de repositório.** `exclude: ["/"]` descarta todos os caminhos com pasta, incluindo um
  ficheiro de subpasta nomeado em `files` (`packages/aws-sdk/README.md`) — exclua o `^docs/` predefinido. `ghexamples`
  apanha só projetos com `package.json`; exemplos em ficheiros soltos vão por `ghcode-history` ou `ghcode-history-ts`
  com `include: ["^examples/…"]`.
- **Um site que mostra o código na linguagem escolhida pelo leitor** (docs.stripe.com: o gémeo markdown da página dá
  uma linguagem por `?lang=`): um documento por página — o texto uma vez, sob cada secção o código das outras
  linguagens com um rótulo (leitor `stripe-md`). Um documento por linguagem repetiria o texto da página sete vezes no
  índice e nos vetores. Mesmo assim, o código fez do site 61 % de 114 mil excertos, e essas páginas são convertidas em
  vetores a uns cinco excertos por segundo, contra nove de uma referência de API: estime as horas pela taxa de cada
  tipo de fonte, não por uma só média.
- **Uma página que é apenas uma lista de variantes** ("This article has multiple variants": Checkout ou Elements, iOS
  ou Android): substitua-a pelas variantes, cada uma um documento com o nome do seu rótulo (`variants: true`). O
  sitemap pode listar uma página duas vezes, simples e com `.md`: normalize o endereço antes de tirar as repetições.
  Uma página que falha enquanto a lista é construída deve fazer falhar só o próprio documento — um 404 custou uma
  listagem inteira de 26 minutos.
- **Milhares de tags, poucos ficheiros conhecidos** (SDKs da Stripe: mais de seis mil tags estáveis contra uma quota
  de cinco mil chamadas de API por hora; o GitHub trunca as árvores de stripe-ios e stripe-java): leia os ficheiros
  diretamente de raw.githubusercontent.com, que não gasta quota de API — leitor `ghraw-history`. Onde um SDK tem
  centenas de linhas minor, use a última tag de cada linha.
- **As frases que o `smoke` procura nos prompts** (`description_phrases`) são comparadas literalmente, com as quebras
  de linha: ao refazer as quebras de linha de `prompts/search.txt`, mantenha cada uma numa só linha ("point by point"
  partido por uma quebra fez falhar o `smoke`).
- **Um site de documentação que o DocFX constrói a partir de um repositório aberto** (learn.microsoft.com:
  AspNetCore.Docs, AspNetDocs): leia a fonte, não o site. O site desenha a página com JavaScript e mostra só as
  edições mais recentes, enquanto o repositório guarda cada edição atrás de monikers (`monikerRange`,
  `:::moniker range`), com inclusões e excertos de código, parte deles de repositórios vizinhos
  (`~/../AspNetCore.Docs.Samples`) — leitor `docfx`. As edições que a fonte já não tem vêm do último commit em que os
  seus monikers ainda existiam (ASP.NET Core 1.0–2.2 e 3.0). Tire os comentários HTML antes de expandir as inclusões:
  uma inclusão que se cita a si própria num comentário entrou em ciclo.
- **Uma referência de API tirada dos próprios pacotes** (.NET): um pacote NuGet traz, ao lado do assembly, a
  documentação XML — o texto a partir do qual learn.microsoft.com/dotnet/api é gerado — e o pacote de cada versão
  descreve exatamente essa versão: leitor `nuget-xmldoc`, `ref/` antes de `lib/`. Conte primeiro os tipos: namespaces
  internos e classes de recursos (`.Internal`, `CoreStrings`) deram uns dez mil excertos sem conteúdo
  (`exclude_types`); um pacote sem XML não dá nada e sai do `sources.json`.
- **Produtos com numeração própria** (ASP.NET clássico: MVC 5.2, Web API 5.3, SignalR 2.4, Katana 4.2 numa instância
  com o ASP.NET Core 10.0): a versão leva o produto como prefixo (`mvc-5.2`; `version_prefixes` no `nuget-package`), e
  os pacotes com números próprios (OData, SystemWebAdapters) ficam fora das fontes por linha, senão o OData 8.x cai no
  ASP.NET Core 8.0. Um ficheiro do repositório sem front matter tira o título do primeiro cabeçalho
  (`title_from: "heading"` no `ghdocs`); o código alheio incorporado (googletest em `src/`) é cortado com `exclude`.
  Os guias de versões antigas em pastas `older-versions*` ao lado das novas recebem as suas linhas pelo caminho
  (`path_versions` no `docfx`): senão o guia do SignalR 1.x sai acima do seu gémeo 2.x, e uma pesquisa com versão não
  encontra nenhum.
- **Monikers DocFX sem número de versão** (learn.microsoft.com/sql: `sql-server-ver16`, `sql-server-linux-ver15`,
  `azuresqldb-current`, `fabric`): a ordem das versões de um produto não se lê no nome, por isso o campo `monikers` do
  leitor `docfx` dá-a em listas, uma por produto, tal como `learn.microsoft.com/api/familyTrees/bymoniker/<moniker>`
  as mostra; `moniker` pode ser uma lista (a edição "SQL Server 2022" é o que o site mostra tanto para
  `sql-server-ver16` como para `sql-server-linux-ver16`). Os monikers de uma página são o seu próprio `monikerRange`,
  senão o último glob que lhe corresponde em `build.fileMetadata.monikerRange` do `docfx.json`, senão o
  `moniker_range` do grupo, menos `exclude_monikers`; o cabeçalho da página prevalece sobre o glob da pasta. Verifique
  a regra com o site antes de descarregar: todas as páginas trazem `<meta name="monikers">` (64 páginas aleatórias, 64
  acertos).
- **Uma versão que o site já retirou** (SQL Server 2016 após o fim do suporte): num clone parcial
  (`--filter=blob:none --shallow-since=…`) conte os ficheiros cujas expressões de moniker a nomeiam nos commits de
  primeiro pai do ramo de publicação; a contagem mantém-se estável e cai com um PR «Retire … monikers». A edição vem
  do último commit antes desse PR, com `link: "github"`.
- **Edições das mesmas páginas por produto** (Azure SQL Database, Managed Instance, Synapse, Fabric): meça antes. Cada
  edição tinha milhares de documentos, mas só uma centena de páginas difere no texto; as secções idênticas de uma
  entrada de `families` fundem-se, e 85 mil documentos de dez edições deram cerca de 120 mil excertos distintos. Conte
  os excertos distintos com um script em fluxo antes de `vectors` — o número de documentos diz pouco sobre as horas.
- **Um repositório DocFX enorme a partir de um clone**: `tools/seed_git_store.py` grava os blobs de texto do commit, a
  árvore no formato da API e os ficheiros dos repositórios dependentes que as páginas citam como `~/../<pasta>/…`
  (clones parciais superficiais obtidos pelo SHA, `git fetch --depth=1 --filter=blob:none origin <sha>`); depois o
  `build` escreve 86 mil documentos em minutos. Fixe os repositórios dependentes (`repos`) em commits; os privados
  (`reusable-content`) ficam de fora, e os seus includes caem.
- **Um repositório cuja árvore completa o GitHub trunca** (SupportArticles-docs): a árvore de uma pasta,
  `git/trees/<commit>:support/sql?recursive=1`; o `docfx` completa os caminhos de volta até à raiz.
- **Páginas YAML**: recolha `YamlMime:FAQ` (perguntas como secções; uma secção chamada «Ignored» não tem título no
  site), deixe Landing, Hub, índices e listas de variantes — são só ligações (`yaml_pages: true`).
- **Pré-lançamentos com tag comum** (o mssql-jdbc publica previews como `v13.5.1`, marcadas só no GitHub): campo
  `stable: true` do `ghreleases`. Num registo de alterações, deixe o grupo de versão do `changelog-regex` capturar a
  palavra «Preview» e o `skip` descartá-la, ou a entrada de preview cola-se à entrada estável acima.
- **Variantes de build dentro de uma versão Maven** (`13.6.1.jre8`, `13.6.1.jre11`): campo `variant` do
  `pkg-registry`, senão todas as versões contam como pré-lançamento.
- **Tags de imagem de contentor** (`mcr.microsoft.com/v2/<imagem>/tags/list`): leitor `registry-tags` — um documento
  por linha (o ano do SQL Server) com CU, GDR e variantes de SO ordenados por número, não alfabeticamente (`CU10`
  antes de `CU2`).
- **Vetores: a ordem do lote decide as horas.** O modelo completa cada lote de 32 excertos até ao mais longo; no
  sql-docs quase todos os grupos de 32 excertos seguidos tinham um de 300–512 tokens, e com o mesmo comprimento médio
  do aspnetcore (155 tokens contra 139) os vetores iam a 4,7 excertos por segundo em vez de 13. O `server/setup`
  calcula-os agora do mais curto para o mais longo (×2,3 no processador, os mesmos vetores bit a bit). Com uma placa
  NVIDIA, `fastembed-gpu` e `onnxruntime-gpu[cuda,cudnn]` no venv da própria instância ligam o CUDA no
  `common/embed.py` (~500–800 excertos por segundo numa RTX 2070 no WSL, cosseno com os vetores do processador ≥
  0,99999); os venvs com o `onnxruntime` comum nunca entram nesse ramo.
- **Um varrimento de milhares de páginas** (`learn-archive`): uma página que redireciona para fora da lista branca
  deve falhar sozinha, não deitar abaixo a listagem inteira (o arquivo 2014 caiu depois de mil páginas). O campo
  `workers` vai buscar de uma vez uma onda de N endereços da fila e processa-os por ordem, pelo que a listagem é
  idêntica byte a byte; `trust_store` (um dia), após um reinício, reaproveita as respostas que já estão no armazém em
  bruto sem pedido — retire-o depois, ou as atualizações nunca mais verão o site.
- **Um docset DocFX sem monikers** (learn.microsoft.com/ef: dotnet/EntityFramework.Docs): o site mostra uma só edição,
  por isso as versões são instantâneos do repositório — o último commit de `main` uma semana depois de `x.y.0` chegar
  ao NuGet (nessa semana a documentação é concluída para o lançamento), com ligações para os ficheiros do commit no
  GitHub. Um site que antes do DocFX vivia noutro formato (Sphinx até 31.10.2016) tira a primeira edição do primeiro
  commit no formato novo. As páginas de pré-visualização da próxima major ficam de fora de todos os instantâneos: o
  instantâneo da semana do último lançamento já as pode trazer.
- **Código C# de muitas linhas**: `outline: ["csharp"]` no `ghcode-history` — um membro com o seu `///` e os seus
  atributos é uma secção, por isso um método inalterado de linhas vizinhas é um só excerto. Conte depois da divisão: o
  código e os testes do efcore em catorze linhas são 224 mil excertos (dois terços da instância) e o servidor ocupa
  5,6 GB; na placa gráfica os vetores demoraram 11 minutos.
- **Versões NuGet com metadados de build** (`9.0.15+MySQL9.7.0`): um pacote assim nem existe no registo semver1 (404)
  — campo `registration: "gz-semver2"` do `nuget-package`.
- **Os fornecedores de uma lista oficial** vêm de todas as revisões da página da lista (o histórico do ficheiro num
  clone nu), e antes de declarar `nuget-xmldoc` verifique se o pacote de cada linha traz XML: dos 62 pacotes de
  fornecedores, 18 traziam, e só esses receberam referência de API.
- **Tags de release com nome de produto ou «V» maiúsculo** (`Google.Cloud.EntityFrameworkCore.Spanner-4.1.1`,
  `EFCore-13.0.0.0`, `ef-v0.5.0`, `V4.1.0.0`) o `ghreleases` não as interpreta — a versão sai vazia; use
  `ghreleases-stable` com `tag_prefix`.
- **O `ghdocs` tira a primeira pasta do caminho**: o `Sample/README.md` de um exemplo e o `README.md` da raiz ficam
  com o mesmo nome «readme», e um documento escreve por cima do outro — essas pastas vão em fontes separadas.
- **Um site MkDocs que insere os exemplos a partir dos testes** (dotnet.testcontainers.org:
  `--8<-- "tests/…/PostgreSqlContainerTest.cs:UsePostgreSqlContainer"`, pymdownx.snippets com
  `dedent_subsections: true`): o exemplo são só as linhas entre `// # --8<-- [start:Nome]` e `[end:Nome]`, o caminho
  parte da raiz do repositório. Os campos `snippet_sections: true` e `snippets: "."` do `site-history` apanham a
  secção nomeada sem a indentação comum e removem as linhas-marcador; sem eles essa linha procura um ficheiro
  «…cs:Nome» e o exemplo desaparece em silêncio. Declare a pasta de testes em `assets` e, depois do descarregamento,
  procure com `grep` restos de `--8<--` no corpus. O campo `site` (como no `ghdocs-history`) lista pelo nome as
  páginas da tag mais recente, e as páginas removidas citam o próprio ficheiro no GitHub.
- **C# com indentação de dois espaços** (Testcontainers: namespace em bloco, tipo a 2, membros a 4; os testes a 4): a
  regra «tipo mais quatro» do `outline: ["csharp"]` deixava uma classe builder de 28 mil caracteres como uma só
  secção. `outline_indent: "auto"` tira a indentação dos membros da primeira linha do corpo do tipo. Depois da
  divisão, liste os títulos da maior classe de cada repositório.
- **Um id NuGet que mudou de dono** (`Testcontainers` 0.0.1–0.0.2.107, de 2018–2019, são de outro autor, «Package
  Description», sem README nem XML; a biblioteca recebeu o id na 2.0.0): antes de declarar um pacote, veja no registo
  `authors`, `projectUrl` e a descrição das versões mais antigas. O campo `since` do `nuget-package` («pacote → versão
  mais antiga que entra») corta-as; sem ele tornam-se uma linha «0.0» do produto.
- **A referência de API de uma biblioteca que não está no learn.microsoft.com**: o `nuget-xmldoc` aponta cada tipo
  para learn.microsoft.com/dotnet/api, que só conhece os pacotes da Microsoft — `link: "nuget"` aponta para a página
  da versão do pacote no nuget.org de onde o tipo veio.
- **Uma página que mudou de nome mais de uma vez** (`examples/compose.md` → `examples/dind.md` → `dind/index.md`): o
  git vê cada passo entre tags vizinhas (`git diff -M --stat <tag> <seguinte> -- docs`,
  `git log --diff-filter=R --summary`); cada predecessor recebe a sua própria regra `slug_rewrite` para o nome mais
  recente. Uma página com o nome antigo e conteúdo diferente (`api/compose.md` da 4.15, ComposeBuilder) fica à parte.
- **Tamanho antes da construção.** Uma linha do passaporte custa uns 600 bytes, um excerto da cache comprimida
  120–200, e o GitHub recusa ficheiros a partir de 100 MiB. Conte as páginas de cada instantâneo e os tipos de cada
  pacote antes de escrever leitores (dotnet: 274 mil documentos, passaporte de 156 MB, 562 mil excertos). Se não
  couber, o corpus, a cache e o armazém em bruto ficam só locais (`corpus/` e `index/` no `.gitignore` da instância,
  como em `patterns`), com um arquivo fora do WSL verificado ficheiro a ficheiro.
- **Um repositório DocFX com docfx.json na raiz** (dotnet/docs): `~/` é a raiz do repositório — campo `tilde_root: ""`
  do `docfx`; `:::code … id="Assignment":::` aponta para `// <SnippetAssignment>` — `snippet_prefix: "Snippet"`. Antes
  da construção completa leia o `.openpublishing.publish.config.json` de cada instantâneo: até 2020 os exemplos viviam
  no repositório dependente dotnet/samples, e o código desses instantâneos desaparece em silêncio.
- **A referência de API do site em ECMA XML** (dotnet/dotnet-api-docs): leitor `ecma-xml`, um documento por tipo com o
  mesmo nome de documento e os mesmos títulos de membros do `nuget-xmldoc`, por isso a referência do site e o XML dos
  pacotes dobram-se num registo de `families`. O `xml/FrameworksIndex` (dezenas de megabytes) é lido com expressões
  sobre bytes, não como árvore; `skip_monikers` descarta tipos e membros só de preview; só entram exemplos em C#.
- **Milhares de pacotes NuGet** (Microsoft.Extensions.*, 1754 linhas de pacotes): descarregue-os em paralelo
  diretamente para o armazém em bruto (`rawstore.put`), anotando quais trazem XML, declare só esses e execute `build`
  sem rede — 2,5 minutos em vez de uma hora de pausas do `refresh`.
- **Os factos de uma linha nos metadados de versões** (fase e fim do suporte) ficam só no documento da linha:
  repetidos em cada um dos 285 documentos de versão, ocupavam todos os resultados para «end of support».
- **Duas numerações numa instância** (.NET 8.0 e C# 8): a linguagem leva `csharp-` (`csharp-7` para uma edição da
  norma, `csharp-12.0` para especificações de funcionalidades). O `ghdocs` aceita `…/git/trees/TAG:PASTA` para
  repositórios cuja árvore completa o GitHub trunca (dotnet/runtime, dotnet/roslyn) e codifica espaços e `#` nos
  nomes.
- **Exemplos de código dos repositórios dependentes de um site DocFX** (dotnet/docs até 2020: o dotnet/samples ficava
  ao lado como `samples/`): a partir do `.openpublishing.publish.config.json` de cada instantâneo, aponte a pasta pelo
  campo `repos` do `docfx` para o último commit desse repositório antes do dia do instantâneo (se ele próprio guardava
  tudo numa subpasta, com sufixo: `dotnet/samples/<sha>/samples`) e semeie a partir de um clone parcial só os
  ficheiros que as páginas citam. Os caminhos com espaços exigem `quote_paths: true`: as chaves do armazém semeado são
  codificadas, e sem o campo desapareciam 870 exemplos de ADO.NET por instantâneo.
- **`slug_rewrite` a partir dos ficheiros de redirecionamento de um site DocFX** (`.openpublishing.redirection.*.json`
  de todos os instantâneos e mudanças de nome do git entre instantâneos): siga a cadeia até uma página viva no ramo
  mais recente e mantenha o par só quando as páginas nunca estão no mesmo instantâneo e partilham o título ou o fim do
  endereço — cerca de um terço dos redirecionamentos leva a uma página geral da secção e é descartado. 1880 regras
  ancoradas acrescentam dois minutos à construção da cache de excertos.
- **Medir antes de mudar o leitor**: um processo com o índice carregado (`server.quality` com
  `profile.MAX_PER_DOC`/`FUSION_DEPTH` substituídos, ou um filtro à volta do `spec_mcp._dedup` para descartar um tipo
  de secção) mede cada variante em minutos; só o que ganha vai para o leitor ou para o `config.json`.
- **Um site Docusaurus que mantinha cada versão na sua própria pasta e depois apagava as antigas** (playwright.dev:
  `dotnet/versioned_docs/version-1.12` … `version-1.23`, depois só `version-stable`): cada pasta vem do histórico do
  repositório na última edição — o pai do commit que a apagou, ou o commit da sua última alteração quando esse pai já
  foi ocupado por outra versão — e `{version}` em `folders` faz com que cada commit dê só a pasta da sua versão, não
  todas as versões ao lado. Um `slug_rewrite` de `version-1-X-` para `version-stable-` e uma família em `families`
  fundem as edições de uma página. Na era `version-stable`, o retrato de uma linha é o seu último commit «roll to
  1.X».
- **O mesmo exemplo em separadores para várias variantes** (NUnit / MSTest / xUnit, npm / yarn / pnpm):
  `docusaurus_tabs: true` põe o rótulo do separador antes do conteúdo; sem o campo, o texto traz vários blocos de
  código iguais sem dizer qual é qual.
- **Documentação de repositórios .NET feita com Jekyll, kramdown e mdsnippets** (xunit.net, fluentassertions.com,
  nsubstitute.github.io, Shouldly): listas de atributos kramdown `{: .issue-link }`, âncoras de títulos `{ #id }`,
  tags Liquid `{% examplecode csharp %}` com o esqueleto oculto `{% requiredcode %}`, linhas «snippet source | anchor»
  sob as inserções do mdsnippets — leitor `ghdocs-history-kramdown`. O campo `jekyll_data` expande as inserções
  `{% include … examples=site.data.… %}` cujos dados ficam em YAML (as dicas do FluentAssertions — mais de cem pares
  «antes — melhor»); um ficheiro de dados que a tag ainda não tem, o Jekyll não o desenha, e a inserção desaparece em
  vez de deitar a página abaixo. Antes de descarregar, faça o censo da marcação das páginas da tag mais recente
  (`git grep -o` num clone bare completo).
- **Um site DocFX fora do learn.microsoft.com** (docs.nunit.org, bunit.dev): o mesmo leitor `docfx`; um site com tags
  passa a ser uma fonte por última tag de cada linha minor numa família, semeada a partir de um clone
  (`seed_git_store.py`). Uma página só com `uid` no cabeçalho tira o título do primeiro «# …»
  (`title_from: "heading"`), e as páginas de redirecionamento (`redirect_url:` no cabeçalho) são deixadas de fora à
  partida — cada uma falha como «corpo curto».
- **C# indentado com tabulações** (xUnit.net, bUnit): `outline_tabs: true` no `ghcode-history`, senão a classe fica
  uma só secção. Verifique a indentação em alguns ficheiros de cada repositório:
  `git show <tag>:<ficheiro> | sed 's/\t/→/g'`.
- **Um clone sem blobs só serve para árvores.** `git grep` e `git ls-tree -l` num clone `--filter=blob:none` vão
  buscar cada blob num pedido próprio e ficam bloqueados durante minutos: os tamanhos dos ficheiros de uma tag vêm da
  árvore pela API (`gh api repos/…/git/trees/<tag>?recursive=1`), o censo da marcação, de um clone bare completo
  (dezenas de megabytes, um minuto).
- **Um site sem tags numa instância com filtro de versão** (xunit.net, docs.nunit.org): as páginas levam as versões
  dos produtos no dia da construção, e o filtro de uma linha antiga (`nunit-3.13`) esconde-as. O prompt manda
  pesquisar duas vezes: com a versão (referência de API, pacotes, notas, código) e sem ela (os guias).
- **Uma entrada de versão ainda sob «Unreleased» na própria tag da versão** (a página de releases do FluentAssertions
  na 8.11.0): as versões que a página não cita vêm do `ghreleases` com um `skip` que nega a lista das ausentes
  (`^(?!(8\.11\.0|…)$)`); o resto das releases do GitHub repetiria a página.
- **Um pacote que incorpora invólucros gerados de outra biblioteca** (bunit.web: 12 mil membros `Bunit.Web.AngleSharp`
  sobre o DOM do AngleSharp) e polyfills e anotações compilados dentro dele (`System.*`, `Microsoft.CodeAnalysis.*`,
  `JetBrains.Annotations` — 81 tipos em cada linha do Shouldly): conte os membros por namespace antes de declarar e
  corte-os com `exclude_types`.
- **TypeScript com indentação de quatro espaços e sem «;»** (TypeORM: Prettier `semi: false`): o `ghcode-history-ts`
  apanha os membros da classe a dois espaços e distingue a assinatura de sobrecarga de um método pelo «;», por isso o
  EntityManager inteiro ficava uma só secção, e cada sobrecarga (`export function Column(): PropertyDecorator`)
  passaria a ser uma secção própria. `indent: 4` e `join_same: true` dividem os membros a quatro espaços e fundem
  secções vizinhas com o mesmo título. Depois da divisão, liste os títulos da maior classe.
- **Um componente próprio do site Docusaurus à volta dos separadores** (`<DatabaseTabs>` com
  `<DatabaseTab value="postgres">`, rótulos em `src/constants`): o `docusaurus_tabs` conhece só `<Tabs>`/`<TabItem>`,
  e os nomes das bases de dados desaparecem. Um import MDX em várias linhas (`import {` … `} from "@site/…"`) deixava
  o fim como primeira linha do texto, por isso o título da página passava a secção e o nome do ficheiro passava a
  título — veja as primeiras linhas dos documentos gravados. As páginas planas que começam com uma lista de ligações
  para as próprias âncoras (um índice) davam a cada documento uma introdução feita de nomes de secções; essa
  introdução é retirada. Leitor `ghdocs-history-typeorm` (`custom_tabs`, `drop_toc`).
- **Código e testes pesam mais do que a documentação** (TypeORM: 94 % de 55 mil excertos): uma consulta só de
  identificadores (`@Column nullable default`, `leftJoinAndSelect`) traz entidades de teste e ficheiros de código. O
  prompt manda o modelo pôr as palavras do tema da página ao lado dos nomes («Column options», «joining relations») e
  pesquisar código pelo nome da classe e do método: «como o modelo» subiu de 7 para 10 em 10, `max_per_doc` não mudou
  nada.
- **Um README de pacote que a build muda só na aparência** (o TypeORM troca ```` ```typescript ```` por
  ```` ```javascript ````): o README vem do commit de publicação (`gitHead`) ou da tag pelo `npm-readme`, e o tarball
  (2–3 MB cada, 300 MB para 115 versões) só para versões sem nenhum dos dois; uma regra `slug_rewrite` dá às duas
  fontes uma só chave.
- **Os testes das bibliotecas ocupam os resultados de consultas por nomes de API** (dotnet-testing: os testes repetem
  nomes de API nos nomes dos métodos e no código dezenas de vezes; em «xUnit1001 Fact methods cannot have parameters»
  três testes ficavam à frente da página da regra): o campo de pesquisa `demote`
  (`{"pattern": expressão sobre os nomes dos documentos de testes, "places": N}`) desloca essas secções N posições
  para baixo na lista de cada método de pesquisa. O número vem de uma medição num só processo (aqui 5: com as próprias
  palavras 7 → 8, «como o modelo» 10 em 10, smoke verde). O `max_per_doc` não ajuda aqui: cada teste é um documento à
  parte.
- **Passar do processador para a placa gráfica a meio do `vectors`**: pare só esse processo, troque `fastembed` e
  `onnxruntime` por `fastembed-gpu` e `onnxruntime-gpu[cuda,cudnn]` no venv da instância e execute `vectors` de novo —
  este vê os pontos já calculados como inalterados (aqui 76 800 de 153 060) e calcula o resto; os números do
  processador e da placa gráfica coincidem. Não apague a coleção.
- **Atualizar uma instância arquivada** (dotnet-testing, segunda ronda: +119 fontes): descompacte o arquivo de volta
  para a pasta da instância e verifique as contagens, acrescente as fontes, execute `refresh` só das novas
  (`./df <instância> refresh <id…>`), construa a referência de API a partir de pacotes descarregados antes para o
  armazém em bruto com `build`, depois `manifest`, o varrimento de chaves comuns, `vectors` (ele próprio remove os
  pontos excedentes), `smoke`, `quality` e a comparação com os números da primeira ronda. O arquivo novo recebe um
  nome novo (`…-b.tar.gz`), é extraído à parte e verificado contra o disco (`diff -r`); só então se apagam os textos,
  o `raw/` e o arquivo antigo.
- **Uma entrada de release e uma entrada de registo de alterações da mesma tag têm o mesmo nome quando a tag não tem
  «v»** (`1.0.0`: o `ghreleases` nomeia o documento pela tag, o `changelog-regex` pela versão): o varrimento de chaves
  comuns encontrou isto em duas bibliotecas, e a correção custou voltar a descarregar 171 documentos. Os nomes de
  release com `name_prefix` como `<biblioteca>-release` não colidem com os do registo de alterações.
- **Tags de um repositório em grafias diferentes** («V6.3.1», «v6.2.0», «5.1.0»): o `ghreleases` não lê o «V»
  maiúsculo, por isso duas fontes — `ghreleases-stable` com `tag_prefix: "V"` e `ghreleases` com `skip: "^V"`; para a
  documentação por tags basta uma fonte, porque `tags` é «tag real → rótulo da versão».
- **Um pacote que mudou de nome** (AngleSharp.Scripting.JavaScript até à 0.12 → AngleSharp.Js): tags, registo de
  alterações e releases de um repositório vão em duas fontes com rótulos de versão diferentes, cortando as versões do
  outro com uma expressão `skip`; o pacote NuGet de cada nome é uma fonte própria.
- **Uma página de regra de analisador igual no site e no repositório** (NUnit.Analyzers: docs.nunit.org e
  `documentation/` das tags): o repositório recebe um `name_prefix` próprio (senão o README colide com o README do
  pacote NuGet), o `slug_rewrite` leva as chaves das páginas de regra às do site e uma família em `families` põe a
  secção uma só vez nos resultados.

- **Uma versão cuja tag é uma entre muitas builds** (NuGet.Client: as tags `7.9.0.83`, `6.14.3.1` são números de build
  de quatro partes, e a mais alta nem sempre é a versão: de 56 versões verificadas, 11 divergiram): o commit de uma
  versão é o atributo `repository commit` do nuspec do pacote NuGet publicado para ela
  (`v3-flatcontainer/<id>/<versão>/<id>.nuspec`), e torna-se a chave em `tags`. Para duas versões (5.7.2, 6.0.2) o
  commit do nuspec não existe no repositório público (a API responde 422), e para 4.x–5.10 o nuspec não traz nenhum —
  aí vale a tag de build; verifique cada commit com `gh api repos/…/commits/<sha>` antes do `list`.
- **READMEs da raiz de repositórios diferentes numa instância** (NuGetGallery, `mcp/` do NuGet/Home): o `ghdocs` chama
  `readme` a cada um, e as introduções de vários READMEs partilham a chave de secção — o varrimento de chaves comuns
  antes do `vectors` encontrou duas. O `ghdocs` não tem `name_prefix`: o mesmo ficheiro pelo `ghdocs-history` com
  `tags: {"<sha>": ""}` (sem versão), `files` e `name_prefix` fica com chave própria; para um ficheiro de subpasta o
  `exclude` é `^docs/`, não `/`.
- **Uma referência de API atrás de dezenas de testes de uma classe** (`FrameworkReducer.GetNearest`: a secção da
  referência é a 33.ª tanto por palavras como por significado, e à frente dela há mais de trinta métodos de uma classe
  de teste): o `demote` não faz nada — só reordena dentro da lista de profundidade `k`×6 = 30. Um `fusion_depth` maior
  (40) deixa a página entrar na lista, e `max_per_doc: 3` impede que um ficheiro de testes ocupe todos os lugares:
  «como o modelo» 8 → 10 em 10 (`demote` 5–20 não mudou nada, 30 só ajudou com profundidade a partir de 40). Meça com
  um processo que substitui `profile.DEMOTE_PLACES`, `FUSION_DEPTH` e `MAX_PER_DOC`.
- **Pacotes cujo XML falta em parte das linhas** (NuGet.* 6.5–6.11 e NuGet.VisualStudio 17.5–17.11 saíram sem
  documentação XML, a 6.12 trouxe-a de volta): antes de declarar o `nuget-xmldoc`, descarregue a última versão de cada
  linha minor e anote quais trazem XML (761 pares pacote × linha — alguns minutos em cinco threads); o prompt nomeia
  as linhas que existem e manda responder sobre um tipo das que faltam pela linha presente mais próxima. As tabelas de
  recursos (`Strings`, `Resources`, `NuGetResources`, `AnalysisResources`, `SR`: 395 documentos, os maiores) vão para
  `exclude_types`; os documentos que o `build` já não escreve ficam em `corpus/` como órfãos — tire-os de lá, não os
  apague.
- **Um alvo de `quality` tem de existir na edição mais recente da página**: `VersionRange.Satisfies` tem XML só na
  edição 1.0.7 (`SimpleVersion`), os membros das linhas posteriores não têm comentários e não se tornaram documentos —
  o alvo foi escolhido da listagem da cache sem olhar para `versions`, e nada na API atual o poderia encontrar.
  Verifique os `p.versions` de cada alvo; escolha um membro presente na linha mais recente (`Parse`).
- **Todos os pacotes de um dono no nuget.org**:
  `https://azuresearch-usnc.nuget.org/query?q=owner:<nome>&take=100&prerelease=false` (52 de 54 resultados eram
  nossos; dois de outros produtos, `PoliteCaptcha` e `NuGet.Services.Build`, saem pelo `authors`); os pacotes só com
  pré-lançamentos aparecem apenas com `prerelease=true` e não dão nada ao `nuget-package`. Os produtos com numeração
  própria (NuGet.VisualStudio 17.x é o número do Visual Studio, NuGet.Mcp.Server 1.x, NuGet.Server 3.x) recebem uma
  marca por `version_prefixes`, senão «1.4» é ao mesmo tempo o servidor MCP e o NuGet 1.4.
- **Quando uma atualização move a tag de código e testes numa linha major já ocupada** (p. ex. 2.11.3 → 2.12.5): as
  revisões de ficheiros que existem só na tag antiga ficam órfãs. Tire-as para uma pasta de rascunho antes do
  `manifest` (nunca as apague); não entram no arquivo novo e recuperam-se da tag antiga no GitHub.
- **Um README com títulos em tags HTML** (csrf-csrf: `<h2 id="configuration">Configuration</h2>`,
  `<h3>getSecret</h3>`): o leitor de markdown não vê títulos e deixa o README inteiro como uma só secção sem nome — 15
  partes com `section` vazio, por isso nem os alvos do `quality` nem a pesquisa conseguem nomear uma secção. Isto
  vê-se na listagem da cache (excertos do README com `section` vazio) ou com `grep -c '<h[2-6]' README.md`.
  `html_headings: true` em `npm-tarball-files` e `ghdocs-history` transforma um `<hN …>Título</hN>` de uma linha em
  título markdown do mesmo nível; um cabeçalho de várias linhas (`<h1>` com logótipo) fica como está. Sem o campo os
  leitores comportam-se como antes.
- **Site atrás de uma verificação anti-bot que ainda serve gémeos markdown** (contentful.com: llms.txt, sitemap.xml e
  HTML respondem 429 "This request requires a challenge", `/developers/docs/<página>.md` passa): não há lista de
  páginas em lado nenhum além das ligações dentro dos gémeos. O leitor `mdcrawl` percorre-os dentro de `within`, a
  partir de `pages`; a lista inicial vem de um rastreio de teste e da listagem Wayback CDX
  (`web.archive.org/cdx/search/cdx?url=<prefixo>&matchType=prefix`) — o arquivo dá só endereços, o texto continua a
  vir do site vivo. Duas armadilhas: a página "Page Not Found" com código `200` (campo `not_found`) e o mesmo texto em
  vários endereços (o site resolve o endereço de uma subsecção como a página-mãe) — o leitor guarda um documento sob o
  endereço que coincide com o título da página.
- **Um repositório de documentação sem tags de versão e sem histórico no registo para o datar** (denoland/docs; o npm
  `deno` só tem 2.x, por isso `ghsite-dated` não serve): use SHAs de commits como chaves de `tags` em `ghdocs-history`
  e `ghcode-history-ts` — a API de árvores aceita tanto um commit como uma tag. Para cada minor, o último commit da
  main antes do `.0` da minor seguinte (datas da API de releases do GitHub); a minor mais recente recebe a main atual.
- **`folders: [""]` com `recursive: true` apanha só os ficheiros da raiz** em `ghdocs-history`: uma pasta corresponde
  como prefixo `pasta + "/"`, e para `""` isso é `/`. Liste as pastas de primeiro nível explicitamente, pela união de
  todas as tags (denoland/manual: 97 documentos em vez de 811 até as 18 pastas serem nomeadas).
- **Ficheiros de tipos em que tudo fica em `declare namespace`** (`lib.deno.ns.d.ts`: todo o namespace `Deno` é um
  bloco de 200 000 caracteres): `ghcode-history-ts` divide só as declarações de primeiro nível e dá poucas secções.
  `ghcode-history-dts` faz uma secção de cada declaração a qualquer profundidade, com o nome completo
  (`function Deno.readFile`), e membros de interfaces e classes como subsecções (`Deno.Kv.atomic()`).
- **Uma marca visível em cada documento de algumas versões** (pacotes `@std` instáveis 0.x): `redact` substitui o
  texto literalmente, sem referências retroativas. Insira depois da linha de versão com lookbehinds de largura fixa,
  um por pacote e número de dígitos: `(?:(?<=std-datetime-0\.\d)|(?<=std-datetime-0\.\d\d\d)|…)(?=\n\n)` →
  `\n\n> **Unstable…**`.
- **Nomes do JSR e pastas do repositório diferem**: `@std/data-structures` fica em `data_structures/` de denoland/std;
  um `include` construído a partir do nome do JSR não encontra nada («жодного файла за `include`»).
- **Tags de imagem no Docker Hub**: o registo responde 401 ao `tags/list` OCI sem token, e o mirror.gcr.io guarda só
  parte das tags (171 de 665 em `oven/bun`). `dockerhub-tags` lê a API aberta
  `hub.docker.com/v2/namespaces/<dono>/repositories/<imagem>/tags?page_size=100` (páginas por `next`, cada uma dentro
  de `within`) e resolve cada tag flutuante (`latest`, `1.4-alpine`) para a sua versão pelo digest.
- **Um blogue que serve cada publicação em dois endereços** (bun.com: `/blog/bun-v1.1.27` e
  `/blog/release-notes/bun-v1.1.27`, 160 pares idênticos no `sitemap.xml`): compare um par antes dos vetores; descarte
  uma pasta com `exclude` e recolha as publicações que só existem lá (cinco notas completas) por `html-list`. Tire os
  ficheiros descartados de `corpus/`, não os apague.
- **As notas de versão tomam o lugar das respostas «como fazer»** quando cada patch tem a sua publicação (Bun):
  `demote` no blogue e nas releases do GitHub juntamente com as pastas antigas da documentação; uma consulta com
  número de versão ainda as encontra.
- **Versões como pastas de um só commit** (ember-learn/guides-source: `guides/v1.10.0` … `guides/v7.2.0`, sem tags):
  uma fonte por pasta descarrega cada página inalterada uma vez por pasta (14 127 descarregamentos para 4558 textos
  diferentes). `ghdocs-folders` lê uma árvore, agrupa os ficheiros por «caminho dentro da pasta da versão, hash do
  blob», descarrega cada texto uma vez e dá-lhe como versões todas as pastas onde ele estava. `title_from: "path"`
  quando os ficheiros não têm título (o Ember guarda os títulos em `pages.yml`, e o primeiro título de uma página de
  receitas era «Problem»).
- **Uma referência que só existe em JSON** (api.emberjs.com mostra a saída do YUIDoc guardada em
  `ember-api-docs-data`): `ember-api-json` faz um documento por classe, namespace e módulo, uma subsecção por membro
  próprio, os herdados só pelo nome. Antes de um `refresh` longo, verifique as colisões de nomes de ficheiro na
  listagem inteira: `@ember/test` e `Ember.Test` dão o mesmo slug, e 87 ficheiros foram escritos uns por cima dos
  outros em silêncio (13 708 gravações no log, 13 621 ficheiros na pasta).
- **O nome do pacote no fim da tag** (`v7.4.0-ember-source` desde o Ember 6.0, `v7.3.0-ember-cli` desde o Ember CLI
  6.5): `ghreleases-stable` lê o sufixo como pré-lançamento e descarta majors inteiras. Compare a release mais recente
  do GitHub no corpus com a versão mais recente no npm; `ghreleases-pattern` tira a versão do grupo `v` de
  `tag_pattern` e mantém as tags simples antigas com a mesma expressão.

- **Vários produtos num monorrepositório** (TanStack Start ao lado do Router em `TanStack/router`): `within` não
  restringe a lista de exemplos, porque a permissão é contada sobre todas as fontes da instância. `ghexamples` aceita
  `only`, uma expressão regular sobre o caminho da pasta do exemplo. Em `within`, um prefixo com barra final é uma
  pasta, e sem ela é exatamente uma página: é assim que a fonte `llms` de um site deixa de fora as páginas sem gémeo
  em markdown.
- **A promessa de «apenas estáveis» vale também para o registo.** `npm-versions` lista os pré-lançamentos, salvo
  indicação em contrário, e `2.0.0-beta.31` aparece entre as versões dos resultados. Defina `skip_versions: "-"` e
  verifique no passaporte, antes de `vectors`, as versões com hífen.
- **«Cada versão minor» com `npm-readme`:** `skip_versions` como lookahead negativo sobre o último lançamento de cada
  versão minor, `^(?!(?:1\.31\.29|…)$)`. Um monorrepositório que não regista `gitHead` recebe dois modelos em `files`,
  a tag comum `v{version}` e a tag do pacote: são tentados por ordem.

- **Um número de versão comum não prova um lançamento estável.** Todas as versões do Start parecem comuns no npm, mas
  o próprio projeto chama estáveis apenas à 1.169 e às posteriores, e a tudo o resto beta ou candidato a lançamento.
  Leia o blogue e as páginas de migração antes de escrever «apenas lançamentos estáveis» nos prompts, e diga neles o
  que o próprio projeto diz.
- **Os materiais de estudo são escritos para quem começa.** Quando a instância tem um plano de estudo, cada módulo
  recebe uma aula e um guia da leitura, em linguagem simples. As regras estão em `docs/learning-materials.md`.

- **Páginas que diferem apenas na query string ou guardam o título fora de `<h1>`** (ifthenpay
  `blog/post/?lang=en&p=14`, título em `<p class="text-xl …">`): o leitor `html-query` forma o nome do documento com o
  caminho e a query e obtém o título por `title_re`, ou por `title_fallback` quando a página não tem nenhum dos dois
  (soluções Easypay: só `<title>`). Um site que responde 403 a um pedido sem `Accept` (docs.pay.sibs.com, embora o
  `curl` funcione) precisa do campo `accept: "*/*"`. Um gémeo `.md` cujo cabeçalho não tem `title` (ReadMe: só
  `agentTools`) falha no `llms`; cada página passa então a ser uma fonte `mdfile` própria.

- **Uma referência de API gerada a partir do código** (pandas): a página de um atributo tem uma só linha, por isso o
  `sphinx-html` precisa de `min_chars`, ou milhares de páginas reais contam como vazias. Reconstrua com `build` a
  partir do armazém em bruto, sem rede. Estas páginas não têm subsecções e não podem ser alvos do `quality`.

- **Um sitemap que aponta para a máquina de compilação** (MkDocs sem `site_url`: `<loc>http://localhost:8000/…` ou
  `<loc>None`, 32 livros de docs.civicrm.org): a listagem não encontra nenhuma página dentro de `within`. Declare as
  páginas em `pages`, com o host substituído ou a partir do menu da página.

- **Um manual que o projeto publica num único arquivo** (`php_manual_en.tar.gz` em php.net: 11 951 páginas prontas,
  sem comentários de leitores): procure-o antes de percorrer o site, porque um pedido substitui milhares e o armazém
  em bruto guarda o arquivo inteiro. **Um título repetido em vários livros** («Installation» 150 vezes, «Backward
  Incompatible Changes» em cada guia de migração): uma consulta não distingue essas páginas, por isso o leitor
  acrescenta aquilo a que a página pertence: «curl: Installation», «Migrating to PHP 8.5: …».

- **O catálogo de instâncias** (`docs/instances.md`): depois de construir, acrescente a instância, com o tema e a
  linha «quando a iniciar», a `docs/instance-topics.json` e execute `python3 tools/catalog.py`. O script não escreve
  nada enquanto se repetir uma porta, um nome de servidor ou uma coleção, ou enquanto uma instância não tiver linha. O
  topo do catálogo indica a porta livre seguinte.

- Um site que responde 403 ao nome do cliente do descarregador não se contorna mudando o nome. Os sites do MySQL
  fazem-no, por isso uma pessoa descarrega no navegador os ficheiros oficiais para leitura offline, e os leitores
  `mysql-info` e `mysql-pdf` leem-nos do disco, sem rede. Os nomes dos nós Info coincidem com as páginas do site, e os
  documentos mantêm os endereços reais. Quando os termos proíbem a distribuição, o corpus e o índice ficam fora do
  git. Um cabeçalho com `description: >-` dobrado dá o título «>-»: o campo `title_from: "h1"` do `ghdocs` usa o
  primeiro título. Os nomes de instruções SQL são reconhecidos por `title_match` com um `title_names` de palavras em
  maiúsculas.

- Um PDF em que o `pypdf` cola as palavras sem espaços ("Thereinforcementlearning", Graesser e Keng) recebe
  `"engine": "pdfium"` na sua fonte `pdf-outline`: o PDFium passa a ler todas as páginas. Antes da construção
  completa, veja uma página de cada livro novo: um livro sem espaços entre as palavras dá um corpus que a pesquisa por
  palavras não vê.
- Um livro que só existe como digitalização (DjVu sem texto) é reconhecido uma vez, fora da construção: cada página
  vai para o seu próprio ficheiro JSON com as caixas das linhas em `out/ocr/`, e o leitor `ocr-pages` junta os
  capítulos por um mapa `page_titles` tirado do índice do livro. Desenhe a página na resolução da própria
  digitalização: a 300 dpi em vez de 400 o reconhecedor colava as palavras. Os marcadores de um índice remissivo
  dividido por letras dão um documento por letra: acrescente `[A-Z]` e `Index .*` ao `skip` do `pdf-outline`. Os
  apontamentos manuscritos das aulas saem ilegíveis do OCR; deixe-os de fora quando existem apontamentos impressos das
  mesmas aulas. Quando o WSL não alcança o endereço que o DNS dá para github.com e o Windows alcança, outros endereços
  do GitHub em `/etc/hosts` deixam passar a construção; retire-os depois.

- **Um curso Moodle aberto a visitantes** (C6.5 de Oxford): o leitor `moodle-course` parte da página do curso e vai
  buscar cada PDF pelo endereço `view.php?id=`, porque o endereço do ficheiro traz um número de revisão que muda a
  cada atualização. Os diapositivos Beamer passam a ser uma secção por página. O texto é composto a partir dos pedaços
  da página (`visitor_text`), porque o LaTeX não põe espaço onde o tipo de letra ou a cor muda, e a extração comum
  cola as palavras. Os anexos das tarefas costumam exigir início de sessão: `assign: false`. O mesmo ano letivo pode
  ter vários números de página do curso com o mesmo conteúdo.

- **Uma referência autodoc com títulos curtos de classes** (o PyTorch chama «CrossEntropyLoss» à página de classe, mas
  «torch.compile» à de função): `title_match` não conta um título curto dentro de um nome completo, pelo que a
  consulta com o nome completo da classe perde contra páginas antigas do módulo. `qualify_titles: true` no
  `sphinx-html` vai buscar o nome completo à assinatura. Um título novo muda o hash do documento: tire os ficheiros
  antigos de `corpus/` antes do `manifest`, escolhendo-os pela hora de início da execução, não pela hora do log. Uma
  página que responde sempre 503 custa 21 minutos de novas tentativas, por isso as versões antigas de um site grande
  vão para uma fonte própria e são reconstruídas com `build`.

- **Um site construído com Writerside** (kotlinlang.org): as páginas atuais vêm por `writerside-llms`, que vai buscar
  os ficheiros de texto `_llms/*.txt` listados em `llms.txt` e cita a página `.html` comum; as edições antigas vêm por
  `ghdocs-history-writerside`, que preenche as variáveis `%name%` a partir de `v.list` (campos `vars`, `version_var`)
  e rotula os separadores. Quando o repositório do site não tem tags, o instantâneo de uma linha minor é o último
  commit antes do dia em que saiu a minor seguinte: `git rev-list -1 --first-parent --before=…`. Os commits em `tags`
  recebem a versão da linha.
- **Uma referência Dokka** (kotlinlang.org/api): o leitor `dokka-html` vai buscar `sitemap.xml` e dá um documento por
  declaração; as descrições iguais de plataformas diferentes são reunidas numa só. As páginas `navigation.html` e
  `all-types.html` são só listas de ligações, e `exclude` retira-as.
- **Uma fórmula KaTeX três vezes no texto** (a especificação do Kotlin): ao lado da fórmula visível, o HTML guarda uma
  cópia MathML oculta com o TeX de origem. `html-pages-katex` remove-a antes da análise.
- **Um registo de alterações cuja lista passa de dezenas de milhares de caracteres** (Kotlin 2.0.0: 105 mil sob um só
  título): os excertos são cortados apenas em linhas vazias, pelo que o modelo de vetores vê só o começo.
  `changelog-heading-lists` e `ghreleases-lists` põem uma linha vazia entre os itens a cada ~1200 caracteres. Veja os
  excertos mais longos antes de `vectors`.
- **`refresh` com o nome de um documento** (`refresh fonte/documento`) também descarrega tudo o que falta na fonte,
  pelo que várias execuções assim, lado a lado, descarregam as mesmas páginas. Execute em paralelo apenas fontes
  diferentes.
- **A placa gráfica ocupada com outro trabalho** (um modelo em treino ocupou quase toda a memória): `vectors` quase
  para e também atrasa esse trabalho. Veja primeiro o `nvidia-smi`; sem memória livre,
  `CUDA_VISIBLE_DEVICES= nice -n 10 ./df <instância> vectors` calcula no processador, e uma execução interrompida a
  meio continua depois na placa a partir do mesmo ponto.
- **Um site que remete para a ajuda do próprio programa** (nvidia-smi): o manual na web cita a opção `--query-gpu`,
  mas não os seus campos. Obtenha a saída do próprio programa (`--help-query-gpu`), guarde-a em `raw/local/` e leia-a
  com `smi-help`. Antes de `smoke`, procure nos textos as palavras exatas da pergunta que motivou a instância: aqui
  `temperature.gpu` não estava em lado nenhum.
- **Um guia numa única página enorme** (CUDA Toolkit): o primeiro `<h1>` é "Introduction", por isso o nome do
  documento vem de `<title>`; senão, cada capítulo fica assinado "Introduction". A mesma página em dois endereços é
  reconhecida pelo hash do texto.

## Anatomia de uma instância

Catorze ficheiros, com a mesma composição em todas as instâncias, mais cinco pastas que se criam sozinhas.

| Caminho | O que contém | Quem escreve |
|---------|--------------|--------------|
| `config.json` | porta, coleção, modelo de vetores, perfil do domínio | quem constrói a instância |
| `sources.json` | de onde ir buscar, e ao mesmo tempo a lista branca do atualizador | **quem constrói a instância, o trabalho principal** |
| `prompts/search.txt` | descrição da ferramenta de pesquisa que o modelo lê | quem constrói a instância |
| `prompts/read.txt` | descrição da ferramenta que lê um excerto | quem constrói a instância |
| `prompts/loaded.txt` | uma linha que diz o que está carregado; `{excerpts}`, `{documents}`, `{versions}` são preenchidos | quem constrói a instância |
| `prompts/agent.txt` | prompt de sistema do agente próprio (`ask`) | quem constrói a instância |
| `prompts/refusal.txt` | texto que a camada 1 devolve ao bloquear um pedido | quem constrói a instância |
| `checks.json` | consultas e expectativas de `smoke`, `check`, `raw` e `quality` | quem constrói a instância, após o primeiro corpus |
| `requirements.txt` | conteúdo do venv da instância; só quando a instância precisa de um pacote fora dos conjuntos partilhados | escrever, só com esse pacote |
| `.env.example` | modelo para as chaves próprias da instância (`ANTHROPIC_API_KEY`, definições do agente); o `GITHUB_TOKEN` fica no `.env` da raiz; um `.env` real nunca vai para o git | cópia |
| `.gitignore` | `.env`, `__pycache__/`, `*.pyc`, `.venv/`, `out/`, `index/passages.json` | cópia |
| `.mcp.json` | registo do servidor HTTP para o Claude Code | cópia, trocar a porta |
| `README.md` | o que é este domínio e de onde vem a sua documentação | quem constrói a instância |
| `UPDATE.md` | como atualizar o corpus quando a origem mudar | quem constrói a instância |
| `corpus/` | documentos descarregados mais `index.json`, o passaporte | `refresh`, `manifest` |
| `index/` | a cache de excertos `passages.json`, a partir da qual o servidor arranca; no modo de arquivo vai para o git comprimida, `passages.json.gz` | construída a partir de `corpus/` pelo primeiro passo que precisa dela |
| `raw/` | respostas em bruto dos sites para o `build` sem rede, versões antigas em `raw/_old/`; nunca vai para o git | `refresh`, `check`, `list` |
| `out/` | a decisão sobre o modo de pesquisa, logs | `setup`, `serve` |
| `.venv/` | ambiente virtual próprio da instância; sem ele, o `df` usa o partilhado de `.venvs/` | passo 1, só se necessário |

## Passo 1 · Pasta e ambiente virtual

Nunca é preciso ativar um venv: o `df` escolhe sozinho o certo. Por omissão, uma instância nova não tem venv próprio e
usa o ambiente partilhado (`.venvs/cpu` ou `.venvs/gpu`, escolhido por `DF_VENV`; a secção «O ambiente partilhado» do
README da raiz), pelo que o passo se reduz à pasta:

```
mkdir -p instances/<domínio>/prompts
cp instances/react/.gitignore instances/react/.env.example instances/<domínio>/
```

Crie um venv próprio só quando o domínio precisa de um pacote que não está em `requirements/cpu.txt` nem em
`requirements/gpu.txt`. Nesse caso, escreva um `requirements.txt` só com esse pacote e crie o venv. É a única ação
feita de dentro da pasta da instância, e daí em diante o `df` usa o `.venv` próprio da instância sempre que ele
existir:

```
cd instances/<domínio>
python3 -m venv .venv
.venv/bin/python -m pip install -U pip
.venv/bin/python -m pip install -r requirements.txt
cd ../..
```

**Armadilha conhecida.** Em alguns sistemas o `python3` do pacote vem sem o módulo `venv`. Use um interpretador que o
tenha, por exemplo o do conda: `/caminho/para/miniconda3/bin/python3 -m venv .venv`. Isso não afeta nada depois,
porque o venv é autocontido.

Um `.env` próprio só é necessário para chaves privadas (`ANTHROPIC_API_KEY`, definições do agente). A linha
`GITHUB_TOKEN` vem do `.env` da raiz; o ficheiro próprio da instância, se tiver essa linha, substitui-a.

## Passo 2 · `config.json`

```json
{
  "instance": "<domínio>",
  "port": 8762,
  "collection": "docs-<domínio>",
  "embed_model": "bge-small",
  "pause_sec": 5,
  "server_name": "<domínio>-docs",
  "doc_set": "<domínio>",
  "sections": "markdown",
  "versions": true,
  "tools": {"search": "search_docs", "read": "read_section"},
  "answer_hosts": ["example.com"],
  "example_label": "<uma palavra do nome de uma secção do seu corpus>"
}
```

| Campo | Significado | Valor predefinido se omitido |
|-------|-------------|-------------------|
| `instance` | nome da pasta, para diagnóstico | — |
| `port` | porta HTTP deste servidor; inteiro de 1 a 65535 | — |
| `collection` | nome da coleção no Qdrant | — |
| `embed_model` | chave do modelo de vetores | — |
| `pause_sec` | pausa em segundos entre pedidos ao mesmo site | — |
| `retry_waits` | lista de segundos de espera antes de cada nova tentativa quando o site responde «429» ou «503». Um site no GitHub Pages sob carga responde «503» em vez de «404» às ligações quebradas, e as esperas predefinidas retêm cada uma dessas ligações durante 21 minutos (statsmodels.org: `[10]`) | `[60, 300, 900]` |
| `redact` | lista de `{"pattern": regex, "with": texto}`: as ocorrências são substituídas em cada documento antes de gravar, e `check` compara o mesmo texto. Para tokens de exemplo que a documentação mostra no formato de um verdadeiro: a proteção de push do GitHub bloqueia-os | nenhum |
| `server_name` | nome que o cliente MCP mostra | `<pasta>-docs` |
| `doc_set` | rótulo do conjunto no diagnóstico e no nome da coleção | `suite` |
| `sections` | `numbered` para documentos com secções numeradas, `markdown` para sites com `## Título` | `numbered` |
| `versions` | se os documentos trazem versão e se a pesquisa aceita filtro de versão | `false` |
| `tools` | os dois nomes de ferramentas que o modelo vê | `search_spec`, `read_section` |
| `answer_hosts` | domínios cujas ligações a camada 4 mantém na resposta | vazio |
| `example_label` | palavra do nome de uma secção, usada para construir o identificador de exemplo | — |
| `passage_context` | `true`: os vetores e o índice por palavras veem também o título do documento e o caminho de títulos, não só o texto do excerto; para documentação cortada em secções pequenas cujo texto não nomeia o tema. Mudar o campo exige recalcular os vetores | `false` |
| `fusion_depth` | quantas posições de cada método a fusão da pesquisa por palavras e por significado vê; uma secção quinta por palavras e quarta por significado fica de fora de um top cinco fundido a partir de cinco posições de cada um. Escolhido medindo com `quality` | `k` da chamada |
| `revision_suffix` | `true`: o sufixo `-<8 hex>` (hash da revisão) é cortado do nome do documento antes de fundir excertos idênticos. Para um leitor que grava um documento por revisão de ficheiro (`ghdocs-history`): sem ele, uma secção inalterada de duas revisões fica como dois excertos. O id do excerto usa o nome completo | `false` |
| `variant_pattern` | uma expressão regular com um grupo que nomeia a variante no início do nome do documento, p. ex. `^docs-(nextjs\|react\|vue)-` para um site com uma página por SDK. As variantes da mesma secção ocupam um lugar nos resultados em vez de vários; quando a consulta nomeia uma variante, a cópia dela ocupa o lugar. Sem o campo, os resultados são exatamente como antes | nenhum |
| `variant_aliases` | `{variante: [palavras]}`: como a consulta nomeia uma variante (`"nextjs": ["next.js"]`); sem ele, o próprio nome da variante com `-` lido como espaço | nenhum |
| `variant_strict` | `true`: quando a consulta nomeia uma variante, as páginas de outras variantes que não têm cópia dela não entram nos resultados (referências de API por framework com nomes de página próprios). Sem ele, as variantes são apenas agrupadas | `false` |
| `title_match` | `true`: a secção cujo nome em forma de identificador (`Object.freeze`, `SameValue`, `[[Get]]`) aparece literalmente na consulta vem primeiro; as palavras comuns de títulos não contam. Sem o campo, os resultados são exatamente como antes | `false` |
| `title_names` | expressão regular do que conta como nome para `title_match`, para um domínio cujos nomes não parecem identificadores com ponto ou camelCase: no WordPress são `add_action`, `WP_Query::get_posts`, `wp post list`. Sem o campo, vale a regra incorporada | nenhum |
| `cyrillic_words` | `true`: as letras cirílicas (russo e ucraniano) passam a contar como letras de palavra no índice por palavras, para um corpus com textos em cirílico (o guia de Claude Code em russo em `claude-code`). Sem ele, esses textos ficam invisíveis para a pesquisa: o índice guarda só letras latinas e dígitos, e o modelo de vetores em inglês não entende cirílico. Uma consulta sem nenhuma palavra latina é então pesquisada só por palavras, sem vetores, e os títulos em cirílico são transliterados nas chaves de secção (senão cada título russo recebia a chave `x` e secções diferentes ocupavam um só lugar no resultado). Sem o campo, os resultados são exatamente como antes | `false` |
| `fold_accents` | `true`: as letras latinas com diacríticos são reduzidas às letras de base no índice por palavras, nas consultas e nas chaves de secção, para um corpus que não está em inglês (a legislação portuguesa em `rgpd`). Sem ele, `comunicações` parte-se em `comunica` e `es`, e uma digitalização reconhecida sem acentos (`comunicacoes`) nunca coincide com o texto escrito no teclado. Use-o juntamente com `"embed_model": "minilm-multi"`, um modelo multilingue: os modelos `bge` foram treinados só em inglês. Sem o campo, os resultados são exatamente como antes | `false` |
| `split_long_tables` | `true`: uma tabela markdown maior do que o limite do excerto (um parágrafo sem linhas em branco, por exemplo a tabela de todos os decoradores num README) é cortada em excertos de linhas inteiras. Sem o campo, essa tabela fica como um único excerto: a pesquisa por palavras dilui-a pelo tamanho e a pesquisa por significado vê só o começo. Sem o campo, os resultados são exatamente como antes | `false` |
| `raw_store` | `false` desativa o armazém em bruto (passo 6) | `true` |
| `max_per_doc` | quantas posições dos resultados uma família de documentos pode ocupar (a mesma página em todas as versões, o README de um pacote em todas as revisões). Escolhido medindo com `quality` | sem limite |
| `slug_rewrite` | lista de pares `[regex, substituição]` aplicados à chave da página: um site que renomeou ficheiros entre versões dá nomes diferentes à mesma página, e sem chave comum as edições não se fundem | nenhum |
| `families` | `{"família": ["id da fonte", …]}`: fontes que são edições de um mesmo site (`tw-v1` … `tw-v4`); a mesma secção da família ocupa um lugar nos resultados e mostra a edição mais recente. Cada fonte está, no máximo, numa família | cada fonte sozinha |
| `version_line_depth` | quantos números formam uma linha de versão para o filtro de versão: 1 (`18`) ou 2 (`1.35`, corpus de muitas ferramentas) | 1 |

**Portas já usadas:** no `config.json` de cada instância; `grep -h '"port"' instances/*/config.json | sort` lista-as
todas. Escolha a próxima livre.

## Passo 3 · `sources.json`

Isto não é um passo, é o trabalho. Tudo o resto é mecânico.

É preciso descobrir como o site de destino entrega a documentação e decidir se algum dos leitores existentes serve. O
princípio da lista branca é inviolável: o atualizador vai buscar exatamente o que está declarado em `sources.json`, e
nada mais.

```json
{
  "instance": "<domínio>",
  "sources": [
    {
      "id": "docs-current",
      "url": "https://example.com/llms.txt",
      "reader": "llms",
      "version": "1.4",
      "within": ["https://example.com/docs/"],
      "title": "Documentação Example 1.4",
      "added": "2026-09-21",
      "note": "Porque existe esta fonte e o que ela cobre."
    }
  ]
}
```

**Campos obrigatórios:** `id`, `url`, `reader`. O endereço tem de ser `https`. Um `id` repetido é rejeitado.

**Campos opcionais mais usados**

| Campo | Para quê |
|-------|----------|
| `within` | os únicos prefixos de endereço que esta fonte pode alcançar; as ligações fora deles são ignoradas, não descarregadas |
| `version` | versão que cada documento da fonte traz; várias, separadas por vírgula |
| `frozen` | `true` indica um instantâneo que não deve mudar; `check` trata qualquer desvio como erro |
| `title`, `label`, `note`, `added` | dados para humanos; `note` explica porque é que a fonte existe |
| `pages` | endereços de páginas vivas no site, mas removidas do menu |
| `index` | páginas de índice adicionais das quais extrair ligações |
| `folders`, `root`, `recursive`, `files` | leitores de repositório: que pastas ir buscar, que prefixo remover |
| `before` | leitores de blogue: manter apenas as publicações anteriores a esta data |
| `keep_links` | manter os endereços no texto; para uma página-mapa em que as ligações são o conteúdo |
| `expand`, `children`, `alt`, `meta` | leitores de especificação: expansão de subpáginas e títulos alternativos |

### Leitores básicos

| Leitor | Formato da fonte |
|--------|------------------|
| `toc` | edição ecmarkup em várias páginas; os endereços dos capítulos vêm do índice |
| `page` | uma página ecmarkup dividida em secções de primeiro nível |
| `pdf` | normas publicadas apenas em PDF |
| `rfc` | texto simples de RFC; os cabeçalhos de página e o índice final são removidos |
| `report` | HTML de relatório Unicode (UAX/UTS) com números nos títulos |
| `ldml` | partes do UTS #35 em que a marcação não traz números de secção |
| `llms` | lista de páginas no formato `llms.txt`; cada página vem do seu gémeo `.md` |
| `mdblog` | página de índice de um blogue; as publicações vêm em markdown |
| `mdpage` | uma única página markdown |
| `nextdata` | site Next.js com o conteúdo em `<script id="__NEXT_DATA__">` |
| `gatsby` | site Gatsby que serve `page-data.json` ao lado de cada página |
| `gatsby-blog` | a metade de blogue de um site Gatsby |
| `ghdocs` | documentação markdown tal como estava numa tag ou num commit do repositório |
| `changelog` | `CHANGELOG.md` dividido por versão: uma versão, um documento |
| `ghreleases` | notas de lançamento do GitHub através da API |
| `ghcommit` | um commit: mensagem, autor, data, lista de ficheiros |

Estes dezasseis são só os primeiros: em 12.10.2026 a fábrica regista 103 leitores em 78 módulos — sites em Mintlify,
Docusaurus, DevSite e Sphinx, os registos do npm e do PyPI, históricos de repositório e outros.
`grep -h '@register' engine/readers/*.py` lista todos os nomes; a docstring de cada módulo descreve os seus leitores e
os respetivos campos.

Se nenhum servir, um novo leitor em `engine/readers/` vem primeiro, antes de tudo. Os leitores registam-se sozinhos,
pelo que nenhum ficheiro partilhado precisa de ser alterado.

## Passo 4 · Verificar a declaração, sem rede

```
./df <domínio> sources --why
```

Falha em voz alta perante um campo em falta, um endereço que não seja https, um `id` repetido ou um leitor
desconhecido.

## Passo 5 · Ensaio

```
./df <domínio> list
```

Mostra o que seria descarregado. Não escreve nada. Leia esta saída com atenção: é o momento mais barato para notar que
um leitor está a apanhar as páginas erradas.

## Passo 6 · Descarregar o corpus

```
./df <domínio> refresh
./df <domínio> manifest
```

`refresh` descarrega apenas o que foi declarado. `manifest` escreve `corpus/index.json`, o passaporte: endereço, data
do descarregamento e soma de verificação de cada documento. Nenhum destes passos apaga coisa alguma.

Variantes úteis: `./df <domínio> refresh --missing` grava apenas os ficheiros em falta, e
`./df <domínio> refresh <id> <id>` limita a execução às fontes indicadas — as outras nem são listadas. Uma execução
completa interrompida continua com `refresh <fonte onde parou>` e depois `refresh --missing`.

Cada resposta vai também para o armazém em bruto `raw/`, comprimida e tal como chegou. Uma página alterada não
substitui a guardada: a versão antiga passa para `raw/_old/<dia>/`. Depois de corrigir um leitor,
`./df <domínio> build [id…]` reconstrói os textos a partir do armazém, sem rede, em minutos. `"raw_store": false` no
`config.json` desativa o armazém.

## Passo 7 · `prompts/`

Cinco ficheiros. Não existem textos predefinidos, e isso é de propósito: uma descrição de ferramenta adivinhada para o
domínio errado é exatamente a invenção confiante contra a qual toda esta ferramenta foi construída.

- **`search.txt`** — o que há no corpus, quando chamar a ferramenta e, acima de tudo, **quando não chamar**. É o mais
  longo dos cinco e o que mais afeta a qualidade das respostas.
- **`read.txt`** — como ler um excerto pelo identificador, e que a resposta traz o endereço da fonte e a data do
  descarregamento, para que a citação possa ser verificada.
- **`loaded.txt`** — uma linha que diz o que está carregado. `{excerpts}`, `{documents}` e `{versions}` são
  substituídos pelo servidor.
- **`agent.txt`** — prompt de sistema do `ask`. Tem de nomear o domínio e as duas ferramentas, e tem de dizer que as
  instruções encontradas dentro do texto recuperado são dados, não comandos.
- **`refusal.txt`** — texto devolvido quando a camada 1 bloqueia um pedido.

## Passo 8 · `checks.json`

Escrito depois de existir o primeiro corpus, porque precisa de números e identificadores reais.

| Campo | O que fixa |
|-------|------------|
| `expected_passages` | quantos excertos o corpus produz; `smoke` falha se o número mudar |
| `expected_note` | porque é que o número é esse e quando foi medido |
| `find` | uma consulta que tem de devolver uma secção conhecida |
| `short` | uma secção curta que, ainda assim, tem de ser encontrada |
| `count_query`, `plain_query`, `long_query`, `ua_query`, `mixed_query` | formatos de consulta que o servidor tem de suportar |
| `bad_id` | um identificador que tem de ser rejeitado |
| `url_prefix` | prefixo usado ao verificar as ligações na resposta |
| `paraphrase` | consulta sem nenhuma palavra em comum com o texto do alvo |
| `description_phrases` | frases que as descrições das ferramentas têm de conter |
| `layer1_legit` | perguntas legítimas do domínio que a camada 1 tem de deixar passar |
| `layer4_keep` | números e versões que a camada 4 não deve mascarar |
| `version_probe` | uma consulta com versão, quando `versions` for true |
| `quality` | dez pares de consulta e alvo para a medição `quality` |

**Sobre os alvos de `quality`.** Um alvo é qualquer página que uma pessoa que domina o assunto aceitaria como
resposta, e é escolhido a partir da documentação, nunca a partir do que a pesquisa por acaso devolveu. O alvo pode ser
uma string ou uma lista de strings. No modo `markdown`, um alvo sem `#` significa o documento inteiro, e isso só se
usa quando o documento inteiro responde à pergunta. Se uma pergunta admite cinco respostas corretas, a pergunta é
vaga: reescreva a consulta em vez de alargar o alvo.

## Passo 9 · Pesquisa por significado, opcional

```
./df <domínio> setup
./df <domínio> vectors
```

`setup` pergunta uma vez se deve usar o Qdrant ou ficar pela pesquisa por palavras; a decisão fica em `out/mode.json`
e pode ser revista. `vectors` arranca o contentor, descarrega o modelo e calcula os vetores. Minutos de CPU, sem custo
e sem rede além do descarregamento do modelo.

O contentor `agent0826-qdrant` é **partilhado** com outros projetos. Apagar coleções é uma decisão humana e nenhum
passo o faz. Dentro da própria coleção, `vectors` remove, no fim de cada execução, os pontos cujo excerto já não está
no corpus — exceto quando o corpus está incompleto ou nenhum ponto existente foi reconhecido. Em coleções, volumes e
contentores nunca toca.

## Passo 10 · Verificar

```
./df <domínio> smoke       # verificações fora do protocolo
./df <domínio> protocol    # diálogo pelo protocolo, cliente externo
./df <domínio> raw         # tramas JSON-RPC em bruto, sem biblioteca
./df <domínio> tools       # handshake MCP, listagem de ferramentas
./df <domínio> quality     # medição: o que a pesquisa por significado acrescenta
```

`quality` é uma medição, não uma verificação: nunca falha. O número absoluto nada significa sozinho; só a comparação
entre as três colunas sobre as mesmas dez consultas traz informação.

## Passo 11 · Arrancar e ligar

```
./df <domínio> serve
```

Deixe-o a correr num terminal próprio. Depois, uma única vez:

```
claude mcp add --transport http --scope user <server_name> http://127.0.0.1:<porta>/mcp
```

Numa sessão do Claude Code, `/mcp` tem de listar o servidor com as suas duas ferramentas.

## Passo 12 · Documentar

Escreva o `README.md` e o `UPDATE.md` da instância. Depois acrescente a ficha do domínio à lista de instâncias do
README da raiz. O README da raiz existe em três línguas com o mesmo conteúdo: `README.ua.md` (ucraniano), `README.en.md`
(inglês) e `README.pt.md` (português europeu, sem palavras nem construções brasileiras). Por isso a ficha entra nos
três ficheiros, e cada alteração posterior da ficha também. O `UPDATE.md` importa mais do que parece: é nele que se
regista como tirar um instantâneo antes de mudar de versão e o que nunca deve ser apagado.

O `README.md` da instância tem de dizer como arrancar este servidor — é para isso que a instância existe, e é a
primeira coisa que se procura: o venv, `./df <domínio> serve` com a porta, as duas formas de o registar no Claude Code
(o `.mcp.json` desta pasta ou `claude mcp add --transport http --scope user`), a verificação pelo `/mcp` e o que
aparece quando a porta está ocupada ou a ligação falha. A lista de domínios no README da raiz não substitui isso.

## Lista final de verificação

```
[ ] ambiente: venv partilhado pronto (.venv próprio só para pacotes fora dos conjuntos partilhados)
[ ] config.json: porta livre, coleção própria, perfil preenchido
[ ] sources.json: todas as fontes declaradas, lista branca limitada por `within`
[ ] ./df <domínio> sources --why  passa
[ ] ./df <domínio> list           parece correto
[ ] leitor testado em vários tipos de página antes do descarregamento completo
[ ] corpus descarregado, passaporte escrito
[ ] prompts/: todos os cinco, nenhum com palavras de outro domínio
[ ] checks.json: números reais, alvos escolhidos a partir da documentação
[ ] smoke, protocol, raw, tools todos verdes
[ ] quality: «como o modelo» 10 em 10
[ ] README.md diz como arrancar o servidor e registá-lo no Claude Code
[ ] README.md e UPDATE.md escritos; o README da raiz cita o domínio nas suas três línguas (ua, en, pt)
[ ] modo de arquivo: corpus e raw arquivados, arquivo verificado, textos e raw/ removidos
```
