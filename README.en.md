# docfactory — a factory of MCP documentation servers

*Українська: [README.ua.md](README.ua.md) · Português: [README.pt.md](README.pt.md)*

*This page is the full English translation of [README.ua.md](README.ua.md). The other documents it links to —
[UPDATE.md](UPDATE.md), the README of each instance, the instance catalog and the learning map — are written in
Ukrainian; [NEW-INSTANCE.md](NEW-INSTANCE.md) carries its own English version.*

One engine, many isolated servers. Each server answers questions about its own body of documentation — today
ECMAScript and React, tomorrow Vue, then Go or .NET — over MCP: search over a corpus plus the four protection layers
from module 6. Domains never mix: only the code is shared here, everything else belongs to each domain separately.

This is a multi-tenant design. Each domain is a separate instance (a tenant), and instances share nothing except the
engine, the server template and one Qdrant container. Nothing piles up into a common heap, because no data is global:
a command always receives the name of an instance and touches only that instance.

## Why it exists — an instrument against confident invention

This is not "documentation search", even though it looks like one from the outside. A model that does not know the
limits of what it was given does not stay silent — it invents: asked about a section it does not have, it names the
number of the neighbouring section with the same confidence. Everything here is built so that such an answer is hard
to utter:

- the corpus holds normative documents only — the specification itself and the standards it relies on; no tutorials,
  no articles, no comments from the internet;
- the unit of an answer is a clause with its section number, the document title, the source address and the fetch
  date, so every quotation can be checked in a minute — and a year later too;
- the tool descriptions are long on purpose: they tell the model when the tool must **not** be called (browsers, the
  DOM, Node, TypeScript — none of that is here, and a search would return "unrelated sections with convincing
  numbers"), they tell it to write the query with the identifiers of the specification itself and to build the answer
  "from the steps that came back, not from memory";
- the second of the four protection layers rejects `read_section` for an identifier that the search never showed — an
  invented id has no path to becoming "the text of the standard".

Three uses follow from this. Development strictly by the specification: an assistant that writes code quotes the
clause instead of recalling a blog article, and a review closes a dispute with one link. Interview preparation: the
same question from a person — what the standard really says about `Object.prototype.toString`, about type coercion,
about the iteration protocol — with an answer that carries a section number. Code review against the standard: a
reviewer who can quote 20.1.3.6 closes a dispute that an opinion cannot close.

And one boundary worth naming: the corpus answers what the standard **requires**, not what browsers **do**. A clause
can be normative for years before two engines agree on it. That is not a flaw — it is the border of the tool, and that
is exactly why every section that falls out of the index costs more than its size: it produces not silence but the
number of the neighbouring section, said with the same confidence.

## What is isolated per domain

- its own port and its own entry in Claude Code (the server runs permanently, and Claude Code connects to it by URL);
- its own collection in the shared Qdrant — `docs-<domain>`;
- its own document folder `corpus/`;
- its own `sources.json` — where that corpus is built from;
- its own config — name, collection, port, embedding model;
- its own profile — the server name, the names and descriptions of the tools, the agent prompt, the refusal text
  (`config.json` and `prompts/`), and also what to check this particular corpus with (`checks.json`);
- its own protected agent (Mode A) with all four layers.

Only `engine/` (how to build a corpus), `server/` (how to serve it) and `common/` (how to search) are shared. A new
domain changes nothing in them: it adds its own `instances/<domain>/` and, when needed, a new reader as a separate
module in `engine/readers/`.

## Layout

```
docfactory/
  engine/          shared: the sources schema, the whitelist, the reader registry, the corpus build, the vector fill
    readers/       toc  page  rfc  report  ldml  pdf  ·  llms  mdblog  nextdata  gatsby  gatsby-blog  ghdocs
                   changelog  ghreleases  mdpage  ghcommit   (+ new formats with new domains)
  server/          shared MCP server (HTTP) + four layers + the project's own agent; parameter: the instance config
  common/          shared search (by words and by meaning) and the domain profile
  instances/
    ecmascript/    sources.json   corpus/   config   prompts/   checks.json   ← the first instance, from today's final
    react/         sources.json   corpus/   config   prompts/   checks.json   ← the React documentation of every version
    vue/  go/  …
  new              the factory: create an empty instance
  tools/up.sh      start several servers from one terminal, see the calls made to them, Ctrl+C stops them all
```

## `sources.json` — the link store and, at the same time, the whitelist

One entry per source (endpoint). The fields:

- `id` — a stable key (`ecma262`, `ecma402`, `rfc4647`, `uts35-3-numbers`…);
- `url` — the address;
- `reader` — how to read the response: `toc`, `page`, `rfc`, `report`, `ldml`, `pdf`; for React — `llms`, `mdblog`,
  `nextdata`, `gatsby`, `gatsby-blog`, `ghdocs`, `changelog`, `ghreleases`, `mdpage`, `ghcommit` (a new domain brings
  a new reader);
- `title` — a human-readable name;
- `added` — the date the entry was added;
- `note` — why this source is in the corpus (instead of comments in the code);
- `expand: chapters` — for `toc`, so that a multi-page edition stays dynamic by chapters;
- `within` — for a source that is a site: the addresses the reader may fetch beyond the `url` itself; an entry with a
  trailing slash is a folder, one without it is a single page;
- `version` — the product version that the documentation of the source describes; it goes into the header of every
  document;
- `frozen: true` — a snapshot at a pinned tag or commit, whose content cannot change: `check` and `refresh` do not
  query it until its id is named explicitly (this way hours of pauses and the rate limit of someone else's API are not
  spent on something known to be the same);
- the fields of a single reader (`index`, `pages`, `folders`, `root`, `recursive`, `files`, `label`, `before`, `cite`,
  `keep_links`) — the docstring of the reader itself describes them.

This file does not only say where to download from; it also bounds the updater: only what is declared here may be
fetched, and nothing else. The allowed addresses are derived from the `url` of all entries (for `toc`, also the child
addresses of the same address; for a source with `within`, the addresses from that field); everything outside this
list is rejected. If some instruction — even one from a poisoned document — says "download from here" about an
undeclared source, the updater refuses. This is the same logic as in module 6, lowered to the download layer.

Control is by editing the file: add an entry and the source appears, remove it and the source disappears, change `url`
and the next update fetches from the new place. The commands: `./df <domain> sources` (the list), `./df <domain>
sources --why` (prints `note`), `./df <domain> refresh [id]` (fetches everything except the frozen sources, or the
named source, into `corpus/`), `./df <domain> refresh --missing [id]` (only fetches the missing files and does not
touch the existing ones).

## Instance lifecycle

```
./df new go                     # (not there yet, phase 5) create instances/go/: sources.json, config (docs-go, free port)
# fill instances/go/sources.json with the sources of the Go documentation
./df go refresh                 # download the corpus according to sources.json (only what is declared)
./df go vectors                 # fill the corpus into the docs-go collection
./df go serve                   # start the HTTP server on its own port
# add the URL entry to .mcp.json — Claude Code sees the go server
```

The steps are the same for any domain. Only `sources.json` differs and, occasionally, the set of readers.

## How to bring up an instance

The general part is the same for all domains, and what each domain has of its own is below, in the list of instances.
Everything runs from bash (Linux, macOS or WSL on Windows), from the root `docfactory/`, as `./df <domain> <step>`.
The venv is shared (the section "The shared environment" below; no instance has its own `.venv` today) and it is a
Linux one (`bin/python`), so `df` does not run from a native Windows shell.

Prerequisites: Python 3.10 or newer; Docker — only for meaning search, and it is optional; an Anthropic key — only for
a full run of the agent. The handshake, the server under Claude Code and the search all work without a key and without
Docker.

The shared environment is usually already there, and nothing has to be installed in the instance folder. An own venv
is built only when the domain needs a package outside `requirements/*.txt` (the domain then has its own
`requirements.txt` with just that package) — once, from the instance folder. This is the only step done from inside
`instances/<domain>/`; the venv does not have to be activated, now or later — `df` itself calls `bin/python` of the
right environment:

```
cd instances/<domain>
python3 -m venv .venv
.venv/bin/python -m pip install -U pip
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env            # write ANTHROPIC_API_KEY into it if you need the ask step
cd ../..                        # back to the root: all df steps run only from there
```

An own venv is optional: without it, skip the three lines with `.venv` (keep `cp .env.example .env` — the key for
`ask`), and `df` runs the rest on the shared environment, see "The shared environment" below.

After that, everything runs from the root `docfactory/` — `./df` is not found from the instance folder. Exactly one
step spends money — `ask`, the project's own agent: only it talks to the Anthropic model, and only it needs the key.
The server does not talk to a model at all: when the client is Claude Code, the model is Claude Code itself; it calls
the two tools and pays with its own tokens from the subscription that is already there. Without `.env` everything else
works, and `ask` stops before any network call with a hint about what is missing.

| Step | What it does | Network | Cost |
|------|--------------|:-------:|------|
| `sources [--why]` | the list of sources and the whitelist | no | $0 |
| `list` | what would be downloaded, without writing anything | yes¹ | $0 |
| `check [--deep] [id…]` | whether anything has changed upstream for a source; with names, only the named sources | yes¹ | $0 |
| `refresh [--missing] [id…]` | download the corpus, only what is declared; `--missing` — only the missing files | yes¹ | $0 |
| `build [id…]` | build the corpus from the store of raw responses (the instance's `raw/`), without the network | no | $0 |
| `manifest` | update the passport `corpus/index.json` | no | $0 |
| `setup` | ask once: Qdrant or word search | no | $0 |
| `vectors [--refill]` | fill the corpus into Qdrant — meaning search | local Docker | $0, minutes of CPU |
| `serve` | the MCP HTTP server on the instance's port; a separate terminal, leave it running | no | $0 |
| `status` | the state of the database and the update schedule | no | $0 |
| `smoke` | checks of the server that bypass the protocol | no | $0 |
| `protocol` | a dialogue over the protocol, with a third-party client | no | $0 |
| `quality` | a measurement: what meaning search gives | no | $0 |
| `raw` | raw JSON-RPC frames, without a library | no | $0 |
| `tools` | the MCP handshake: it must show `search_spec` and `read_section` | no | $0 |
| `ask "question"` | a full run of the project's own agent with all four layers | Anthropic | **paid** — model tokens, the key is needed |

¹ Only the addresses declared in `sources.json` — the whitelist.

Starting the server and connecting Claude Code is a separate section below: "How to start a local MCP server".

Meaning search does not work without Docker, and that is no trouble: by default the server searches by words, and that
is enough. `vectors` starts the container `agent0826-qdrant`, downloads the embedding model and computes the vectors
for a few minutes — once; after that, only the changes. The question "start it or not" is asked once: the first
`serve` in a live terminal asks by itself while the decision is not yet written to `out/mode.json`; `setup` asks the
same question again at any time, and the answer can be changed in either direction.

**If the WSL terminal thinks for a long time after every Enter.** This happens when the repository lies on the Windows
disk (`/mnt/c/...`) and the bash prompt shows the git state — the marks `*` and `+` next to the branch name (the
variable `GIT_PS1_SHOWDIRTYSTATE` in `~/.bashrc`). To draw them, git checks every tracked file after every command;
with the corpora there are tens of thousands of files here, and every check crosses the boundary between the Linux and
Windows file systems. The marks are switched off for this repository only — once, from the root `docfactory/`:

```
git config bash.showDirtyState false
```

The branch name stays in the prompt, only the change marks disappear, and in other repositories everything is as it
was. With 43 thousand files, the prompt then appears in 0.15 s instead of about 30 s. To bring the marks back, run the
same command with `true`.

## The shared environment

A venv is a folder with a Python interpreter and the packages for this project only; `df` calls it itself. Earlier
every instance had its own `.venv` and `.env`: 110 instances took about 48 GB (~300 MB for a CPU build, ~2.6 GB for a
GPU build, that is, one with the CUDA libraries for computing on an NVIDIA graphics card) and a hundred copies of the
same GitHub token. The package sets of the instances were almost identical, so now there is also a shared environment:
two venvs and one `.env` in the root, outside git. All 110 instances are already on the shared environment: none has
its own `.venv`, and `df` will still take an own one if it ever appears (the rules are below).

| | CPU | GPU |
|-|-----|-----|
| Where it lies | `.venvs/cpu` | `.venvs/gpu` |
| Built from | `requirements/cpu.txt` | `requirements/gpu.txt` and `requirements/gpu-ocr.txt` |
| Vectors | `fastembed` | `fastembed-gpu` and `onnxruntime-gpu[cuda,cudnn]` |
| Size | ~525 MB | ~2.6 GB (~2.8 GB with page recognition) |

The contents of each are the union of all the different sets that the `requirements.txt` files of the instances had:
the base (`anthropic`, `python-dotenv`, `mcp[cli]`), the vectors, `PyYAML`, `pypdf` and `pypdfium2`. The only
difference is `rapidocr-onnxruntime` (recognition of scanned PDFs, the reader `cncfcurriculum`, needed only by the
kubernetes instance, and only for `refresh` and `build`). `cpu.txt` has it, and `gpu.txt` deliberately does not: it
declares a dependency on plain `onnxruntime`, and that package, in one venv with `onnxruntime-gpu`, overwrites its
files. So for `gpu` the recognition is a separate second build step, see below. Both venvs are built from the root
`docfactory/` in the same way (the example is for `cpu`; for `gpu`, the same with `gpu`):

```
python3 -m venv .venvs/cpu
.venvs/cpu/bin/python -m pip install -U pip
.venvs/cpu/bin/python -m pip install -r requirements/cpu.txt
```

**Recognition in `gpu`: the second build step.** After `requirements/gpu.txt`, one more file is installed into
`.venvs/gpu`, and it must be installed with `--no-deps` (without it pip would pull in plain `onnxruntime` and
overwrite the GPU build):

```
.venvs/gpu/bin/python -m pip install --no-deps -r requirements/gpu-ocr.txt
```

It holds `rapidocr-onnxruntime` and what that package lacks on top of `gpu.txt` (`opencv-python`, `shapely`,
`pyclipper`, `six`, ~145 MB), all with pinned versions. `onnxruntime-gpu` is the same `onnxruntime` module, and the
CPU provider stays in it; that provider is exactly what the recognition needs, so it works (the text comes out the
same as on `cpu`). The price is one formal line in `pip check`: "rapidocr-onnxruntime 1.2.3 requires onnxruntime,
which is not installed"; there should be no other complaints. Without this step everything works except the reader
`cncfcurriculum`, and that reader stops with a hint about what is missing.

A GPU is not required for the work: without one, `onnxruntime-gpu` computes on the CPU with the same numbers, and
`common/embed.py` sees by itself whether CUDA responds; only the `vectors` step is much slower on the CPU — roughly
hours for 60–150 thousand excerpts and about a day for the largest corpus (dotnet, 500 thousand), whereas a GPU gives
~800 excerpts a second, that is, minutes. `fastembed` and `fastembed-gpu` are deliberately not mixed in one
environment — they write into the same folder.

**How `df` chooses the venv.** Three rules, in order:

| # | Condition | What is taken |
|---|-----------|---------------|
| 1 | `DF_USE_SHARED=1` in the environment | the shared one, `cpu` or `gpu` according to `DF_VENV` — needed to try the shared environment on an instance that still has its own `.venv` |
| 2 | the instance has its own `.venv` (today none has) | that one, as before |
| 3 | there is no own `.venv` | the shared one named by `DF_VENV` |

`DF_VENV` is `cpu` or `gpu`: an environment variable and, when it is absent, the line `DF_VENV=…` in the root `.env`;
without both, `cpu`. The name is checked only when the shared environment is really taken. When there is neither an
own venv nor a shared one, `df` names both paths and stops. The rest of the behaviour of `df` (`DF_INSTANCE_DIR` and
the others) has not changed.

**The root `.env`.** The shared keys lie in the `.env` of the root `docfactory/` (it does not get into git; the
template is `.env.example` next to it): `GITHUB_TOKEN` and `DF_VENV`. The code reads it after the instance's `.env`
and does not overwrite what is already set, so an instance's own value is always stronger: the private keys —
`ANTHROPIC_API_KEY` and the agent settings (five instances have them) — stay in the instance's own `.env`. An empty
line `GITHUB_TOKEN=` means "not set", and the search goes on. The token, as before, goes only to `api.github.com`; the
environment variables of the process are not read for it, and `df` does not execute the file — only the single line
`DF_VENV` is taken from it, through `grep`. Instances that have their own `.env` with a token behave as before, down
to the byte.

**A new instance** has no venv of its own: the step "Folder and virtual environment" in
[NEW-INSTANCE.md](NEW-INSTANCE.md) comes down to a folder, and an own `requirements.txt` and `.venv` are needed only
when the domain needs a package outside `requirements/*.txt`.

**How to move an existing instance.** All existing instances have already been moved (19 October 2026); the steps stay
for the case when an own `.venv` appears again (they are not run automatically; details are in
[UPDATE.md](UPDATE.md)). During the next update, once `vectors`, `smoke` and `quality` have passed on the own venv:
make sure that the instance's `requirements.txt` has no lines outside `requirements/*.txt`; run `smoke` and `quality`
with `DF_USE_SHARED=1` and compare the numbers; then a person removes `instances/<domain>/.venv` by hand — no `df`
step deletes a venv. Without it `df` takes the shared environment. The instance's own `.env` can be left as it is.

**`serve` on the CPU.** By default the `serve` step does not see the GPU: `df` sets an empty `CUDA_VISIBLE_DEVICES`,
and `common/embed.py` computes the query vector on the CPU. `DF_SERVE_GPU=1` brings the GPU back; `vectors` and the
other steps are not affected, the GPU works there as it did. The reason is measurements on an RTX 2070 Super in WSL
(`bge-small`, the `gpu` venv, the nuget instance, three runs each):

| What was measured | CPU | GPU |
|-------------------|----:|----:|
| Video memory of one process | 0 | 190–260 MB (under a batch of 32 excerpts in `vectors` — ~380 MB) |
| Loading the model | 0.84–0.98 s | 0.82–1.11 s |
| The first query | 7–16 ms | 140–220 ms |
| One query in a warmed-up process (median) | 5.7–7.2 ms | 2.5–3.0 ms |
| Ten queries in a row | 58–92 ms | 21–26 ms |
| Ten queries in one batch | 35 ms | 4–7 ms |
| `quality` as a whole (10 queries, including start-up) | 8.9–9.2 s | 9.2–10.7 s |

The server computes one short query at a time, and a whole meaning query together with Qdrant takes 20–30 ms, so the
GPU's gain of 3–4 ms goes unnoticed. On the other hand, every `serve` process with CUDA would hold ~250 MB of video
memory for as long as it lives and would pay 150–200 ms on the first query. Video memory was measured as the growth of
the total usage in `nvidia-smi` (in WSL it does not show separate processes). A side detail: with an empty
`CUDA_VISIBLE_DEVICES`, `common/embed.py` takes `CPUExecutionProvider` straight away, so in the `gpu` venv the server
console does not print the ORT warning "EP Error … Falling back to CPUExecutionProvider" (earlier `onnxruntime-gpu`
tried CUDA twice and loaded the model a second time). The warning remains only with `DF_SERVE_GPU=1` and no working
CUDA.

## How to start a local MCP server

The server under Claude Code is a separate process: it is kept running, and Claude Code connects to it by its address.
Hence the order: first the server, then the entry in the client, then the check.

**1. Start the server** — a separate terminal, from the root `docfactory/`, and leave it running (the example for the
`ecmascript` instance: `./df ecmascript serve`):

```
./df <domain> serve
```

The port is taken from the instance's `config.json` (ecmascript has `8760`, address `http://127.0.0.1:8760/mcp`; react
— `8761`; nestjs — `8762`; astro — `8763`; supabase — `8764`; react-router — `8765`; clerk — `8766`; tanstack-query —
`8767`; react-hook-form — `8768`; zod — `8770`; zustand — `8771`; typescript — `8772`; v8 — `8773`; wasm — `8774`;
tailwind — `8775`; redux — `8776`; patterns — `8777`; vite — `8778`; nextjs — `8779`; docker — `8780`; kubernetes —
`8781`; linux — `8782`). From start to the first answer it takes seconds: that is how long the word index takes to
build. The exception is astro: its corpus is three times larger than the others together, and a cold start from the
Windows disk lasts about three minutes, during which the terminal is silent. The server is ready when it has printed
the line with the address.
The very first `serve` in a live terminal may ask whether to start Qdrant; the answer `n` is safe — nothing is
installed, and the server searches by words.

**2. Add the server to Claude Code** — in one of two ways:

- open the folder `instances/<domain>/` as a project in Claude Code: it sees the `.mcp.json` of that folder and offers
  the server, which has to be confirmed;
- or with a command: `claude mcp add --transport http --scope user <name> http://127.0.0.1:<port>/mcp` (the example
  for `ecmascript`: `claude mcp add --transport http --scope user ecma-spec http://127.0.0.1:8760/mcp`). The flag
  `--scope user` makes the server visible in all projects, not only in the folder it was added from.

This is done once — the entry stays, and from then on step 1 alone is enough.

**The limit on a tool description.** Claude Code cuts the description of every MCP tool to 2,048 characters, and the
`search_docs` descriptions in the factory are longer (from 2.4 thousand in ecmascript to 8.7 thousand in kubernetes):
the model sees only their beginning — what is here and when to call the tool — and the rules about versions and "what
is not here" do not reach it. Since Claude Code 2.1.280 the limit is set by the environment variable
`CLAUDE_CODE_MAX_MCP_DESCRIPTION_LENGTH` (for example, `16000`), which can be put into the `env` block of the file
`~/.claude/settings.json`; older versions have no such variable and the limit is fixed — `claude --version` shows the
version, `claude update` updates it. The variable acts on the whole client, not on one server: it lifts the 2,048
limit for every MCP server of the session, and a tool description is text that the client must treat as untrusted. Set
it only where all the servers of the session are yours (local instances of the factory). The project's own agent (the
`ask` step) passes the descriptions in full; the limit does not concern it.

**3. Check the connection.** In a Claude Code session, the command `/mcp`: there must be a server and two tools —
`search_spec` and `read_section` in ecmascript, `search_docs` and `read_section` in react, nestjs, astro, supabase,
react-router, clerk, tanstack-query, react-hook-form, zod and zustand (the names are set by the instance's
`config.json`). Outside a session the same list is given by `claude mcp list`. The same tool names in different
instances do not prevent keeping all eleven servers connected at once: Claude Code tells them apart by itself.


**The same server from another place.** A server can have any number of clients at once: a second VS Code window,
another folder, Claude Desktop. `serve` need not and must not be started a second time for this — the port is already
held by the first process. Whether a new window sees the server is decided not by the folder but by the scope of the
entry: **local** (the default) is tied to the folder it was added from; **project** is the `.mcp.json` inside the
instance folder; **user** lies at the top level of `~/.claude.json` and is visible from all windows. Work from a
second place needs exactly user — that is, the same `claude mcp add` from step 2, with the flag `--scope user`. Where
an existing entry lies is shown by `claude mcp list`.

Claude Desktop takes the same address as a server of the HTTP type — also when it is a Windows program and `serve`
lives in WSL: WSL2 forwards the ports of the Linux side to the Windows `127.0.0.1` for as long as the WSL machine
itself is alive. From another computer on the network the server is unreachable on purpose: it listens on `127.0.0.1`,
not on `0.0.0.0`, and has no authentication.

**4. Stop the server.** In the terminal where it lives — Ctrl+C. If the terminal is lost, the process is found by its
port and stopped by its number: `ss -ltnp | grep <port>` shows `pid=NNNN`, then `kill NNNN`. `kill -9` is not needed —
the server exits on TERM. Stopping by name (`pkill -f spec_mcp`) is not a good idea: the pattern matches the servers
of other instances, and sometimes the very shell it was run from. The ports of the instances are different, so
stopping one does not touch the others.

**5. If something is wrong.** "failed / not connected" — almost always the server is not started (step 1) or the port
is different; compare the address with the `port` field in the instance's `config.json`. After the server starts,
Claude Code reconnects by itself: neither the entry in `.mcp.json` nor the session has to be restarted. `[Errno 98]
address already in use` on `serve` is the opposite: the port is already taken, almost always by a previous, forgotten
`serve`; `ss -ltnp | grep <port>` shows who exactly holds it, and that process has to be stopped. An instance must not
be started on another port: the port is declared in `config.json`, and that is the port the entry in the client knows.

**6. Several instances from one terminal — `tools/up.sh`.** When the work needs several servers, keeping a separate
terminal for each is inconvenient, and the call log of each server lies in a separate file. The script `tools/up.sh`
starts all the needed servers from one terminal, shows the calls made to them as one feed, and stops them all
together.

```
tools/up.sh astro express mdn     # start these instances
tools/up.sh --help                # short help
```

The instances have to be named every time. There is no default list, so `tools/up.sh` without arguments starts
nothing: it prints an error and an example of a call.

The script does four things in turn:

1. For each instance it takes the port from `config.json`. Sometimes a docfactory server of this very instance already
   listens on the port, for example one started earlier in another terminal. Then the script does not start a second
   server; it takes this one under its supervision as its own: it shows its calls and stops it together with the rest.
   The script checks that this is exactly that server by the command of the process (`spec_mcp.py --serve`) and by the
   instance folder in its environment (`DF_INSTANCE_DIR`). If anything else holds the port, the script skips the
   instance and says so.
2. It starts the remaining instances with the usual `./df <instance> serve`. The server output is appended to
   `instances/<instance>/out/serve.log`, and the old content of the file stays. When all the ports have started
   listening, the script prints every instance with its port and process number (PID).
3. Then the script shows the feed of calls. The server writes every tool call to the log
   `instances/<instance>/out/calls.log`, and the script prints every new line of these logs with the instance name at
   the start. This shows which instance was addressed, with what query, and what it found (the server writes this log
   line in Ukrainian; the word before the number means "found"):

   ```
   13:38:41  zod                search_docs query='z.discriminatedUnion' k=2 -> знайдено 2 (meaning+words)
   ```

   Only the calls made after the script started get into the feed. The `smoke` and `quality` steps write to the same
   logs, so their calls appear in the feed too. If a server crashes by itself, the script says so and shows the last
   lines of its `serve.log`.
4. Ctrl+C or a closed terminal window stops all the servers under supervision: both those started by the script and
   those it picked up. The script does not touch other servers. It stops the servers by their process numbers and
   prints which ones stopped. The script does not touch the corpus, the logs or the vectors.

While the script is running, the state of the servers can be checked from another terminal: `ss -ltnp | grep -E
':(8763|8791)\b'` (put in your own ports). The command shows only the ports that are listening at the moment.

The step-by-step instructions for each domain are in the README of its instance, in the section "Спосіб Б" (it means
"Way B"; the instance READMEs are written in Ukrainian): [ecmascript](instances/ecmascript/README.md),
[react](instances/react/README.md), [nestjs](instances/nestjs/README.md), [astro](instances/astro/README.md),
[supabase](instances/supabase/README.md), [react-router](instances/react-router/README.md),
[clerk](instances/clerk/README.md), [tanstack-query](instances/tanstack-query/README.md),
[react-hook-form](instances/react-hook-form/README.md), [zod](instances/zod/README.md),
[zustand](instances/zustand/README.md).

## Updating the corpus

The corpus is the folder `instances/<domain>/corpus/`: a local copy of the documentation as ordinary text files. It
was downloaded from the official sites listed in the instance's `sources.json` (for ecmascript these are tc39.es,
ecma-international.org, unicode.org and rfc-editor.org). The originals on those sites change, and our copy does not
learn about it by itself — an update is started by hand, five steps of one command each:

1. **Comparison** — `./df <domain> check`. It goes to every address in `sources.json` and compares the original with
   our copy. It only prints the difference — "new", "changed", "gone" — and downloads and changes nothing.
2. **Download** — `./df <domain> refresh <what exactly>`. It fetches fresh versions of the named documents from the
   same addresses and overwrites them in `corpus/`; without names it downloads the whole corpus again.
3. **Passport** — `./df <domain> manifest`. The passport is the file `corpus/index.json`, a description of our copy:
   for every document, the address, the download date and the checksum of the text. It is by these checksums that the
   comparison tells "changed" from "the same", so after a download the passport is regenerated — otherwise the next
   `check` would show what has already been downloaded as a new change.
4. **Vectors** — `./df <domain> vectors`, and only if meaning search (the one through Qdrant) is switched on for the
   instance. Such a search keeps every excerpt of text in the database as a numeric fingerprint, a vector; when the
   text has changed, the fingerprint has to be computed again. The command sees by itself what has changed and
   computes only that. With the default word search this step simply does not exist.
5. **Restart** — Ctrl+C in the terminal where `serve` lives, and `./df <domain> serve` again. The server reads
   `corpus/` once, at start, so it sees the fresh copy only after a restart.

During an update the instance also keeps the raw responses of the sites — in the folder `raw/`, outside git. Then a
fix to a reader does not require a new download: `./df <domain> build` builds the texts from the store without the
network, in minutes. Old versions of pages are not deleted; they move to `raw/_old/`. The store is on by default
(`"raw_store": false` in `config.json` switches it off): the instances built earlier create it with their very first
update. Between updates it lies, like the texts, in the instance's archive — the server does not need it.

The same path in detail — what takes how long, with Qdrant and without it, special cases such as a shift of chapters —
is in a separate reference: [UPDATE.md](UPDATE.md).

## Instance families

Some instances are not complete by themselves: a question to one of them ends in another. Such instances are gathered
into families, and they are started in Claude Code together. A family is marked in each of its members in three ways:
the `.mcp.json` of the instance folder lists all the servers of the family (having connected any one of them, Claude
Code sees the rest), `prompts/loaded.txt` tells the model that the set is part of a family and which servers
complement it, and the instance README has a section "Родина …: піднімати разом" ("The … family: start together") with
this same table. A new family member is added to all three places of every member and to the table below.

**The Node family** — what Node.js itself is built from (the libraries of the Node ecosystem — express, fastify,
nodemailer and so on — do not belong here: they are separate instances):

| Instance | Server | Port | What |
|----------|--------|-----:|------|
| `nodejs` | `nodejs-docs` | 8796 | the Node.js API, npm, the release schedule and what each release contains |
| `v8` | `v8-docs` | 8773 | the JavaScript engine |
| `libuv` | `libuv-docs` | 8838 | the event loop, the thread pool, input and output |
| `openssl` | `openssl-docs` | 8839 | `crypto`, `tls`, certificates |
| `icu` | `icu-docs` | 8840 | `Intl`, normalisation, time zones |
| `cares` | `cares-docs` | 8841 | `dns.resolve*` |
| `llhttp` | `llhttp-docs` | 8842 | the HTTP/1.x parser |
| `nghttp2` | `nghttp2-docs` | 8843 | `http2` |

**The Redis family** — the server, two clients for Node.js, queues on top of them and the managed platform Upstash:

| Instance | Server | Port | What |
|----------|--------|-----:|------|
| `redis` | `redis-docs` | 8845 | the Redis server: commands, `redis.conf`, persistence, replication, Sentinel, Cluster |
| `ioredis` | `ioredis-docs` | 8846 | the ioredis client for Node.js |
| `node-redis` | `node-redis-docs` | 8847 | the official node-redis client (the `redis` package) with its modules |
| `bullmq` | `bullmq-docs` | 8848 | BullMQ and Bull queues, the Bull Board and Arena dashboards, `@nestjs/bull*` |
| `upstash` | `upstash-docs` | 8849 | the Upstash platform: Redis over HTTP, ratelimit, QStash, Workflow, Vector, Search, Box… |

**The Mongo family** — the server, the official Node.js driver and Mongoose with its ecosystem:

| Instance | Server | Port | What |
|----------|--------|-----:|------|
| `mongodb` | `mongodb-docs` | 8850 | the MongoDB server of all lines 2.2–9.0, mongosh, Database Tools |
| `node-mongodb` | `node-mongodb-docs` | 8851 | the official Node.js driver (the `mongodb` package) and `bson` |
| `mongoose` | `mongoose-docs` | 8852 | Mongoose and its add-ons: `@nestjs/mongoose`, Typegoose, memory-server, plugins |

**The Kafka family** — Apache Kafka itself and three clients for Node.js:

| Instance | Server | Port | What |
|----------|--------|-----:|------|
| `kafka` | `kafka-docs` | 8886 | Apache Kafka itself, 0.7–4.4: brokers, KRaft, configuration, the protocol, Connect, Streams |
| `kafkajs` | `kafkajs-docs` | 8887 | the KafkaJS client for Node.js (the NestJS Kafka transport is built on it) |
| `confluent-kafka-javascript` | `confluent-kafka-javascript-docs` | 8888 | the Confluent client `@confluentinc/kafka-javascript` on librdkafka |
| `platformatic-kafka` | `platformatic-kafka-docs` | 8889 | the client `@platformatic/kafka` in pure TypeScript |

**The RabbitMQ family** — the broker itself and three libraries for Node.js:

| Instance | Server | Port | What |
|----------|--------|-----:|------|
| `rabbitmq` | `rabbitmq-docs` | 8890 | RabbitMQ itself, 3.11–4.4: queue types, exchanges, acknowledgements, clustering, `rabbitmq.conf`, release notes |
| `amqplib` | `amqplib-docs` | 8891 | the amqplib client for Node.js (the NestJS RMQ transport is built on it) |
| `amqp-connection-manager` | `amqp-connection-manager-docs` | 8892 | reconnection on top of amqplib, the second half of the NestJS RMQ transport |
| `golevelup-nestjs-rabbitmq` | `golevelup-nestjs-rabbitmq-docs` | 8893 | the NestJS module `@golevelup/nestjs-rabbitmq` with `@RabbitSubscribe` and `@RabbitRPC` |

**The NATS family** — the server itself and the client for Node.js; the NATS transport for NestJS is in
`@nestjs/microservices`, that is, in `nestjs`:

| Instance | Server | Port | What |
|----------|--------|-----:|------|
| `nats` | `nats-docs` | 8894 | NATS itself, 2.11–2.15: core NATS, JetStream, KV, Object Store, clusters, security, configuration, releases |
| `nats-js` | `nats-js-docs` | 8895 | the nats.js client: the `nats` 2.x package (the NestJS NATS transport is built on it) and the `@nats-io/*` 3.x packages |

**The Resend family** — the email sending service with its SDK for Node.js, and React Email, with which the emails are
laid out:

| Instance | Server | Port | What |
|----------|--------|-----:|------|
| `resend` | `resend-docs` | 8896 | the Resend API, the dashboard, webhooks, domains and deliverability, the `resend` SDK for Node.js 0.1–6.34 |
| `react-email` | `react-email-docs` | 8897 | React Email 2.1–6.11: components, `render()`, the CLI and the preview, integrations with email services |

**The .NET family** — Microsoft's platform, language, web, data, testing and package manager. Each instance is
separate because it has its own versions and its own site, but a question about C# runs into the class library, one
about EF into SQL Server, one about a test with a database into Testcontainers, one about a package into NuGet:

| Instance | Server | Port | What |
|----------|--------|-----:|------|
| `dotnet` | `dotnet-docs` | 8866 | the .NET platform 1.0–10.0: the site, the `dotnet` CLI, the API reference, F#, Visual Basic, .NET Framework |
| `csharp` | `csharp-docs` | 8878 | the C# language: the site on the release day of 7.0–14, ECMA-334 in all editions, proposals, Roslyn |
| `aspnetcore` | `aspnetcore-docs` | 8862 | ASP.NET Core 1.0–10.0 and classic ASP.NET |
| `entityframework` | `entityframework-docs` | 8865 | EF Core 1.0–10.0, EF6, providers |
| `sqlserver` | `sqlserver-docs` | 8864 | SQL Server 2016–2025, Azure SQL, T-SQL |
| `dotnet-testing` | `dotnet-testing-docs` | 8870 | xUnit, NUnit, bUnit, Moq, NSubstitute, FluentAssertions, Shouldly, AngleSharp, Respawn |
| `testcontainers-dotnet` | `testcontainers-dotnet-docs` | 8867 | Testcontainers for .NET |
| `nuget` | `nuget-docs` | 8869 | NuGet: the site, `nuget.exe` and `dotnet nuget`, packages, the V3 protocol |

Outside the family, but connected in the same way when needed: `playwright` (`playwright-docs`, port 8788) — it holds
Playwright for .NET (the NuGet package `Microsoft.Playwright`) next to the versions for Node.js, Python and Java.

**The Vue family** — the framework itself with its official libraries, and VueUse with the separate projects of its
organisation. The VueUse functions stand on Vue's reactivity, so a question about them often ends in Vue itself, Vue
Router or Pinia:

| Instance | Server | Port | What |
|----------|--------|-----:|------|
| `vue` | `vue-docs` | 8929 | Vue 0.7–3.5 (vuejs.org at every stable release), Vue Router, Pinia, Vuex, Vue Test Utils, the changelog of the 3.6 pre-release |
| `vueuse` | `vueuse-docs` | 8930 | VueUse 2.x–15.0, `@vueuse/motion`, `@vueuse/gesture`, `@vueuse/sound`, `@vueuse/head` |

**The Svelte family** — the compiler itself with the `sv` CLI, and SvelteKit, the application framework built on it. A
SvelteKit page is a Svelte component, so a question about `load` or form actions often ends in runes and template
syntax:

| Instance | Server | Port | What |
|----------|--------|-----:|------|
| `svelte` | `svelte-docs` | 8931 | Svelte 1.x–5.57 (svelte.dev from the tag of every minor), the tutorial, the blog, the `sv` CLI, vite-plugin-svelte, svelte-check |
| `sveltekit` | `sveltekit-docs` | 8932 | SvelteKit 1.0–3.1, the module reference, adapters, `@sveltejs/package`, `@sveltejs/enhanced-img`, Sapper |

**The D3 family** — the visualisation library D3 and Observable Plot, the charting library of the same team, built on
D3. Plot takes scales, shapes, projections and formats from D3, so a question about a Plot chart often ends in a D3
module — and the other way round: a quick chart that is written by hand in D3 is one line in Plot:

| Instance | Server | Port | What |
|----------|--------|-----:|------|
| `d3` | `d3-docs` | 8933 | D3 3.x–7.9: d3js.org, the 3.x reference, the README of 42 modules for every version, the Observable notebooks of the D3 team |
| `observable-plot` | `observable-plot-docs` | 8934 | Observable Plot 0.1–0.6.17: the Plot site from the tag of every 0.6 release, the README, changelogs, notebooks about Plot |

**The three.js family** — the 3D graphics library three.js and React Three Fiber, a React renderer for it, with drei,
a library of ready-made components. Every JSX element in Fiber is a three.js class with its props, so a question about
Fiber often ends in the three.js reference — and the other way round:

| Instance | Server | Port | What |
|----------|--------|-----:|------|
| `threejs` | `threejs-docs` | 8935 | three.js r54–r186: the reference, the add-ons, the manual, the examples, the wiki, the releases |
| `react-three-fiber` | `react-three-fiber-docs` | 8936 | @react-three/fiber 1.0–9.8 and drei 1.5–10.7: documentation, README, releases, the npm registry |

To start a family: `./df <instance> serve` for each member in a separate terminal (the ports differ) and one `claude
mcp add --transport http --scope user <server> http://127.0.0.1:<port>/mcp` for each, in WSL and in Windows. The whole
family can also be started from one terminal: `tools/up.sh <instance> <instance> …` (item 6 of the section "How to
start a local MCP server").

**The "Reinforcement learning" family** — the theory and the libraries that apply it (PyTorch, on which
Stable-Baselines3 and d3rlpy run, does not belong here: it is a separate instance, `pytorch`):

| Instance | Server | Port | What |
|----------|--------|-----:|------|
| `reinforcement-learning` | `reinforcement-learning-docs` | 8971 | the theory: books, courses and papers on reinforcement learning and bandits, a trading environment, learning from recorded history |
| `gymnasium` | `gymnasium-docs` | 8972 | Gymnasium 0.26–1.4: the environment interface, spaces, wrappers, vector environments |
| `stable-baselines3` | `stable-baselines3-docs` | 8973 | Stable-Baselines3 0.11–2.9, sb3-contrib and RL Zoo: ready-made algorithms, callbacks, vector environments |
| `d3rlpy` | `d3rlpy-docs` | 8974 | d3rlpy 0.2–2.8: learning from recorded history without a live environment (CQL, IQL, Decision Transformer) |

## Instances

The [instance catalog](docs/instances.md) suggests which server to start for a particular piece of development. In it
the instances are grouped by topic, and the card of each one names the port, the start command, the contents, the
limits and the family. The catalog is built by `python3 tools/catalog.py`, and the same script checks that ports,
server names and collections are not repeated.

The learning map — which instances each phase of the plans of the three lines (React → NestJS → Next.js, Linux →
Docker → Kubernetes and Astro) needs, and for what there is no documentation yet — is in
[docs/learning-map.md](docs/learning-map.md). It is updated with every new instance.

### ecmascript

The ECMAScript specification: ECMA-262 plus ECMA-402, 404, 414 and the freely available documents that 402 relies on.

- port `8760`; the Claude Code entry is `ecma-spec`, address `http://127.0.0.1:8760/mcp`;
- Qdrant collection `docs-ecmascript`, embedding model `bge-small`;
- the corpus is already in `instances/ecmascript/corpus/` — `refresh` is not needed to start, only to update;
- the key is in `instances/ecmascript/.env`, and the sample `.env.example` is next to it;
- example question for the agent: `./df ecmascript ask "How does Object.prototype.toString build the tag?"` — the
  index is in English, so the question also uses the English terms of the specification, and the answer comes in the
  language of the question;
- more detail, together with the limits of the protection, in
  [instances/ecmascript/README.md](instances/ecmascript/README.md).

### react

The React documentation of all versions: react.dev (19.3, the latest version being 19.3.1), 18.react.dev (18.3.1), the
old documentation of 18.2.0, 17.0.2 and 16.14.0, snapshots of the site repositories on the release day of every
intermediate line (16.1–16.13, 18.0–18.1, 19.0–19.2), the documentation from the React repository for 16.0 and for
every minor line from 0.3 to 15.6, the whole blog, the CHANGELOG by version and the notes of all the GitHub releases.

- port `8761`; the Claude Code entry is `react-docs`, address `http://127.0.0.1:8761/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-react`, embedding model `bge-small`; meaning search is recommended here, because the
  questions are asked in prose;
- every excerpt carries `versions` — all the versions whose documents contain this text word for word — and the search
  accepts a `version` filter ("18", "16.8", "0.14");
- between requests to the sites there is a pause of 5 seconds (`pause_sec` in `config.json`), so a full update of the
  corpus takes hours;
- example question for the agent: `./df react ask "Since which version does React have useId, and is it still
  recommended?"`;
- the corpus has been in the archive since 9 October 2026, as in nextjs: there are no texts in the folder, and the
  server starts from the excerpt cache (`index/`, compressed in git) and Qdrant; before an update the texts are put
  back;
- more detail, including where each version was taken from, in [instances/react/README.md](instances/react/README.md).

### nestjs

The NestJS documentation: the current line 12 from docs.nestjs.com, snapshots of the site repository on the release
day of lines 11, 10, 9, 8, 7 and 6, the chapters of lines 5 and 4 from the time when the site was an Angular
application, and the notes of all the GitHub releases — from 4.6.1 (February 2018) to the current one.

- port `8762`; the Claude Code entry is `nestjs-docs`, address `http://127.0.0.1:8762/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-nestjs`, embedding model `bge-small`;
- every excerpt carries `versions`, and the search accepts a `version` filter ("11", "9");
- lines 5 and 4 have no markdown at all: until April 2018 the site was an Angular application and kept the text of the
  chapters in HTML templates, and the code examples in the component classes next to them. A separate reader,
  `ngpages`, extracts them by reading a template and its class as a pair: 71 documents of the fifth line from the
  commit of the day 5.0.0 was released, and 57 documents of the fourth line from the last commit in which the site
  still showed it. For lines 1–3 there is nothing — the repository has no tags older than `v4.4.0`, and the oldest
  release is `v4.6.1` of 16 February 2018;
- NestJS pages have no YAML header and the title is carried by the first heading, so the domain is read by the
  separate readers `llms-heading` and `ghdocs-heading` — copies of `llms` and `ghdocs`, added on purpose so as not to
  touch the readers that ecmascript and react rely on;
- the document names are mapped to the addresses of the site: in the repository the files are called `sql.md` and
  `unit-testing.md`, while the pages live at the addresses `techniques/database` and `fundamentals/testing`. The table
  is built from the Angular routing modules of the same commit (the `route_map` field), so a full re-download gives
  the same names and nothing has to be renamed;
- example question for the agent: `./df nestjs ask "How are durable providers configured, and since which version?"`;
- at the end of 2026 the site was restructured: `techniques/` was split across `application/`, `data/`, `http/` and
  `reliability/`, and `ai/`, `mcp/`, `migrating/` and `tutorials/` appeared; the chapters with the old addresses
  remain in the corpus;
- the corpus has been in the archive since 9 October 2026, as in react and clerk;
- more detail in [instances/nestjs/README.md](instances/nestjs/README.md).

### astro

The Astro documentation of all lines — a snapshot of every minor line, from 0.23 (February 2022) to the current 7.3 —
plus the release notes, the blog, the case studies, three catalogs (integrations, themes and the site showcase) and
the npm version registry. 22,747 documents, the largest corpus of the factory.

- port `8763`; the Claude Code entry is `astro-docs`, address `http://127.0.0.1:8763/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-astro`, embedding model `bge-small`;
- every excerpt carries `versions`, and the search accepts a `version` filter ("7", "5.13", "1.0");
- the documentation site could not be read: docs.astro.build is built on Starlight, and it does not serve markdown
  twins of its pages — neither `llms.txt` nor the `.md` suffix. That is why both the current line and all the
  snapshots are taken from the documentation repository, from which the site itself is built;
- the chapters are written in `.mdx`, not `.md`, so the domain is read by a separate reader, `ghdocs-mdx` — a copy of
  `ghdocs` that accepts both extensions, strips the MDX import lines and reduces Starlight callouts to a caption;
- the releases are selected by tag: `withastro/astro` is a monorepository, and without `tag_prefix` two thirds of the
  corpus would consist of notes that belong to the integrations and not to Astro;
- there are 77 snapshots, but only 23,141 excerpts in the index — the unchanged text of neighbouring lines merges into
  one excerpt with a list of versions, so the surplus of snapshots costs disk space, not extra rows in the results;
- a GitHub token (`GITHUB_TOKEN` in the instance's `.env`) is needed only for building: without it there are 60
  requests to the API per hour against 5,000. It is read only from the folder of this instance and is sent only to
  `api.github.com`;
- example question for the agent: `./df astro ask "Since which version do content collections use a loader, and what
  changed?"`;
- more detail in [instances/astro/README.md](instances/astro/README.md).

### supabase

The Supabase documentation — how to configure it and how to use it: 678 guides and 218 troubleshooting articles of
supabase.com/docs, a catalog of 79 features, the reference of six client libraries (JavaScript, Dart, Swift, Kotlin,
Python, C#) together with their old major versions, the Server SDK, the CLI, the Management API and the REST API of
the Auth, Storage and Analytics servers, the configuration references — all the keys of `supabase/config.toml` and the
environment variables of the self-hosted Auth, Storage, Realtime, Analytics and Functions — as well as the changelog,
the Supabase Library, the blog and the case studies. 1,717 documents. There are no versions: the platform is updated
continuously and has only one documentation, the current one; the old SDK versions are separate documents marked
legacy.

- port `8764`; the Claude Code entry is `supabase-docs`, address `http://127.0.0.1:8764/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-supabase`, embedding model `bge-small`;
- the `llms.txt` of Supabase names only twenty section pages, so the guides are taken by a new reader, `sitemap-md`:
  the list comes from `sitemap.xml`, and the text is the markdown twin of each page; the reference is taken by
  `mdfile`, one file `llms/<language>.txt` per language;
- the feature catalog is taken by `supabase-features` from the `__NEXT_DATA__` of every `/features/*` page: the stage
  of the feature and whether it exists in self-hosted;
- troubleshooting is taken by `mdlinks` from the list page of 218 articles, because the sitemap names only 51; the old
  SDK versions are taken by `sdk-spec` from the openref YAML specifications; the REST API is taken by `openapi`;
- the configuration references exist only as YAML specifications in the documentation repository, and the
  `config-spec` reader makes a separate excerpt out of every key; for this, PyYAML is installed in the venv of the
  instance — the only dependency that the other instances do not have;
- example question for the agent: `./df supabase ask "How do I set up server-side auth with @supabase/ssr in Astro?"`;
- the corpus has been in the archive since 9 October 2026, as in react and clerk;
- more detail in [instances/supabase/README.md](instances/supabase/README.md).

### react-router

The React Router documentation of all versions — from the repository at each of its 820 tags: all the releases from
0.x (2014) to the current 8.4, every pre-release, beta and release candidate, as well as the nightly and experimental
builds — plus the API reference of api.reactrouter.com for 8.4.0 and 7.18.4, the release notes from CHANGELOG.md, the
changelog of the package and the GitHub releases. 4,115 documents. It is a separate instance, but it is mostly run in
a pair with `react`.

- port `8765`; the Claude Code entry is `react-router-docs`, address `http://127.0.0.1:8765/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-react-router-ctx`, embedding model `bge-small`;
- every excerpt carries `versions`, and the search accepts a `version` filter ("7", "6.4", "0.13", and also
  "experimental" and "nightly" — the number 0.0.0 in the tags of these builds says nothing, so for them the version is
  a label);
- a snapshot per tag would give 88 thousand files, among which there are only 2,855 distinct texts. That is why the
  documentation is taken by a new reader, `ghdocs-history`: a document is a unique pair "path, content", downloaded
  once and with all the versions in which the file had that content. The list of tags is declared in `sources.json` —
  the updater does not ask GitHub which tags exist;
- the API reference is taken by `typedoc` by following links, because the `sitemap.xml` of the site leads to the
  nightly builds; the changelogs with "## v8.4.0" headings are taken by `changelog-v`;
- a GitHub token (`GITHUB_TOKEN` in the instance's `.env`) is needed only for building: the list of 820 tags means 820
  requests to the API;
- example question for the agent: `./df react-router ask "How did route matching change between v5 and v6?"`;
- the corpus has been in the archive since 9 October 2026, as in react and clerk;
- more detail in [instances/react-router/README.md](instances/react-router/README.md).

### clerk

The Clerk documentation (authentication and user management) of three SDK lines: the current Core 3 — from clerk.com,
every page in the variant of every SDK — and the archived Core 2 and Core 1 — from branches of the clerk/clerk-docs
repository, because on the site they are blocked by robots.txt. Plus the references of the Backend, Frontend and
Platform API from OpenAPI, the changelog since 2021 and the blog. 4,121 documents.

- port `8766`; the Claude Code entry is `clerk-docs`, address `http://127.0.0.1:8766/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-clerk`, embedding model `bge-small`;
- the version is the label of a line: the `version` filter accepts `core-3`, `core-2`, `core-1`; the API references,
  the changelog and the blog have no line;
- the archived lines are taken by a new reader, `clerk-mdx`: it expands the `_partials` inserts and the generated
  reference `clerk-typedoc`, and it labels the blocks meant for particular SDKs with a line "SDK: …";
- example question for the agent: `./df clerk ask "How do I protect routes in Core 2 with Next.js?"`;
- the corpus has been in the archive since 9 October 2026, as in nextjs: there are no texts in the folder, and the
  server starts from the excerpt cache (`index/`, compressed in git) and Qdrant; before an update the texts are put
  back;
- more detail in [instances/clerk/README.md](instances/clerk/README.md).

### tanstack-query

The TanStack Query documentation (React Query before v4) of its whole history: 1,313 tags of the TanStack/query
repository from v0.0.3 to the current line 5, together with alpha, beta and rc — every unique text of a file once,
with all the versions in which the file had that text. Plus the API reference of seven frameworks (React, Preact, Vue,
Angular, Solid, Svelte, Lit), the examples at the last tag of every line, the changelogs of 25 packages, the release
notes and four posts of the TanStack blog. 11,669 documents.

- port `8767`; the Claude Code entry is `tanstack-query-docs`, address `http://127.0.0.1:8767/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-tanstack-query`, embedding model `bge-small`;
- the version is the release number: `version: "5"` keeps all of 5.x, and `"4.29"` keeps 4.29.x; for a "how is it now"
  question the prompt says to search with `"5"` and to name the framework, because without this the results are taken
  up by the README editions of 2019–2020;
- a page that exists for several frameworks takes one place in the results, and the reference of other frameworks does
  not get into the results of a query that names its own framework (`variant_pattern`, `variant_strict`);
- the examples are taken by a new reader, `ghexamples`;
- example question for the agent: `./df tanstack-query ask "How do I invalidate queries after a mutation in React?"`;
- the corpus has been in the archive since 9 October 2026, as in react and clerk;
- more detail in [instances/tanstack-query/README.md](instances/tanstack-query/README.md).

### react-hook-form

The React Hook Form documentation of its whole history: the text of the react-hook-form.com site for each of the 1,100
npm versions, from 0.0.12 (March 2019) to the current line 7 and the 8.0 betas — every unique text of a file once,
with all the versions in which the file had that text. The site has no version tags, so for every version the state of
the repository at the moment before the next release of the same line is taken; until 2023 the text was in the code of
React pages (JSX, with the data in TSX) and is read from there. Plus the TypeScript signatures of the public API from
every tag since December 2021, the README of every version, the changelog, the release notes and the Resources section
of the site. 3,464 documents.

- port `8768`; the Claude Code entry is `react-hook-form-docs`, address `http://127.0.0.1:8768/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-react-hook-form`, embedding model `bge-small`;
- the version is the release number: `version: "7"` keeps all of 7.x, and `"8"` keeps the 8.0 betas; for a "how is it
  now" question the prompt says to search with `"7"`;
- the site is taken by a new reader, `ghsite-dated` (the text from JSX/TSX is handled by the helper `_jsx`), the
  README by `npm-readme`, the changelog in the Keep a Changelog format by `changelog-keep`, and Resources by
  `tsx-catalog`;
- example question for the agent: `./df react-hook-form ask "How do I reset a form after submit?"`;
- the corpus has been in the archive since 9 October 2026, as in react and clerk;
- more detail in [instances/react-hook-form/README.md](instances/react-hook-form/README.md).

### zod

The Zod documentation of its whole history: the documentation from the colinhacks/zod repository at each of its 208
tags, from 1.0 (March 2020) to the current line 4 — until 3.25 this is the README and the files next to it, and from
3.25 on it is the zod.dev site in MDX and the v3 documentation — every unique text of a file once, with all the
versions in which the file had that text. Plus the README of every npm version, including alpha, beta and canary (line
2 exists only as pre-releases, and its text is found only here), the release notes and the npm version registry: the
date, the label, the import paths and the dependencies of each of more than a thousand versions. 701 documents.

- port `8770`; the Claude Code entry is `zod-docs`, address `http://127.0.0.1:8770/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-zod`, embedding model `bge-small`;
- the version is the release number: `version: "4"` keeps all of 4.x, including beta and canary; for a "how is it now"
  question the prompt says to search with `"4"`, and to give both answers if the answer differs for 3 and 4;
- the version registry is taken by a new reader, `npm-versions`;
- example question for the agent: `./df zod ask "How do I validate an object with Zod?"`;
- the corpus has been in the archive since 9 October 2026, as in react and clerk;
- more detail in [instances/zod/README.md](instances/zod/README.md).

### zustand

The Zustand documentation of its whole history: the `docs/` folder of the pmndrs/zustand repository at each of its 137
tags, from 4.0 (July 2022) to the current line 5 — the source of the zustand.docs.pmnd.rs site — every unique text of
a file once, with all the versions in which the file had that text. Before 4.0 the README was the documentation, so
the README of each of the 158 npm versions, including alpha, beta and rc, is kept separately; plus the release notes
and the npm version registry. 571 documents.

- port `8771`; the Claude Code entry is `zustand-docs`, address `http://127.0.0.1:8771/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-zustand`, embedding model `bge-small`;
- the version is the release number: `version: "5"` keeps all of 5.x, including alpha, beta and rc; for a "how is it
  now" question the prompt says to search with `"5"`, and to give both answers if the answer differs for 4 and 5;
- there are no new readers: they are the same as in zod;
- example question for the agent: `./df zustand ask "How do I persist a Zustand store to localStorage?"`;
- the corpus has been in the archive since 9 October 2026, as in react and clerk;
- more detail in [instances/zustand/README.md](instances/zustand/README.md).

### typescript

The TypeScript documentation of its whole history: the text of the typescriptlang.org site for every stable npm
release from 1.4.1 (2015) to the current line 7 — until August 2020 from the TypeScript-Handbook repository, after
that from TypeScript-Website (handbook, reference, modules reference, declaration files, release notes, the reference
of tsconfig options) — every unique text of a file once, with all the versions in which the file had that text. Plus
the README of each of the ~3,800 npm versions, including the nightly ones, the release notes, the npm version registry
and the README with `CHANGES.md` of the native port typescript-go. 2,247 documents.

- port `8772`; the Claude Code entry is `typescript-docs`, address `http://127.0.0.1:8772/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-typescript`, embedding model `bge-small`;
- the version is the release number: `version: "5"` keeps all of 5.x, including beta, rc and nightly versions; for a
  "how is it now" question the prompt says to search with `"5"`, and to give the other answer as well if it is
  different for 6 or 7;
- there are no new readers; `ghsite-dated` received the `only` field — snapshots only for stable releases;
- example question for the agent:
  `./df typescript ask "Since which version does TypeScript have the satisfies operator?"`;
- the corpus has been in the archive since 9 October 2026, as in react and clerk;
- more detail in [instances/typescript/README.md](instances/typescript/README.md).

### v8

The site of the V8 engine, v8.dev, through its whole history: the documentation (`docs`), the blog and the
explanations of JavaScript and WebAssembly features (`features`) from the v8/v8.dev repository — a snapshot of the
`main` branch for every V8 version from 7.0 (October 2018) to 15.4, every unique text of a file once, with all the
versions and years in which the file had that text. Next to it are the unofficial notes and code of
`danbev/learning-v8` about the internals of V8, without version labels. 1,026 documents.

- port `8773`; the Claude Code entry is `v8-docs`, address `http://127.0.0.1:8773/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-v8`, embedding model `bge-small`;
- the version is a V8 number (`"12.4"` is the site at the time of V8 12.4, that is, of Chrome 124; `"12"` is all of
  12.x) or a year (`"2019"`); a "V8 release vX.Y" post carries only its own version and year; without `version`, the
  search covers the site as it is now together with its history;
- a new reader, `ghsite-milestones`, takes snapshots of a site that has no tags, following the list of version dates
  in `sources.json`;
- a new reader, `ghcode`, turns one code file of a repository into one document (C++, Torque, Rust, Makefile);
- example question for the agent: `./df v8 ask "How does Maglev differ from TurboFan?"`;
- the corpus has been in the archive since 9 October 2026, as in react and clerk;
- more detail in [instances/v8/README.md](instances/v8/README.md).

### wasm

The WebAssembly specification in all its editions: the Core Specification, the JavaScript Interface and the Web API in
the editions 1.0 (W3C Recommendation, 2019), 2.0 (Candidate Recommendation, 2024), 3.0 (2025) and the current draft —
one document per top-level section, with the section numbers and with the formulas written as a line of text; plus all
the issues of the WebAssembly/spec repository with their comments. 846 documents.

- port `8774`; the Claude Code entry is `wasm-docs`, address `http://127.0.0.1:8774/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-wasm`, embedding model `bge-small`;
- the version is an edition: `"1.0"`, `"2.0"`, `"3"` (3.0 together with the draft), `"3.0.draft"`; the issues have no
  version and are found only without `version`;
- the new readers are `bikeshed` (a Bikeshed page with KaTeX formulas) and `ghissues` (issues with their comments);
- example question for the agent: `./df wasm ask "Since which WebAssembly edition does return_call exist?"`;
- the corpus has been in the archive since 9 October 2026, as in react and clerk;
- more detail in [instances/wasm/README.md](instances/wasm/README.md).

### tailwind

The Tailwind CSS documentation of all versions: the sites of v4.3, v3.4, v2.2 and v1.9 as built HTML — with the class
tables that the sources do not have — v0.7 from a branch of the site repository, the installation guides for every
framework with all their tabs, and the changelog from 0.1.0; plus the npm version registry of `tailwindcss` and of the
22 packages it is used with (plugins, Headless UI, tailwind-merge, daisyUI, Flowbite, shadcn, spartan/ui,
`@astrojs/tailwind`) — the peer dependencies of every version say what is compatible with what — and the README of all
versions of those packages whose README is the documentation. 1,800 documents.

- port `8775`; the Claude Code entry is `tailwind-docs`, address `http://127.0.0.1:8775/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-tailwind`, embedding model `bge-small`;
- the version is a Tailwind line (`"4"`, `"3"`, `"2"`, `"1"`, `"0"`) or an exact release of the changelog; the
  registry documents and the READMEs carry the numbers of their own package;
- the new readers are `html-pages` (the built HTML of the site pages) and `guide-steps` (step-by-step guides from the
  site code, with all their tabs);
- example question for the agent: `./df tailwind ask "How do I install Tailwind CSS with Astro?"`;
- the corpus has been in the archive since 9 October 2026, as in react and clerk;
- more detail in [instances/tailwind/README.md](instances/tailwind/README.md).

### redux

The documentation of Redux and of the libraries around it, in all versions: the documentation folder of Redux, of
Redux Toolkit with RTK Query, of React Redux, Reselect, Immer and redux-saga at every release tag (every unique text
once, with all its versions), the current documentation of Redux DevTools and the archived one of
redux-devtools-extension; plus the GitHub release notes, the README of all versions of the packages (including
redux-thunk and redux-persist) and the npm version registry with peer dependencies — what is compatible with what.
3,368 documents.

- port `8776`; the Claude Code entry is `redux-docs`, address `http://127.0.0.1:8776/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-redux`, embedding model `bge-small`;
- the version is the number of the document's own package (`"2"` is Toolkit 2.x, but also Redux 2.x; the title of a
  document says whose it is); without `version`, the search covers history, migrations and compatibility;
- there are no new readers: `ghdocs-history`, `ghreleases`, `npm-readme`, `npm-versions`;
- example question for the agent: `./df redux ask "How do I migrate from createStore to configureStore?"`;
- the corpus has been in the archive since 9 October 2026, as in react and clerk;
- more detail in [instances/redux/README.md](instances/redux/README.md).

### patterns

Design patterns, refactoring, SOLID and GRASP, in English: refactoring.guru (22 classic patterns, the basics of
refactoring, 23 code smells, 66 techniques with "Before" and "After" code, examples of all the patterns in ten
languages, the main one being TypeScript), patterns.dev (patterns of JS, React, Vue, rendering and performance), the
original articles and the blog of Robert Martin about SOLID, the Liskov & Wing paper of 1994, the Wikipedia articles
about SOLID and GRASP, chapters of the books by Larman and by Martin about GRASP and SOLID (taken once from local
copies) and two whole books from the user's files: "Design Patterns in .NET" by Timur Yaroshenko
(BPB Publications, 2024), with code in C#, and "Clean Code Cookbook" by Maximiliano Contieri (O'Reilly, 2023). 502
documents. **The corpus is local only:** most of the texts are under copyright, so `corpus/` and `raw/` do not get
into git; on a new machine the corpus is built by `refresh` (~20 minutes), the book chapters by the instance's script
`books.py` from the same copies, and the two whole books are read by `refresh` from their files in `raw/local/`.

- port `8777`; the Claude Code entry is `patterns-docs`, address `http://127.0.0.1:8777/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-patterns`, embedding model `bge-small`;
- there are no versions; the language of an example, when it is named in the query ("typescript", "python"), selects
  its own example;
- the new readers are `sitemap-html` (the list of pages comes from sitemap.xml, and the text is the built HTML),
  `html-list` (an explicit list of pages) and `pdf-paper` (a paper as a PDF, including one with a page layout);
- example question for the agent: `./df patterns ask "When should I use Strategy instead of State?"`;
- more detail in [instances/patterns/README.md](instances/patterns/README.md).

### vite

The documentation of Vite and of its official plugins, in all versions: the `docs/` folder of vitejs/vite at every
release tag from 2.0 to 8.x (the guide, all the configuration options, the plugin API, the JavaScript API, the
Environment API, SSR, the migrations between versions, the blog with announcements — every unique text once, with all
its versions); the GitHub release notes of Vite from 2.7, of create-vite and of the plugins for React (Babel, SWC,
Oxc, RSC), Vue, Vue JSX, legacy and basic-ssl; the README of all versions of twelve packages and the npm version
registry with peer dependencies — what is compatible with what. Only the packages of the vitejs organisation, only in
English. 2,821 documents.

- port `8778`; the Claude Code entry is `vite-docs`, address `http://127.0.0.1:8778/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-vite`, embedding model `bge-small`;
- the version is the number of the document's own package (`"8"` is Vite 8.x, but also plugin-legacy 8.x; the title of
  a document says whose it is); without `version`, the search covers history, migrations and compatibility;
- there are no new readers: `ghdocs-history`, `ghreleases-tagged`, `ghreleases`, `npm-readme`, `npm-versions`;
- example question for the agent: `./df vite ask "How do I proxy API requests to the backend in dev?"`;
- the corpus has been in the archive since 9 October 2026, as in react and clerk;
- more detail in [instances/vite/README.md](instances/vite/README.md).

### nextjs

The Next.js documentation of all versions for both routers: the `docs/` and `errors/` folders of vercel/next.js at
4,079 tags — from 5.x (the error explanations) and 9.1.7 (the documentation) to 16.x with canary, beta, rc and
preview; every unique text once, with all its versions, and the pages of the App Router and of the Pages Router as
separate documents with the router named in the title. Next to them are the GitHub release notes with every canary,
the README of the `next` package (for 1.0–9.1 it was the documentation itself) and of the nine packages around it, the
npm version registry of fourteen packages with peer dependencies, the nextjs.org blog with dates, the examples from
the `examples/` folder at 16.3.8 with their code, the Next.js templates from the Vercel gallery and the showcase page.
Only official material, only in English. 16,394 documents.

- port `8779`; the Claude Code entry is `nextjs-docs`, address `http://127.0.0.1:8779/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-nextjs`, embedding model `bge-small`;
- the version is the Next.js number (`"16"` is the 16.x line); canary has one label per cycle (`16.4.0-canary`),
  because the server returns the whole list of an excerpt's versions together with the excerpt; the blog, the
  templates and the showcase have no labels — they are searched for without `version`;
- when no router is named, the answer is for the App Router; the title of a document says whose it is
  ("App Router: …", "Pages Router: …");
- the new readers are `nextdocs-history` (two routers from one file, ordering numbers in the paths, a folder subtree
  once per hash) and `sitemap-md-meta` (pages where the date and the link are in the YAML header);
- example question for the agent: `./df nextjs ask "How do I set the page title in the App Router?"`;
- the corpus is in the archive, as in astro: there are no texts in the folder, and the server starts from the excerpt
  cache (`index/`, compressed in git) and Qdrant; before an update the texts are put back;
- more detail in [instances/nextjs/README.md](instances/nextjs/README.md).

### docker

The Docker documentation from docs.docker.com — what is needed to package and run applications: getting started,
Docker Engine, building and buildx, compose, Docker Hub, security, the guides, the references of the Dockerfile and of
the compose file, and the command line of `docker`, `docker buildx`, `docker compose` and `dockerd`. The site serves
every page as markdown as well, so the corpus is exactly the pages of the site, with no parsing of templates. Next to
them are the release notes of Engine 27–29 and the GitHub releases of moby, compose and buildx. Desktop, AI, Scout and
the other products were not taken. Only in English. 1,264 documents.

- port `8780`; the Claude Code entry is `docker-docs`, address `http://127.0.0.1:8780/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-docker`, embedding model `bge-small`;
- the site documentation exists only in its current version, so it has no version labels; the product versions are in
  the release notes (`"29"` is Engine 29.x);
- there are no new readers: `sitemap-md-meta`, `changelog`, `ghreleases-tagged`, `ghreleases`;
- example question for the agent: `./df docker ask "How do I build an image for both amd64 and arm64?"`;
- the learning plan, the second in the line Linux → Docker → Kubernetes, is
  [instances/docker/LEARNING.md](instances/docker/LEARNING.md);
- the corpus has been in the archive since 9 October 2026, as in react and clerk;
- more detail in [instances/docker/README.md](instances/docker/README.md).

### kubernetes

The Kubernetes documentation of all versions, 1.0–1.37, a page at every branch of the site, with the examples, the
generated references of the API and of kubectl, the changelog of every patch and the release schedule. Next to it are
the tools with which a cluster is started and maintained in the learning plans, also in all their versions: k3s, k3d,
Gateway API, Traefik, cert-manager, Helm, Kustomize, the kubectl book, metrics-server, SOPS (and the old guide
1.13–3.13), age, Let's Encrypt. And the curricula of the CNCF exams (CKA, CKAD, CKS and others) from the
cncf/curriculum repository. Only in English. 45,056 documents, 143,839 excerpts.

- port `8781`; the Claude Code entry is `kubernetes-docs`, address `http://127.0.0.1:8781/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-kubernetes`, embedding model `bge-small`;
- the version is the number of the document's own tool (`"1.36"` is Kubernetes 1.36, but also cert-manager or Gateway
  API 1.x; the title of a document says whose it is); k3s, the kubectl book, SOPS and Let's Encrypt have no labels;
- the new readers are `k8s-docs`, `k8s-changelog`, `k8s-releases` (the Kubernetes site of three eras — markdown,
  Jekyll, Hugo), `site-history` (Hugo, MkDocs and Docusaurus sites, markdown and reStructuredText, by tag) and
  `cncf-curriculum` (the PDFs of the exam curricula: columns, scattered letters, OCR for pages without text);
- example question for the agent:
  `./df kubernetes ask "How do I upgrade a kubeadm cluster to the next minor version?"`;
- the corpus has been in the archive from the very start: there are no texts in the folder, and the server starts from
  the excerpt cache (`index/`, compressed in git) and Qdrant;
- the learning plan, the third in the line Linux → Docker → Kubernetes, with the mandatory CKAD and CKA, is
  [instances/kubernetes/LEARNING.md](instances/kubernetes/LEARNING.md);
- more detail in [instances/kubernetes/README.md](instances/kubernetes/README.md).

### linux

The documentation that a Linux administrator works from — the first step of the line "Linux → Docker → Kubernetes" and
preparation for the LFCS exam: the man pages of Ubuntu 26.04, 24.04 and 22.04 (554 commands and configuration files,
with the package), the man-pages project 2.00–6.19 (system calls, files, kernel overviews), the kernel admin-guide
5.10–7.2, systemd 183–262 (documentation and man pages), the GNU manuals of bash, coreutils, grep, sed, findutils and
tar in all their releases, the vim help 7.0–9.2, the Debian Administrator's Handbook for Debian 6–13, the
documentation of Ubuntu Server and Rocky Linux and the page of the LFCS exam. Only in English. 31,534 documents,
134,661 excerpts.

- port `8782`; the Claude Code entry is `linux-docs`, address `http://127.0.0.1:8782/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-linux`, embedding model `bge-small`;
- the version is the number of the document's own project (`"24.04"` is Ubuntu, `"262"` is systemd, `"6.12"` is the
  kernel and man-pages; the title of a document says whose it is); Ubuntu Server, Rocky Linux and the LFCS page have
  no labels;
- the new readers are `ubuntu-man`, `man-pages` (groff → markdown), `gnu-info`, `docbook-gh` and `docbook-gitlab`,
  `vim-help`;
- example question for the agent: `./df linux ask "How do I extend an LVM logical volume and its file system?"`;
- the corpus has been in the archive from the very start, as in kubernetes: there are no texts in the folder, and the
  server starts from the excerpt cache (`index/`, compressed in git) and Qdrant;
- the learning plan, the first in the line Linux → Docker → Kubernetes (LFCS is optional), is
  [instances/linux/LEARNING.md](instances/linux/LEARNING.md);
- more detail in [instances/linux/README.md](instances/linux/README.md).

### vitest

The documentation of the Vitest testing framework in all versions from 0.1 to 5.x, together with beta and rc: the
guide, the configuration options, the test API, `expect` and `vi`, the browser mode with its providers, coverage,
snapshots, projects, the migrations from earlier versions and from Jest; the rules of `@vitest/eslint-plugin` at every
tag; the README of every version of fourteen packages (`vitest`, `@vitest/ui`, `@vitest/browser` and the providers,
`coverage-v8`, `coverage-istanbul`, `web-worker`, vite-node up to 3.x and others), the release notes and the npm
registry of twenty-one packages. Only in English. 3,915 documents, 11,013 excerpts.

- port `8783`; the Claude Code entry is `vitest-docs`, address `http://127.0.0.1:8783/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-vitest`, embedding model `bge-small`;
- the version is the number of the document's own package (`"4"` is Vitest 4.x and the `@vitest/*` packages 4.x;
  eslint-plugin and vite-node have numbers of their own); when no version is named, the answer is for Vitest 5, the
  most popular line by npm downloads;
- there are no new readers;
- example question for the agent: `./df vitest ask "How do I mock a module with vi.mock and keep some real exports?"`;
- the corpus has been in the archive from the very start, as in kubernetes and linux;
- it is studied in the React, NestJS and Next.js plans — see the learning map above;
- more detail in [instances/vitest/README.md](instances/vitest/README.md).

### mdn

The documentation of the web platform itself — MDN Web Docs, in English, twenty sections of developer.mozilla.org: Web
API, JavaScript, CSS, HTML, HTTP, accessibility, the Learn web development course, the glossary, performance,
security, privacy, PWA, media, URI, SVG, WebAssembly, WebDriver, XML, MathML and games. Every page comes with its
specifications section and its Baseline summary (browser support, dates and first versions). A separate source is the
browser compatibility table browser-compat-data (the npm package `@mdn/browser-compat-data`, the latest stable release
of every major line 2–8): it gives the first version of every browser, of Node.js, of Deno and of Bun for every
feature of the platform. 76,853 documents, 179,893 excerpts.

- port `8784`; the Claude Code entry is `mdn-docs`, address `http://127.0.0.1:8784/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-mdn`, embedding model `bge-small`;
- the pages have no versions: MDN is one continuously updated text, and browser support is described by the Baseline
  summary; only the browser-compat-data documents have versions (lines 2–8, the current one is 8), and the `version`
  filter applies only to them;
- readers: `mdn-json` (the sitemap plus the `index.json` of every page) and `npm-bcd` (the tarball of the
  browser-compat-data package);
- example question for the agent: `./df mdn ask "How do I cancel a fetch request with AbortController?"`;
- the corpus has been in the archive from the very start, as in kubernetes, linux and vitest;
- this instance is the source for the "Base" phases of all three plans of the full-stack line — see the learning map
  above;
- more detail in [instances/mdn/README.md](instances/mdn/README.md).

### webstandards

The texts of the web standards themselves, in English: WHATWG (HTML, DOM, Fetch, URL, Streams, WebSockets and eleven
more), W3C (CSP 3, Fetch Metadata, Referrer Policy, Permissions Policy, Secure Contexts, Mixed Content, Service
Workers, Manifest, Push API, WAI-ARIA 1.2, ARIA in HTML, WCAG 2.2 with Understanding, Techniques and APG), the RFCs
and drafts of the IETF (HTTP, caching, cookies, WebSocket, 429, HSTS, Problem Details, JWT, OAuth 2.0, PKCE, Argon2),
OpenID Connect, OpenAPI 3.1.1, JSON Schema 2020-12 and ERC-20, ERC-721, ERC-4361. 1,175 documents, 15,161 excerpts.

- port `8785`; the Claude Code entry is `webstandards-docs`, address `http://127.0.0.1:8785/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-webstandards`, embedding model `bge-small`;
- there are no versions: every standard is present in one edition; RFC 6265bis and JSON Schema 2020-12 are drafts, and
  the answer says so;
- the new readers are `spec-html` (Bikeshed and ReSpec), `whatwg-html` (the HTML standard page by page), `ietf-text`
  (RFCs, drafts, OpenID) and `erc-md`; the steps of the algorithms are numbered as in the text of the standard;
- example question for the agent: `./df webstandards ask "When does the browser send a CORS preflight request?"`;
- the corpus has been in the archive from the very start, as in kubernetes, linux, vitest and mdn;
- for questions of the kind "how is this carried out according to the standard", this instance is what `ecmascript` is
  for the language; browser support is in `mdn`;
- more detail in [instances/webstandards/README.md](instances/webstandards/README.md).

### testing-library

The Testing Library family, in English: the whole testing-library.com site with all the wrappers (React, React Native,
Vue, Angular, Svelte, Preact, Solid, Qwik, Marko, Cypress, Puppeteer, Nightwatch, TestCafe, WebdriverIO) — the current
site and four snapshots from 2020–2024 for old code; the rules of eslint-plugin-testing-library and
eslint-plugin-jest-dom at every major; the documentation of the deprecated `@testing-library/react-hooks`; and, for
the packages of the React line, the README of every version and of the main branch, the release notes and the npm
registry. 2,320 documents, 6,105 excerpts.

- port `8786`; the Claude Code entry is `testing-library-docs`, address `http://127.0.0.1:8786/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-testing-library`, embedding model `bge-small`;
- the instance is a general one: for another framework, the packages of that framework are downloaded into this same
  instance, not into a new one; the prompts say that the query must name the wrapper ("React Testing Library …"), and
  the default is React;
- there is no version filter: the header of every excerpt states the version (`current`, the month of the snapshot,
  the version number, `main`);
- the reader `ghdocs-history` has a new field, `title_prefix`: wrapper pages with identical titles ("API", "Setup")
  get the name of the wrapper;
- example question for the agent:
  `./df testing-library ask "How do I test a custom hook with React Testing Library?"`;
- the corpus has been in the archive from the very start, as in kubernetes, linux, vitest, mdn and webstandards;
- more detail in [instances/testing-library/README.md](instances/testing-library/README.md).

### msw

Mock Service Worker, in English: the mswjs.io site for MSW 3, 2 and 1 (HTTP, GraphQL, WebSocket, SSE, API, guides,
recipes, integrations, migrations, ecosystem, blog), the recorded decisions of the team, and, for `msw`,
`@mswjs/interceptors`, `@msw/data`, `@msw/source` and `@msw/serve` (with their old `@mswjs/*` names), the README of
every version, the release notes and the npm registry. 1,066 documents, 3,568 excerpts.

- port `8787`; the Claude Code entry is `msw-docs`, address `http://127.0.0.1:8787/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-msw`, embedding model `bge-small`;
- versions: the label of a site page is the MSW major (`3`, `2`, `1`), and the `version` filter keeps them apart; when
  no version is named, the answer is for MSW 2, the most popular line;
- there are no new readers; the three versions of the site are three `ghdocs-history` sources with the `title_prefix`
  field;
- example question for the agent: `./df msw ask "How do I override a request handler in a single test?"`;
- the corpus has been in the archive from the very start, as in testing-library;
- more detail in [instances/msw/README.md](instances/msw/README.md).

### playwright

Playwright, in English: the `docs/` folder of the microsoft/playwright repository at the last tag of every minor line
from 0.10 to 1.64 (guides, Playwright Test, the API reference class by class with the version in which each member
appeared, the JS release notes), the playwright.dev site for Node.js (the current release, JS/TS only), Playwright MCP
and Playwright CLI for agents, and, for `playwright`, `@playwright/mcp` and `@playwright/cli`, the README of every
stable version, the release notes and the npm registry (plus the registry of `@playwright/test`). Playwright for .NET:
the playwright.dev site for .NET at every minor version 1.12–1.64 (C# only; the NUnit, MSTest and xUnit tabs are
labelled), seven NuGet packages `Microsoft.Playwright*` and the release notes of microsoft/playwright-dotnet. 6,577
documents, 34,200 excerpts.

- port `8788`; the Claude Code entry is `playwright-docs`, address `http://127.0.0.1:8788/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-playwright`, embedding model `bge-small`;
- versions: the label is the minor line (`1.63`), and the `version` filter also works by minor
  (`version_line_depth: 2`); when no version is named, the answer is for 1.63, the most popular line;
- the pages of `docs/` that are only for Python, Java and C# were not taken; in the shared pages the examples for
  those languages remain, and the prompt says to answer in the JS/TS form and, for questions about .NET, to search the
  site for .NET;
- the reader `ghdocs-history` has new fields: `docusaurus_tabs` (a label for every Docusaurus tab) and `{version}` in
  `folders` (at every tag only the folder of that tag's version is read: the old `version-1.X` folders of the site for
  .NET); the vectors are computed on the GPU;
- the reader `npm-versions` has a new field, `skip_versions`: it filters out the daily alpha builds, which otherwise
  made the excerpt cache ten times larger;
- example question for the agent: `./df playwright ask "How do I reuse authentication state between tests?"`;
- the corpus has been in the archive from the very start, as in testing-library and msw;
- more detail in [instances/playwright/README.md](instances/playwright/README.md).

### eslint

ESLint, in English: the `docs/` folder of the eslint/eslint repository at the last tag of every minor line of 8, 9 and
10 and of every older major 0–7 (usage and configuration, the reference of every rule, extending, integration,
migration guides), the eslint.org blog, the README of every stable version, the release notes and the npm registry of
`eslint` and `@eslint/js`; next to them are the README and CHANGELOG of `eslint-plugin-react-hooks`, while
typescript-eslint, `eslint-plugin-react` and `eslint-plugin-jsx-a11y` are taken at the last tag of every major, with
their releases and registry. 9,149 documents, 28,715 excerpts.

- port `8789`; the Claude Code entry is `eslint-docs`, address `http://127.0.0.1:8789/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-eslint`, embedding model `bge-small`;
- versions: the label is the minor line (`9.39`), and the `version` filter also works by minor
  (`version_line_depth: 2`); when no version is named, the answer is for ESLint 9, the most popular line; the plugins
  have their own numbers, and the title of a document says whose it is;
- identical rule names of the core and of typescript-eslint are kept apart by `title_prefix` ("@typescript-eslint:
  no-unused-vars");
- the React repository moved to `react/react`: the `eslint-plugin-react-hooks` source already reads the new name;
- example question for the agent: `./df eslint ask "How do I migrate from .eslintrc to eslint.config.js?"`;
- the corpus has been in the archive from the very start, as in playwright;
- more detail in [instances/eslint/README.md](instances/eslint/README.md).

### frontend-architecture

Frontend architecture, in English: the Feature-Sliced Design documentation (the fsd.how site) with its CHANGELOG, the
feature-sliced.design blog, the Steiger linter with the rules of the FSD plugin, Bulletproof React, Flux, the book
Atomic Design, micro-frontends.org and the primary sources of the architectural styles — GUI Architectures, layers,
micro frontends and DDD by Martin Fowler, Hexagonal Architecture by Alistair Cockburn, The Clean Architecture and
Screaming Architecture by Robert Martin, The Onion Architecture by Jeffrey Palermo, The Software Architecture
Chronicles by Herberto Graça, Clean Architecture on Frontend by Alexander Bespoyasov, Vertical Slice Architecture by
Jimmy Bogard, Islands Architecture by Jason Miller. 223 documents, 4,687 excerpts.

- port `8790`; the Claude Code entry is `frontend-architecture-docs`, address `http://127.0.0.1:8790/mcp`; the tools
  are `search_docs` and `read_section`;
- Qdrant collection `docs-frontend-architecture`, embedding model `bge-small`; there are no versions;
- the corpus and the index exist only locally, as in `patterns`: the articles and the book have no free licence, and
  `refresh` recreates them in a few minutes;
- the prompt says to compare the approaches by the criteria of the sources and to name the author of every argument;
  the FSD blog is the view of the authors of one methodology;
- example question for the agent:
  `./df frontend-architecture ask "Should I use Feature-Sliced Design or Clean Architecture for a React app?"`;
- more detail in [instances/frontend-architecture/README.md](instances/frontend-architecture/README.md).

### express

Express, in English: the expressjs.com site for 5.x and 4.x (getting started, guides, the API reference), the API
reference of 3.x, the documentation of 2.x from the last commit of the old site, the shared pages (best practices for
security and performance, migrations to 4 and 5, the official middleware), the blog, the changelog `History.md`, the
README of every stable version, the release notes and the npm registry. Next to them are the README of every stable
version and the changelogs of fifteen official middleware, of `router`, `path-to-regexp`, `helmet` and
`express-rate-limit`, and the documentation of express-rate-limit. Express up to 5.3.0 and 4.22.3. 866 documents,
5,035 excerpts.

- port `8791`; the Claude Code entry is `express-docs`, address `http://127.0.0.1:8791/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-express`, embedding model `bge-small`;
- versions: the label is the major (`5`, `4`, `3`, `2`), the shared pages carry `site`, and the README of a package
  carries the version of the package itself; when no version is named, the answer is for 5 and 4 together, for 5
  first: it accounts for 62% of the downloads;
- example question for the agent: `./df express ask "How do I handle async errors in Express 5?"`;
- the corpus has been in the archive from the very start, as in eslint;
- more detail in [instances/express/README.md](instances/express/README.md).

### postgresql

The PostgreSQL documentation, in English, from the source files in `doc/src/sgml` of the postgres/postgres
repository — the branch of every major from 9.0 to 19: the guide, the reference of SQL commands and programs, the
`contrib` extensions, the release notes. The source files are DocBook (SGML up to 10, XML from 11), and the new reader
`pg-sgml` reads them; a file that did not change between branches is one document with all its versions. 3,620
documents, 30,609 excerpts.

- port `8792`; the Claude Code entry is `postgresql-docs`, address `http://127.0.0.1:8792/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-postgresql`, embedding model `bge-small`;
- versions: the label is the major (`18`, `17` … `10`), and before 10 it has two numbers (`9.6` … `9.0`); the first
  line of the answer names the version, and when none is named, 18 is taken — and the answer says plainly that this is
  the default;
- the links in the answers lead to the pages of www.postgresql.org/docs for the required version: the site is built
  from the same source files and is not read, and the address is derived from the identifier of the page;
- example question for the agent: `./df postgresql ask "How do I create an index without blocking writes?"`;
- the corpus has been in the archive from the very start, as in eslint;
- more detail in [instances/postgresql/README.md](instances/postgresql/README.md).

### redis

The documentation of Redis — an in-memory data structure server — in English, for every minor line 1.3–8.10 as it
stood on the day the next line came out: the redis.io site (commands, data types, persistence to disk, replication,
Sentinel, Cluster, ACL, Lua and Functions, streams; from 7.4 also the Enterprise, Cloud, RedisInsight and RDI
sections), `redis.conf`, `sentinel.conf` and the notes of all 269 stable releases, the code of `src/` and the tests of
the first and the last release of every line, the GitHub Releases notes. All the readers already existed. 19,678
documents, 97,242 excerpts.

- port `8845`; the Claude Code entry is `redis-docs`, address `http://127.0.0.1:8845/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-redis`, embedding model `bge-small`;
- the version is a Redis line: `version: "7.2"` keeps the 7.2 site and all the 7.2.x of the code and of the
  configuration files, `"7"` keeps all 7.x; when no version is named, the answer is for the latest release (8.10);
- example question for the agent:
  `./df redis ask "How does XADD trim a stream with MAXLEN and what does the ~ modifier do?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/redis/README.md](instances/redis/README.md).

### ioredis

The documentation of ioredis — a full-featured Redis client for Node.js — in English, for every stable release
1.0.0–6.0.0: the README (standalone, Sentinel and Cluster connections, options, events, pipelines and auto-pipelining,
transactions, pub/sub, streams, Lua through `defineCommand`, TLS), the reference `API.md` (2–4), the changelog, the
examples, the code of `lib/` with JSDoc (the reference for 5.x–6.x), the tests of the last release of each of the 70
minor lines, the GitHub Releases notes, `@ioredis/commands` and the community types `@types/ioredis`. All the readers
already existed. 2,309 documents, 7,764 excerpts.

- port `8846`; the Claude Code entry is `ioredis-docs`, address `http://127.0.0.1:8846/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-ioredis`, embedding model `bge-small`;
- the version is an ioredis release: `version: "5"` keeps all 5.x, `"4.28"` keeps 4.28.x; when no version is named,
  the answer is for 6.0.0;
- example question for the agent: `./df ioredis ask "How does retryStrategy work and how do I stop reconnecting?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/ioredis/README.md](instances/ioredis/README.md).

### node-redis

The documentation of node-redis — the official Redis client for Node.js (the `redis` package with `@redis/client`,
`json`, `search`, `time-series`, `bloom`, `entraid`) — in English, for every stable release 0.3.5–6.3.0: the README
(in 0.x–3.x it is the whole reference), the guides of `docs/` (client configuration, cluster, Sentinel, pub/sub,
transactions, pool, SCAN iterators, programmability, RESP, the migrations v3 → v4 → v5 → v6), the changelog, the
examples and doctests, the code of the client and of the modules with types (the reference for 4.x–6.x), the tests of
the last release of each of the 41 minor lines, the GitHub Releases notes, the README of the packages from npm and the
community types `@types/redis`. All the readers already existed. 6,089 documents, 17,699 excerpts.

- port `8847`; the Claude Code entry is `node-redis-docs`, address `http://127.0.0.1:8847/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-node-redis`, embedding model `bge-small`;
- the version is a release of the `redis` package: `version: "4"` keeps all 4.x, `"5.1"` keeps 5.1.x; when no version
  is named, the answer is for 6.3.0;
- example question for the agent: `./df node-redis ask "How do I configure reconnectStrategy in createClient?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/node-redis/README.md](instances/node-redis/README.md).

### bullmq

The documentation of BullMQ — job queues on top of Redis for Node.js — in English, for every stable release
1.0.0–6.3.15: the docs.bullmq.io site (the guide, patterns, BullMQ Pro, the Bull section, the ports, the changelogs of
all majors), the README, the code of `src/` with the Lua scripts of the queue (from 6.x also the SQL of the Postgres
backend), the tests of the last release of every minor line, the GitHub Releases notes, the code of the Python,
Elixir, Rust, PHP and .NET ports. Next to it are the predecessor Bull 0.1.6–4.16.5 (README, REFERENCE, PATTERNS,
MIGRATION, code, tests, releases, `@types/bull`), the Bull Board dashboard 0.0.6–9.10.4 (the site, the README of the
packages, the code of all the packages with the React interface, examples, releases), the Arena dashboard 1.0–4.10 and
the modules `@nestjs/bull` and `@nestjs/bullmq` 0.0.1–12.0.0. All the readers already existed. 13,882 documents,
35,922 excerpts.

- port `8848`; the Claude Code entry is `bullmq-docs`, address `http://127.0.0.1:8848/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-bullmq`, embedding model `bge-small`;
- every product has its own version: a BullMQ document carries BullMQ releases (`version: "5"` keeps all 5.x, `"5.34"`
  keeps 5.34.x), a Bull document carries Bull releases, and a Bull Board document carries its own; when no version is
  named, the answer is for the latest BullMQ;
- example question for the agent: `./df bullmq ask "How does backoff work when a job fails?"`;
- the corpus and the raw store have been in the archive from the very start;
- member of the Redis family (section "Instance families"): start it together with `redis`, `ioredis`, `node-redis`
  and `upstash`;
- more detail in [instances/bullmq/README.md](instances/bullmq/README.md).

### upstash

The documentation of the Upstash platform — serverless data with pay-per-request pricing — in English: the
upstash.com/docs site (Upstash Redis with a reference of 334 commands and the pages of the TypeScript, Python and
ratelimit SDKs, QStash, Workflow, Vector, Search, Realtime, Blob, Box, DevOps, Developer API; the Kafka section from
the history of the documentation repository), the blog of 2021–2026 and the glossary, and, for every stable release of
every SDK and tool (`@upstash/redis` 0.1–1.39, `ratelimit`, `qstash`, `vector`, `workflow`, `search`, `realtime`,
`lock`, `queue`, `query`, `semantic-cache`, `blob`, `cli`, the MCP servers, the discontinued `kafka`, the Box,
AgentKit and Context7 monorepos, the Python, Go and PHP clients, the Terraform and Pulumi providers), the README, the
changelogs, the code, the tests and the GitHub Releases notes; the version tables and README of 66 `@upstash` packages
from npm, 8 PyPI projects, examples, skills. Three readers gained the field `version_prefix`, and one gained
`name_prefix`. 14,432 documents, 53,287 excerpts.

- port `8849`; the Claude Code entry is `upstash-docs`, address `http://127.0.0.1:8849/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-upstash`, embedding model `bge-small`;
- the version includes the package name, because there are dozens of numbering schemes: `version: "redis-1.39"` keeps
  1.39.x of the `@upstash/redis` client, `"qstash-2"` keeps all 2.x, and `"upstash-redis-1"` keeps the Python client;
  the site pages, the blog and the examples carry no versions;
- example question for the agent: `./df upstash ask "How does auto-pipelining work in @upstash/redis?"`;
- the corpus and the raw store have been in the archive from the very start;
- member of the Redis family (section "Instance families"): start it together with `redis`, `ioredis`, `node-redis`
  and `bullmq`;
- more detail in [instances/upstash/README.md](instances/upstash/README.md).

### socketio

Socket.IO, in English: the socket.io site for 4.x, 3.x and 2.x (the documentation, the tutorial, the API and the
options of the server and of the client), the Get started and How-to guides, the change pages and the blog; the
changelogs and README of the packages of the socketio/socket.io monorepo, the specifications of the Engine.IO and
Socket.IO protocols, the README of the examples (clusters, NestJS, Next.js, Passport); the Redis, Redis Streams,
Postgres and MongoDB adapters and the Admin UI; the README of every stable version of `socket.io` and
`socket.io-client`, the release notes and the npm registry. 553 documents, 3,781 excerpts.

- port `8793`; the Claude Code entry is `socketio-docs`, address `http://127.0.0.1:8793/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-socketio`, embedding model `bge-small`;
- versions: the label is the major (`4`, `3`, `2`), the change pages and the changelogs carry `changelog`, the blog
  carries `blog`, the protocols carry `protocol`, and the README of a package carries the version of the package
  itself; when no version is named, the answer is for 4 (92% of the downloads), and 3 and 2 are mentioned only when
  the user has named them;
- example question for the agent: `./df socketio ask "How do I authenticate a socket with a JWT?"`;
- the corpus has been in the archive from the very start, as in express;
- more detail in [instances/socketio/README.md](instances/socketio/README.md).

### github-actions

GitHub Actions, in English: the Actions, Pages and Packages (with Container registry) sections of GitHub Docs, the
Dependabot pages about updating actions and the prices of minutes — with the Liquid template parsed by the new reader
`github-docs`; the README of every major and the release notes of 21 official actions (`checkout`, `setup-*`, `cache`,
artifacts, `github-script`, the Pages actions, `pnpm`, the Docker actions) and the releases of the runner. 1,538
documents, 8,362 excerpts.

- port `8794`; the Claude Code entry is `github-actions-docs`, address `http://127.0.0.1:8794/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-github-actions`, embedding model `bge-small`;
- versions: the GitHub Docs pages carry `docs` (the current github.com), the README of an action carries the number of
  its major, and the releases carry the exact version of the action or of the runner; when no major is named, the
  answer is for the latest README of the action;
- example question for the agent: `./df github-actions ask "How do I cache npm dependencies in a workflow?"`;
- the corpus has been in the archive from the very start, as in express;
- more detail in [instances/github-actions/README.md](instances/github-actions/README.md).

### owasp

The security of web applications and APIs according to the OWASP documentation, in English: all the cheat sheets of
the Cheat Sheet Series with their indexes and drafts (React Security), the Top 10 in its editions of 2025, 2021, 2017
and 2013 (the last one comes from a PDF, the reader `pdf-paper` with the field `page_titles`), the API Security Top 10
2023 and 2019, ASVS 5.0 and 4.0.3, Proactive Controls 2024 and 2018 with the archived pages of 2016 and 2014. The
links lead to the OWASP sites (the field `site` of the reader `ghdocs-history`). 336 documents, 5,244 excerpts.

- port `8795`; the Claude Code entry is `owasp-docs`, address `http://127.0.0.1:8795/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-owasp`, embedding model `bge-small`;
- versions: the cheat sheets carry `current`, the drafts carry `draft`, and the rest carry the year or the number of
  the edition (`2025`, `2023`, `5.0`, `4.0.3`); when no edition is named, the answer follows the latest one, and the
  number of an ASVS requirement is given only together with the version;
- example question for the agent: `./df owasp ask "How should I store passwords?"`;
- the corpus has been in the archive from the very start, as in express;
- more detail in [instances/owasp/README.md](instances/owasp/README.md).

### nodejs

Node.js and npm, in English: the Node.js API reference of all majors 10–26 with the history of every function (the
`<!-- YAML -->` blocks become the text "Added in / History", the field `yaml_history` of the reader `ghdocs-history`),
the schedule of the lines (Current, Active LTS, Maintenance, End-of-life) and the contents of every release with the
versions of npm, V8, libuv and OpenSSL (the reader `node-releases`), the Notable Changes of every version (the reader
`changelog-node`), the nodejs.org pages about the end of support and about security, doc/contributing, undici 5–8, the
nodejs.org/learn guides, the npm CLI 12–6, the npm changelogs 6–12 and the docs.npmjs.com guides. 2,811 documents,
31,027 excerpts (the npm pages of different versions are merged, the field `slug_rewrite`).

- port `8796`; the Claude Code entry is `nodejs-docs`, address `http://127.0.0.1:8796/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-nodejs`, embedding model `bge-small`;
- versions: the reference carries the Node major (`24`, `12`), the Node changelog carries the full version
  (`26.15.1`), the npm CLI carries `npm-11`, `npm-6`, undici carries `undici-8`, the nodejs.org guides carry `learn`,
  and the npm guides carry `docs`; when no version is named, the answer is for the Active LTS line according to the
  schedule and for npm 11;
- example question for the agent: `./df nodejs ask "Is Node.js 20 still supported and when did it end?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/nodejs/README.md](instances/nodejs/README.md).

### libuv

The documentation of libuv — the C library beneath the Node.js event loop — in English, for all stable versions: the
Sphinx documentation of every tag v0.10.2–v1.53.0 (the loop, handles, requests, streams, the file system, the thread
pool, processes, networking), the README, the supported platforms, the security policy and the ChangeLog of every
release. There is a new reader, `changelog-libuv` (the module `changeloguv`), and the Sphinx parser gained the API
description directives `c:function` and `c:type` and the version markers. 594 documents, 1,322 excerpts.

- port `8838`; the Claude Code entry is `libuv-docs`, address `http://127.0.0.1:8838/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-libuv`, embedding model `bge-small`;
- the version is a libuv line: `version: "1"` keeps all 1.x, `"1.50"` keeps 1.50.x; when no version is named, the
  answer is for the last 1.x;
- example question for the agent: `./df libuv ask "What runs on the libuv thread pool and how do I change its size?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/libuv/README.md](instances/libuv/README.md).

### fastify

The documentation of Fastify — a fast web framework for Node.js — in English, for all stable releases 1.0.0–5.12.7:
the reference and the guides (fastify.dev is built from them), the code of the core, the tests, the examples, the
release notes, and also the README and the TypeScript types of about 160 packages of the ecosystem: the official
`@fastify/*` plugins, the components of the core (`fastify-plugin`, `avvio`, `find-my-way`, `light-my-request`,
`fast-json-stringify`) and the old `fastify-*` plugins. All the readers already existed. 9,214 documents, 20,103
excerpts.

- port `8844`; the Claude Code entry is `fastify-docs`, address `http://127.0.0.1:8844/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-fastify`, embedding model `bge-small`;
- the version is a release of Fastify or of a plugin: `version: "4"` keeps all 4.x; when no version is named, the
  answer is for Fastify 5;
- example question for the agent:
  `./df fastify ask "How do I validate a request body with a JSON schema in Fastify?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/fastify/README.md](instances/fastify/README.md).

### nghttp2

The documentation of nghttp2 — the implementation of HTTP/2 and HPACK in C beneath `http2` of Node.js — in English,
for all releases 0.1.0–1.70.0: the programmer's guide, the tutorials, the pages of the utilities `nghttp`, `nghttpd`,
`nghttpx` and `h2load`, the public header with Doxygen comments, the source code of the library and of the utilities,
the tests, the examples and the release notes (CVE). All the readers already existed. 6,337 documents, 8,619 excerpts.

- port `8843`; the Claude Code entry is `nghttp2-docs`, address `http://127.0.0.1:8843/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-nghttp2`, embedding model `bge-small`;
- the version is an nghttp2 release: `version: "1.60"` keeps all 1.60.x, `"1"` keeps all 1.x; when no version is
  named, the answer is for the latest one;
- example question for the agent:
  `./df nghttp2 ask "Which nghttp2 release fixed the HTTP/2 rapid reset vulnerability?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/nghttp2/README.md](instances/nghttp2/README.md).

### llhttp

The documentation of llhttp — the HTTP/1.x parser beneath the `http` module of Node.js — in English, for all releases
1.0.1–9.4.3: the README, the generated public header, the generator in TypeScript and the state machine in C, the
tests (raw messages with the expected events), the release notes. All the readers already existed — no new code was
needed. 777 documents, 1,529 excerpts.

- port `8842`; the Claude Code entry is `llhttp-docs`, address `http://127.0.0.1:8842/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-llhttp`, embedding model `bge-small`;
- the version is an llhttp release: `version: "9"` keeps all 9.x; when no version is named, the answer is for the
  latest one;
- example question for the agent: `./df llhttp ask "Which lenient flags relax header parsing in llhttp?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/llhttp/README.md](instances/llhttp/README.md).

### cares

The documentation of c-ares — the asynchronous DNS resolver in C beneath `dns` of Node.js — in English, for all
releases 1.1.0–1.34.8: the man pages of every function, the public and internal headers, the README and the guides,
the release notes (changes, vulnerabilities), the old log `CHANGES.0`, the source code and the tests. There is a new
reader, `ghdocs-history-roff` (man pages in roff from many tags of the repository). 3,170 documents, 3,464 excerpts.

- port `8841`; the Claude Code entry is `cares-docs`, address `http://127.0.0.1:8841/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-cares`, embedding model `bge-small`;
- the version is a c-ares release: `version: "1.34"` keeps all 1.34.x; when no version is named, the answer is for the
  latest one;
- example question for the agent: `./df cares ask "How do I set DNS servers and a timeout with ares_init_options?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/cares/README.md](instances/cares/README.md).

### icu

The documentation of ICU — the Unicode library beneath `Intl` of Node.js — in English: the user guide (from before it
was moved into the repository, and 65.1–78.3), the C/C++ API reference from the Doxygen comments of the public and
internal headers of ICU4C for every release 1.4.0–78.3, and the design documents. New here are the reader
`gh-legacy-docs` (OpenOffice `.sxw` files and HTML from `icu-docs`) and the `outline` mode for C/C++ headers in
`ghcode-history` (one section per function, class or macro). 8,300 documents, 51,997 excerpts.

- port `8840`; the Claude Code entry is `icu-docs`, address `http://127.0.0.1:8840/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-icu`, embedding model `bge-small`;
- the version is an ICU release: `version: "74"` keeps all 74.x, `"74.2"` keeps 74.2; when no version is named, the
  answer is for the latest one;
- example question for the agent: `./df icu ask "How do I make ucol_strcoll ignore accents and case?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/icu/README.md](instances/icu/README.md).

### openssl

The OpenSSL documentation, in English, for every release from 0.9.8 to 4.0.3: the `openssl` commands (req, x509,
verify, s_client, pkcs12, dgst …), the configuration files, the C API reference of libcrypto and libssl, and the
overview pages of the concepts (providers, the FIPS module, the migration 1.1.1 → 3.0). The pages are written in Perl
POD, so the new reader `ghdocs-history-pod` (the module `ghpod`) converts them to markdown; the names `doc/apps`,
`doc/crypto` and `doc/ssl` from before 3.0 are aligned with `man1` and `man3`. 6,833 documents (with the CHANGES and
NEWS logs, the reader `changelog-openssl`), 24,527 excerpts.

- port `8839`; the Claude Code entry is `openssl-docs`, address `http://127.0.0.1:8839/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-openssl`, embedding model `bge-small`;
- the version is an OpenSSL line: `version: "3"` keeps all 3.x, `"3.0"` keeps 3.0.x, and `"1.1.1.w"` keeps a lettered
  release; when no version is named, the answer is for 3.5;
- example question for the agent: `./df openssl ask "How do I generate a CSR with a SAN using openssl req?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/openssl/README.md](instances/openssl/README.md).

### auth

Better Auth and NextAuth.js / Auth.js, in English, in as many versions as possible: Better Auth 0.0–1.7 (every minor),
NextAuth.js 1.1–4.24 (every minor; 4.0–4.2 come from the archived repository `nextauthjs/docs`, and 1.x is the README
as it was at the moment of the release), Auth.js v5 at every beta 5.0.0-beta.4–32 and the API reference of authjs.dev.
The endpoints, the options and the database tables of Better Auth sit in the properties of MDX components — the field
`jsx_props` of the reader `ghdocs-history` expands them into text; the tabs of the Auth.js examples for different
frameworks are labelled (`component_labels`). 2,640 documents, 16,597 excerpts.

- port `8797`; the Claude Code entry is `auth-docs`, address `http://127.0.0.1:8797/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-auth`, embedding model `bge-small`;
- versions: the library and the number — `better-auth-1.7`, `next-auth-4.24`, `next-auth-5.0.0-beta.32`; when no
  version is named, the answer is for Better Auth 1.7 and 1.6, and for NextAuth.js it is given separately for v5 and
  v4;
- example question for the agent: `./df auth ask "How do I enable two-factor authentication in Better Auth?"`;
- the corpus has been in the archive from the very start, as in express;
- more detail in [instances/auth/README.md](instances/auth/README.md).

### nginx

nginx, in English: the nginx.org documentation — the current one (`1.31`) and snapshots as of the release of each
stable branch 1.0–1.30 (commits of the repository `nginx/nginx.org`; the `nginx_xml` field of the `ghdocs-history`
reader parses the site's XML), the changelogs of every release 0.1.0–1.31 (the `nginx-changes` reader, one document
per release), the NGINX Admin Guide, NGINX Ingress Controller (current and LTS) and NGINX Gateway Fabric from
docs.nginx.com (the `hugo` field expands the Hugo includes and shortcodes), and the ingress-nginx controller of the
Kubernetes community at every minor 0.34–1.15. 2,181 documents, 11,390 excerpts.

- port `8798`; the Claude Code entry is `nginx-docs`, address `http://127.0.0.1:8798/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-nginx`, embedding model `bge-small`;
- versions: for nginx.org the version is a branch (`1.31`, `1.30` … `1.0`), for the changelogs it is a release
  (`1.27.3`), for docs.nginx.com it is `admin-guide`, `nic`, `nic-lts` or `ngf`, and for ingress-nginx it is
  `ingress-nginx-1.15` … `ingress-nginx-0.34`; when no version is named, the answer comes from the current nginx.org
  documentation and gives the version in which the directive appeared;
- example question for the agent: `./df nginx ask "How do I proxy WebSocket connections with nginx?"`;
- the corpus has been in the archive from the very start, as in express;
- more detail in [instances/nginx/README.md](instances/nginx/README.md).

### shadcn

shadcn/ui and the primitive libraries beneath it, in English: the shadcn/ui documentation at every minor of the CLI
0.1–4.21 — the current site (2.6–4.21, with the components in the Radix, Base UI and React Aria variants) and the site
for Tailwind CSS v3 (0.1–3.8), with the examples and the component code that the `jsx_sources` field of the
`ghdocs-history` reader takes from the registry of the same tag; Radix Primitives — every version of every component
up to 2025 (the `path_version` field derives the label from the file path) and the `radix-ui` package 1.1–1.7, with
props, `data-*` attributes, keyboard keys and CSS variables (`jsx_props` parses the tables of the site), Radix Themes
1.0–3.3 and Radix Colors 0.1–3.0; Base UI 1.0–1.8 with the demo code and the API tables (the `base_ui` field, the
`_baseui` module); React Aria — the current site react-aria.adobe.com with the API tables (the `llms` reader), React
Aria Components 1.0–1.19 and the `react-aria` hooks 3.0–3.47 from the repository. 3,538 documents, 20,985 excerpts.

- port `8799`; the Claude Code entry is `shadcn-docs`, address `http://127.0.0.1:8799/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-shadcn`, embedding model `bge-small`;
- versions: for shadcn/ui the version is a minor of the CLI (`shadcn-4.21` … `shadcn-2.6`, and for the Tailwind CSS v3
  site it is `shadcn-tw3-3.8` … `shadcn-tw3-0.1`), for Radix it is `radix-ui-1.7` … `radix-ui-1.1`, for the package of
  one component it is `radix-dialog-1.1.2`, for Themes it is `radix-themes-3.3` … `radix-themes-1.0`, for Colors it is
  `radix-colors-3.0` … `radix-colors-0.1`, for Base UI it is `base-ui-1.8` … `base-ui-1.0`, for React Aria Components
  it is `rac-1.21` (the site) … `rac-1.0`, and for the hooks it is `react-aria-3.50` … `react-aria-3.0`; when no
  version is named, the answer comes from the current sites;
- example question for the agent: `./df shadcn ask "How do I control the open state of a shadcn Dialog?"`;
- the corpus has been in the archive from the very start, as in express;
- more detail in [instances/shadcn/README.md](instances/shadcn/README.md).

### webdev

web.dev and the `web-vitals` library, in English: the Learn courses (CSS, JavaScript, HTML, Accessibility, Forms,
Images, Performance, PWA, Design, Testing, Privacy, AI), the articles — among them the Core Web Vitals metrics with
their thresholds — and the web.dev blog (a new reader, `devsite-md`: it takes the list of pages from the compressed
sitemap, the text from the markdown of the page at the address with ".md.txt", and the title from the HTML); the
README of every stable release of `web-vitals` 0.1.0–6.2.3 (`npm-readme`), the changelog (`changelog-v` with the
`heading` field: the versions there stand under "###") and the upgrade guides for v4, v5 and v6. Since
30 November 2026 the corpus also holds Modern Web Guidance, short guides by the Chrome team for coding agents: the
guides and the README at the tags `v1.0.3` and `v0.0.197` (the last releases of the lines 1.0 and 0.0; the versions
carry the prefix `modern-web-guidance-`), the release notes, the npm registry record and the section on
developer.chrome.com. 1,778 documents, 19,589 excerpts.

- port `8800`; the Claude Code entry is `webdev-docs`, address `http://127.0.0.1:8800/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-webdev`, embedding model `bge-small`;
- versions: only `web-vitals` has them — a release (`6.2.3`), a major (`6`) or a minor (`6.2`); the web.dev pages have
  no versions, and any filter drops them; when no version is named, the answer comes from the current web.dev and the
  latest `web-vitals`;
- example question for the agent: `./df webdev ask "What is a good INP score and how do I measure it?"`;
- the corpus has been in the archive from the very start, as in express;
- more detail in [instances/webdev/README.md](instances/webdev/README.md).

### binance-spot

The Binance spot API documentation, in English, from the repository `binance/binance-spot-api-docs`: the REST API
(`/api/v3`), the WebSocket API, the market data streams and the user data stream, the error codes, the filters, the
enumerations of values, short notes on SBE, 14 FAQ pages and two changelogs — one of the spot API (entries by date
since 2018) and one of the test network. The `mdfile` reader has two new fields: `cut_doctoc` removes the generated
table of contents at the start of a file, and `list_fences` removes the list item marker in front of a code fence. 24
documents, 1,042 excerpts.

- port `8801`; the Claude Code entry is `binance-spot-docs`, address `http://127.0.0.1:8801/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-binance-spot`, embedding model `bge-small`;
- there are no versions: the documentation describes the API as it is now, and the changelog describes its history;
  the `version` filter is switched off;
- example question for the agent: `./df binance-spot ask "How do I keep a local order book in sync?"`;
- the corpus has been in the archive from the very start, as in express;
- more detail in [instances/binance-spot/README.md](instances/binance-spot/README.md).

### sentry

The Sentry documentation for JavaScript, in English: the JavaScript section of the site docs.sentry.io — the browser
SDK and the guides for 39 frameworks and environments (Next.js, React, Node.js, NestJS, Express, Vue, SvelteKit,
Astro, Cloudflare, AWS Lambda …), with the pages of the older SDK lines — together with the general sections (product,
concepts, sentry-cli, organisation, account, security and PII), the integrations and the REST API; the README files,
migration guides and changelogs of the SDK (lines 4–11), of the bundler plugins and of sentry-cli; the README files of
the Vite, webpack, Rollup and esbuild plugins with all their options, and the versions of 41 `@sentry/*` packages from
the npm registry. A new module of readers, `engine/readers/sentry.py`, holds `sentry-md` (the version of a page comes
from the address suffix `__v10.x`), `sentry-changelog` (a version heading that carries the product name) and
`npm-readme-latest` (the README from the npm registry). 7,958 documents, 67,112 excerpts.

- port `8802`; the Claude Code entry is `sentry-docs`, address `http://127.0.0.1:8802/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-sentry`, embedding model `bge-small`;
- the version is an SDK line for the pages of the JavaScript section ("11" is the current one) and an exact version
  for the changelogs; the general sections, the integrations and the REST API have no versions;
- the copies of one page for different frameworks take one place in the search results; a framework named in the query
  gets its own copy;
- example question for the agent: `./df sentry ask "How do I upload source maps for a Next.js app?"`;
- the corpus has been in the archive from the very start, as in binance-spot;
- more detail in [instances/sentry/README.md](instances/sentry/README.md).

### tanstack-virtual

The TanStack Virtual documentation (before v3 the library was react-virtual) over its whole history: 201 tags of the
repository TanStack/virtual from v1.0.0 to `@tanstack/virtual-core@3.17.11`, including the alpha and beta releases of
line 3 — every distinct text of a file is kept once, with all the versions in which the file had that text. In
addition there are the adapter pages of seven frameworks (React, Vue, Solid, Svelte, Lit, Angular, Marko), the
examples at the last tag of every line, the changelogs and release notes of eight packages, the npm registry records
of nine packages, the old `react-virtual` among them, and two posts of the TanStack blog. A new reader,
`changelog-named`, handles the changelog of one package of a monorepo, with a prefix in the document name. 947
documents, 2,115 excerpts.

- port `8803`; the Claude Code entry is `tanstack-virtual-docs`, address `http://127.0.0.1:8803/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-tanstack-virtual`, embedding model `bge-small`;
- the version is the release number: `version: "3"` keeps all of 3.x, `"2"` keeps react-virtual 2.x with the
  `useVirtual` hook; after 3.13.2 the documentation is labelled with the versions of the core, and the adapters are
  numbered on their own (react-virtual 3.14.x, angular-virtual 4–6);
- example question for the agent:
  `./df tanstack-virtual ask "How do I virtualize rows of different heights in React?"`;
- the corpus has been in the archive from the very start, as in sentry;
- more detail in [instances/tanstack-virtual/README.md](instances/tanstack-virtual/README.md).

### react-window

The react-window documentation of both lines, which have different APIs — 1.x (`FixedSizeList`, `VariableSizeList`,
`FixedSizeGrid`, `VariableSizeGrid`) and 2.x (`List`, `Grid`) — at each of the 54 stable versions: the README, the
pages of the 1.x site from the `website/` folder (the site itself no longer responds) and of the 2.x site
react-window.vercel.app; every distinct text is kept once, with all the versions in which it stood that way. In
addition there are the changelog and the release notes, the README files and changelogs of the companion packages
react-window-infinite-loader and react-virtualized-auto-sizer, the `@types/react-window` types from DefinitelyTyped in
the form in which each version was published, and the npm registry records of four packages. The new readers are
`react-window-site-v1` and `react-window-site-v2` (pages whose text lives in React code), `changelog-heading` (a
version heading of any level) and `dt-history` (the versions of an `@types` package by publication date). 357
documents, 666 excerpts.

- port `8804`; the Claude Code entry is `react-window-docs`, address `http://127.0.0.1:8804/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-react-window`, embedding model `bge-small`;
- the version is the release number: `version: "1"` keeps all of 1.x, `"2"` keeps 2.x; the companion packages and the
  types carry the versions of their own package; when no version is named, the prompt says to answer for both lines;
- example question for the agent: `./df react-window ask "How do I render rows of different heights?"`;
- the corpus has been in the archive from the very start, as in tanstack-virtual;
- more detail in [instances/react-window/README.md](instances/react-window/README.md).

### node-postgres

The documentation of node-postgres — the `pg` package for working with PostgreSQL from Node.js — at all stable
versions: the site node-postgres.com as it stood at each of the 71 versions of `pg` 7.11.0–8.23.1 (from the two
repositories where it lived: the separate `node-postgres-docs` until October 2022 and the `docs/pages/` folder of the
monorepo after that), the README of every version of `pg`, `pg-pool`, `pg-cursor`, `pg-query-stream`,
`pg-connection-string`, `pg-native`, `pg-protocol`, `pg-types`, `pg-copy-streams` and `pg-format`, the changelog of
the monorepo, the FAQ and Extras pages from the wiki, the `@types/pg` types from DefinitelyTyped in the form in which
each version was published, and the npm registry records of eleven packages. A new reader, `changelog-scoped`, handles
the shared changelog of a monorepo with headings such as "pg@8.23.0" and "pg-pool@3.0.0". 587 documents, 1,551
excerpts.

- port `8805`; the Claude Code entry is `node-postgres-docs`, address `http://127.0.0.1:8805/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-node-postgres`, embedding model `bge-small`;
- the version is the release number: the site pages carry the versions of `pg` (`version: "8"` is the current line),
  while the README files, the changelog and the types of the companion packages carry the versions of their own
  package; the wiki pages have no version;
- example question for the agent: `./df node-postgres ask "How do I use a transaction with a pooled client?"`;
- the corpus has been in the archive from the very start, as in react-window;
- more detail in [instances/node-postgres/README.md](instances/node-postgres/README.md).

### postgrator

The documentation of postgrator — a library of SQL migrations for Node.js (PostgreSQL, MySQL, SQL Server, SQLite) — at
each of the 65 npm versions, from 0.0.1 (2012) to 8.0.0: the package has no site of its own, so its documentation is
the README (37 distinct texts from the tarball of every version), the `postgrator.d.ts` types of the versions that
have them, the `examples/` from the repository at the commit of the version, the changelog and the npm registry
records with the Node requirements (`engines`) of every version — for questions such as "which version works on my
Node". The new readers are `npm-tarball-files` (a file from the tarball of every version; identical texts are merged
into one document) and `npm-githead-files` (files of the repository at the `gitHead` commit of the version). 104
documents, 264 excerpts.

- port `8806`; the Claude Code entry is `postgrator-docs`, address `http://127.0.0.1:8806/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-postgrator`, embedding model `bge-small`;
- the version is the release number: `version: "8"` keeps all of 8.x, `"7"` keeps the line for Node 14; when no
  version is named, the prompt says to answer for 8.x and to suggest that the user name their own;
- example question for the agent: `./df postgrator ask "Which postgrator version works with Node 14?"`;
- the corpus has been in the archive from the very start, as in node-postgres;
- more detail in [instances/postgrator/README.md](instances/postgrator/README.md).
### helmet

The documentation of Helmet — an npm package that sets HTTP security headers in Node.js applications — at each of the
130 stable versions (0.0.1–9.0.0): the site helmetjs.github.io as it stood at every release (Jekyll in 2016–2023 and
Hugo after that), the README (74 distinct texts from the tarball), `SECURITY.md`, `CONTRIBUTING.md`, the types, the
changelog and the npm registry records with the Node requirements (`engines`). The helmet README is also in the
express instance, but here the corpus is complete and self-sufficient. There is a new reader, `changelog-dated` (a
changelog with headings of the form "## 8.3.0 - 2026-07-11"). 380 documents, 1,181 excerpts.

- port `8809`; the Claude Code entry is `helmet-docs`, address `http://127.0.0.1:8809/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-helmet`, embedding model `bge-small`;
- the version is the release number: `version: "8"` keeps all of 8.x; when no version is named, the prompt says to
  answer for 8.x and to suggest that the user name their own;
- example question for the agent: `./df helmet ask "Which Helmet version works with Node 16?"`;
- the corpus has been in the archive from the very start, as in postgrator;
- more detail in [instances/helmet/README.md](instances/helmet/README.md).
### certbot

The documentation of Certbot — the ACME client from EFF that obtains and renews Let's Encrypt certificates and
configures Apache and nginx by itself — at each of the 133 stable versions (0.6.0–5.8.0): the site
eff-certbot.readthedocs.io as it stood at every release (from the tags of the repository, because Read the Docs keeps
only `latest` and `stable`), the pages of 14 DNS plugins, the changelog (0.1.1–5.8.0) and the PyPI records of certbot,
acme, certbot-apache, certbot-nginx and all `certbot-dns-*` packages, with the Python requirement and the dependencies
of every version. New here are the reader `pypi-versions` and the `sphinx` field of the `ghdocs-history` reader (for a
Sphinx site: roles, directives, simple tables, the description of a Python module, the output of `--help`). 740
documents, 3,337 excerpts.

- port `8811`; the Claude Code entry is `certbot-docs`, address `http://127.0.0.1:8811/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-certbot`, embedding model `bge-small`;
- the version is the release number: `version: "5"` keeps all of 5.x, `"2.11"` keeps only 2.11.x; when no version is
  named, the prompt says to answer for 5.x and to suggest that the user name their own;
- example question for the agent: `./df certbot ask "Which Certbot version still runs on Python 3.8?"`;
- the corpus has been in the archive from the very start, as in helmet;
- more detail in [instances/certbot/README.md](instances/certbot/README.md).
### express-rate-limit

The documentation of express-rate-limit — an Express middleware that limits the rate of requests — at each of the 125
stable versions (1.0.0–8.7.1), together with six packages of its organisation: express-slow-down, rate-limit-redis,
rate-limit-memcached, @acpr/rate-limit-postgresql, @express-rate-limit/cluster-memory-store and
ratelimit-header-parser. The corpus holds the site express-rate-limit.mintlify.app as it stood at every release (the
`docs/` folder, from 7.x on), the README (72 distinct texts from the tarball), the types, the changelog and the npm
registry records with the Node requirements (`engines`); for the neighbouring packages it holds the README, the types,
the changelogs, the examples and the registry records. The README and the `docs/` folder of main are also in the
express instance, but here the ecosystem is complete and self-sufficient. There is a new reader, `changelog-linked` (a
changelog in which the version number is a link to the release, with no date). 391 documents, 1,098 excerpts.

- port `8812`; the Claude Code entry is `express-rate-limit-docs`, address `http://127.0.0.1:8812/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-express-rate-limit`, embedding model `bge-small`;
- the version is the release number: `version: "8"` keeps all of 8.x; every package numbers its lines in its own way,
  so questions about the neighbouring packages are searched without a version; when no version is named, the prompt
  says to answer for express-rate-limit 8.x and to suggest that the user name their own;
- example question for the agent:
  `./df express-rate-limit ask "Which express-rate-limit version works with Node 14?"`;
- the corpus has been in the archive from the very start, as in helmet;
- more detail in [instances/express-rate-limit/README.md](instances/express-rate-limit/README.md).
### argon2

The documentation of Argon2 password hashing for Node.js — of two npm packages at every stable version: `argon2`
(node-argon2, a binding to the reference implementation in C; 78 versions, 0.1.1–0.45.1) and `@node-rs/argon2` (a
binding in Rust with prebuilt binaries; 28 versions, 1.0.1–2.2.2). Each of them has the README from the tarball, the
types, the GitHub releases and the npm registry records with the Node requirements (`engines`); `argon2` also has a
wiki (Options, Migrating from another hash function), and `@node-rs/argon2` has a changelog. Next to them stands the
reference implementation P-H-C/phc-winner-argon2: the README at each of its six releases, the changelog and the Argon2
1.3 specification (PDF). The new readers are `ghwiki-page` (a GitHub wiki page; the title comes from the page name)
and `changelog-conventional` (a lerna changelog: `# [2.2.0](…) (date)`). 222 documents, 595 excerpts.

- port `8814`; the Claude Code entry is `argon2-docs`, address `http://127.0.0.1:8814/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-argon2`, embedding model `bge-small`;
- the version is the release number, with one filter for both packages: `version: "0.45"` is a line of `argon2`, `"2"`
  is a line of `@node-rs/argon2`; the wiki, the specification and the changelog of the reference implementation have
  no version; when no package is named, the prompt says to answer for `argon2` 0.44 and 0.45 (the most popular lines,
  almost level) and to mention `@node-rs/argon2`;
- example question for the agent: `./df argon2 ask "Which argon2 version works with Node 14?"`;
- the corpus has been in the archive from the very start, as in helmet;
- more detail in [instances/argon2/README.md](instances/argon2/README.md).

### ffmpeg

The documentation of FFmpeg — the command-line programs `ffmpeg`, `ffprobe` and `ffplay` and the libav* libraries for
reading, converting, remuxing and analysing video and audio — at the last stable tag of each of the 37 release
branches (0.6.7–9.0.2): all the guides of the repository's `doc/` folder (tools, utilities, codecs, formats with every
muxer and demuxer, protocols, devices, filters, general documentation, FAQ, developer guides) and the schema of the
ffprobe output, because the site ffmpeg.org shows only the development branch; the changelog with the entries of 278
stable versions (0.3.3–9.0.2); the ffmpeg.org pages (news, releases, vulnerabilities, licence); the README files and
the npm registry records of the wrappers `ffprobe-static`, `@ffprobe-installer/ffprobe`, `fluent-ffmpeg`,
`ffmpeg-static` and `@ffmpeg-installer/ffmpeg`. The new readers are `gh-texinfo` (Texinfo guides at tags: `@include`,
macros, conditional blocks, option tables) and `changelog-tags` (a changelog of the form "version 7.1.5:" taken from
the tags of the branches). 1,291 documents, 11,668 excerpts.

- port `8813`; the Claude Code entry is `ffmpeg-docs`, address `http://127.0.0.1:8813/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-ffmpeg`, embedding model `bge-small`;
- the version is the tag number without the "n": `version: "9"` keeps 9.x, `"5.1"` keeps the 5.1 branch (Debian 12);
  when no version is named, the prompt says to answer for 9.0 and to suggest that the user name the installed one
  (`ffmpeg -version`);
- example question for the agent:
  `./df ffmpeg ask "How do I check with ffprobe whether the moov atom is at the start?"`;
- the corpus has been in the archive from the very start, as in helmet;
- more detail in [instances/ffmpeg/README.md](instances/ffmpeg/README.md).

### alpine

The Alpine.js documentation of all versions together with the CSP build `@alpinejs/csp` — a build that works under a
Content-Security-Policy without `'unsafe-eval'`: the documentation from the repository at 166 snapshots (0.1.0–3.17.4
and the 2.x branch; in 0.x–2.x the whole documentation is the README, in 3.x it is the pages of the site alpinejs.dev
from `packages/docs/src/en`), the code and the tests of the CSP build at 95 snapshots of 3.x, divided into sections
(every test case of the expression parser is a separate excerpt with its own versions), the notes of 159 releases and
the npm registry records of the core, the CSP build and 12 plugins. There is a new reader, `ghcode-history` (code from
many tags, one document per distinct content of a file). 704 documents, 2,043 excerpts.

- port `8815`; the Claude Code entry is `alpine-docs`, address `http://127.0.0.1:8815/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-alpine`, embedding model `bge-small`;
- the version is the release number, one for the core, the CSP build and the plugins: `version: "3"` keeps 3.x,
  `"3.15"` keeps the 3.15 line, `"2"` keeps the README of 2.x; when no version is named, the prompt says to answer for
  3.x and to check questions about the CSP build against the CSP page and the parser tests of the same version;
- example question for the agent: `./df alpine ask "Which expressions does the CSP build support?"`;
- the corpus has been in the archive from the very start, as in helmet;
- more detail in [instances/alpine/README.md](instances/alpine/README.md).

### i18next

The i18next documentation of all stable versions, 0.0.1–26.4.3: the site as it stood on the day of every release, in
three eras — the gh-pages branch for 0.x–1.x (at that time the version published in npm under the name `i18next` was
the one for Node.js), the repository i18next.com for 2.0.0–8.2.1, and i18next-gitbook, from which the present
www.i18next.com is built, from 8.3.0 on; the changelogs of i18next and i18next-node, the notes of 288 releases, the
README of every version and the npm registry record. Next to it stand five companion packages at all their stable
versions: react-i18next (the site react.i18next.com at every release from 4.1.0), next-i18next (with the release notes
and TROUBLESHOOT.md), i18next-http-backend, i18next-browser-languagedetector and i18next-cli — each with the README of
every version, the changelog and the npm registry record. And there are 35 more packages of the i18next organisation
in npm — backends, `i18next-http-middleware`, formats (ICU, Fluent, MessageFormat 2), post-processors, tools (scanner,
parser, conv), bindings (i18next-vue with its site for Vue 3 and Vue 2, jQuery, AngularJS), deprecated packages and
i18next-client — with the same layers. The new readers are `ghsite-dated-html` (a snapshot of the built HTML site for
every npm version) and `changelog-bracket` (the version number is bare or in brackets with a link and a date). 4,937
documents, 8,445 excerpts.

- port `8816`; the Claude Code entry is `i18next-docs`, address `http://127.0.0.1:8816/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-i18next`, embedding model `bge-small`;
- the version is the release number of a package: `version: "26"` keeps 26.x, `"25.10"` keeps the 25.10 line, `"1"`
  keeps the 1.x site and the 1.x changelogs; every companion package has its own numbering and the filter
  distinguishes only numbers, so for a question about a package the prompt says to write the package name in the
  query; when no version is named, the answer is for the lines with the most npm downloads: i18next 26, react-i18next
  17, next-i18next 15, i18next-http-backend 3, the detector 8, i18next-cli 1;
- example question for the agent: `./df i18next ask "How do I configure fallbackLng?"`;
- the corpus has been in the archive from the very start, as in helmet;
- more detail in [instances/i18next/README.md](instances/i18next/README.md).

### swr

The documentation of SWR, a library of React hooks for data fetching, at all stable versions, 0.1.2–2.5.1: the site
swr.vercel.app as it stood on the day of every release (the repository vercel/swr-site has no tags and went through
three layouts — `docs/index.md` in spring 2020, `pages/` on Nextra, and `content/` since December 2025; English only),
the README of every version (in 0.x it is the whole documentation), the notes of 79 stable releases, the npm registry
record and the examples from `examples/` at the last release of the lines 0.x, 1.x and 2.x. There are no new readers;
the shared markdown parsing now cuts off the Fumadocs heading anchor "[#id]". 430 documents, 1,095 excerpts.

- port `8817`; the Claude Code entry is `swr-docs`, address `http://127.0.0.1:8817/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-swr`, embedding model `bge-small`;
- the version is the release number: `version: "2"` keeps 2.x, `"2.2"` keeps the 2.2 line, `"0"` keeps the README and
  the site of 0.x; when no version is named, the prompt says to answer for 2.x, the line with the most npm downloads;
- example question for the agent: `./df swr ask "How do I do optimistic updates with useSWRMutation?"`;
- the corpus has been in the archive from the very start, as in helmet;
- more detail in [instances/swr/README.md](instances/swr/README.md).

### partysocket

The documentation of PartySocket, a reconnecting WebSocket client for PartyKit and PartyServer, at all stable
versions, 0.0.2–1.3.0: fourteen pages of docs.partykit.io about the client as they stood on the day of every release
(the repository partykit/partykit has no tags for the site), the README of every version, the changelog, the npm
registry record and the code with the tests of `packages/partysocket/src` for every version from both repositories —
partykit/partykit until March 2025 and cloudflare/partykit after that. The page and the README have not been updated
for a long time, so the options of 1.2–1.3 are described only in the changelog and in the code. A new reader,
`ghcode-history-ts`, divides TypeScript code into classes, methods, types and tests. 257 documents, 1,139 excerpts.

- port `8820`; the Claude Code entry is `partysocket-docs`, address `http://127.0.0.1:8820/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-partysocket`, embedding model `bge-small`; `max_per_doc: 1`;
- the version is the release number: `version: "1"` keeps 1.x, `"1.1"` keeps the 1.1 line, `"0"` keeps 0.0.x; when no
  version is named, the prompt says to answer for 1.x, the line with the most npm downloads;
- example question for the agent:
  `./df partysocket ask "What is the default of maxRetries and how do I stop reconnecting?"`;
- the corpus has been in the archive from the very start, as in helmet;
- more detail in [instances/partysocket/README.md](instances/partysocket/README.md).

### storybook

The Storybook documentation at the last minor of every major version — 6.5, 7.6, 8.6, 9.1 and 10.x: the `docs/` pages
of the repository storybookjs/storybook from the release branches and from `main`, the README of every branch,
fourteen integration recipes from storybook.js.org/recipes, MIGRATION.md (one migration section is one document), the
changelogs 6.0–10.6.1, the patch releases that are missing from the changelogs, and the npm registry record. The
markdown twin of the site loses the JSX in code, and 6.5 and 7.6 are no longer on the site, so the pages come from the
repository. A new reader, `storybook-docs`, puts the examples of all frameworks in the place of `<CodeSnippets>`
(TypeScript, and JavaScript where there is no TypeScript), each with a caption that names the framework and the tab,
and `storybook-migration` divides MIGRATION.md into steps and leaves out its table of contents. 1,119 documents, 9,309
excerpts.

- port `8821`; the Claude Code entry is `storybook-docs`, address `http://127.0.0.1:8821/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-storybook`, embedding model `bge-small`; `slug_rewrite` brings together the pages that moved
  between versions;
- the version is a major line: `version: "10"` keeps 10.x, `"8"` keeps 8.6 and the 8.x changelogs, `"8.2"` keeps the
  changelog and the MIGRATION.md step of that minor; the recipes have no version; when no version is named, the prompt
  says to answer for 10.x, the line with the most npm downloads;
- example question for the agent: `./df storybook ask "How do I add a global decorator in Storybook 10 with React?"`;
- the corpus has been in the archive from the very start, as in helmet;
- more detail in [instances/storybook/README.md](instances/storybook/README.md).

### tanstack-router

The documentation of TanStack Router and TanStack Start at all stable versions: 1,385 tags of the repository
TanStack/router from v1.0.0 to `@tanstack/react-router@1.170.42` — every distinct text of a file is kept once, with
all the versions in which the file had that text — and the predecessor React Location 1.0.0–3.7.4: its tags are no
longer in the repository, so each of the 76 versions is tied to a commit of main. In addition there are the React,
Solid and Vue examples, the changelogs of 42 packages, the notes of the stable releases, the npm registry records of
81 packages (including 27 retired ones, such as `@tanstack/start`) and 20 posts of the TanStack blog about Router and
Start. A new reader, `ghreleases-stable`, takes only the stable releases of a package and reads the pages of the
release feed once per run. 7,954 documents, 23,576 excerpts.

- port `8822`; the Claude Code entry is `tanstack-router-docs`, address `http://127.0.0.1:8822/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-tanstack-router`, embedding model `bge-small`; `slug_rewrite` brings together the pages of
  three moves of the site (806 paths make 361 pages);
- the version is the release number: `version: "1"` keeps all of 1.x, `"1.120"` keeps the 1.120 line; after 1.166.7
  the documentation is labelled with the versions of `@tanstack/react-router`, and the other packages are numbered on
  their own; the lines 2 and 3 are React Location only; when no version is named, the prompt says to answer for 1.x;
- example question for the agent: `./df tanstack-router ask "How do I redirect to login in beforeLoad?"`;
- the corpus has been in the archive from the very start, as in helmet;
- more detail in [instances/tanstack-router/README.md](instances/tanstack-router/README.md).

### motion

The Motion documentation (until November 2024 the library was Framer Motion) for React, JavaScript and Vue: every page
of motion.dev in its present edition — the documentation, Motion+, Motion UI, AI Kit, 470 examples and guides, the
error log, the articles; the changelog from Framer Motion 0.3.0 to 14.1.0; the README and the npm registry record of
every stable version of `framer-motion`, `motion` (together with Motion One 10.x), `framer-motion-3d`, `motion-v` and
`@motionone/*`; the releases of Motion for Vue; and the predecessor Popmotion together with Pose — the site
popmotion.io from the repository, the README files, the changelogs and the npm registry records of 11 packages. The
site does not keep old editions, so the history comes from the changelogs and from the README files of the versions. A
new reader, `sitemap-accept`, takes pages that return markdown only in answer to `Accept: text/markdown` and cuts the
locked Motion+ inserts out of them. Only stable versions are included. 2,413 documents, 8,350 excerpts.

- port `8823`; the Claude Code entry is `motion-docs`, address `http://127.0.0.1:8823/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-motion`, embedding model `bge-small`;
- the version is the release number of a package: `version: "12"` keeps the 12.x of the changelog, the README files
  and the registry; the site pages carry no version and describe the current release; the numbers of `framer-motion`,
  Motion One, `motion-v` and Popmotion overlap, so the prompt says to name the package in the query; when no version
  is named, the prompt says to answer for 12.x, the line with the most npm downloads (61% of `framer-motion`, 71% of
  `motion`), and to check the site page against the sections 13.0 and 14.0 of the upgrade guide;
- example question for the agent: `./df motion ask "How do I animate a component out with AnimatePresence?"`;
- the corpus has been in the archive from the very start, as in helmet;
- more detail in [instances/motion/README.md](instances/motion/README.md).

### kraken-spot

The Kraken spot API documentation, in English, from the site docs.kraken.com: every Spot REST endpoint as a separate
page (market data, account data, trading, funding, Earn, subaccounts, transparency), the channels and methods of Spot
WebSocket v2, the guides of the exchange API (overview, quick start, the HMAC-SHA512 signature, keys, limits, errors,
`cl_ord_id`, amend, L3, WebSocket authentication, book checksums, reconnecting), the Unified FIX 4.4 reference — one
for spot and derivatives — with the FIX guides, the changelog since 28 November 2018 and short pages about the
official SDKs for Go and Rust, `kraken-cli` and its MCP server. In the React and NestJS plans it is the backup source
of market data next to `binance-spot`. A new reader, `sitemap-mintlify`, takes the markdown twins of a site on
Mintlify: the WebSocket fields from the `<ResponseField>` components become a list, and the piece of OpenAPI on the
page of a REST endpoint becomes the sections `Request` and `Response`. The corpus leaves out derivatives (except the
shared FIX), WebSocket v1 and the institutional APIs. 153 documents, 981 excerpts.

- port `8824`; the Claude Code entry is `kraken-spot-docs`, address `http://127.0.0.1:8824/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-kraken-spot`, embedding model `bge-small`;
- there are no versions: the documentation describes the API as it is now, and its history is in the changelog, by
  date;
- example question for the agent: `./df kraken-spot ask "How do I verify the book checksum on WebSocket v2?"`;
- the corpus has been in the archive from the very start, as in binance-spot;
- more detail in [instances/kraken-spot/README.md](instances/kraken-spot/README.md).

### oracle-cloud

The Oracle Cloud Infrastructure documentation, in English, from docs.oracle.com/iaas: Getting Started, Free Tier
together with the questions page from www.oracle.com, Service Essentials, Compute, Networking, Block Volume, Billing,
IAM with the identity domains and the policy reference, Kubernetes Engine (OKE), Load Balancer and Network Load
Balancer, Object Storage, Bastion, Monitoring, Notifications, Certificates, DNS, Email Delivery and the Developer
Guide without the generated reference of the PL/SQL SDK; the changelogs of these services, of the console and of the
general announcements since 17 October 2016; the SDK for TypeScript `oci-sdk` — the version tables from the npm
registry, the README and the changelog. For the free Ampere A1 machine, on which the React, NestJS and Next.js plans
keep their k3s cluster, the corpus holds the Always Free rules, the reclaiming of idle machines and the security
lists. The new readers are `oci-toc` (the pages follow the menu tree `toc.json`, and the Console / CLI / API tabs
become separate subsections), `oci-releasenotes` and `oci-faq`. This is the first instance with a raw store (`raw/`).
Databases, AI, analytics and the other OCI services are not included. 4,317 documents, 23,351 excerpts.

- port `8825`; the Claude Code entry is `oracle-cloud-docs`, address `http://127.0.0.1:8825/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-oracle-cloud`, embedding model `bge-small`;
- the documentation of the site has no versions, and its history is in the changelogs, by date; the `version` filter
  is only for `oci-sdk`;
- example question for the agent: `./df oracle-cloud ask "What happens to an idle Always Free A1 instance?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/oracle-cloud/README.md](instances/oracle-cloud/README.md).

### lightweight-charts

The documentation of Lightweight Charts™ — the financial charting library of TradingView (npm package
`lightweight-charts`) — in English: the site tradingview.github.io/lightweight-charts for every minor line that it
keeps (5.2, 5.1, 5.0, 4.2, 4.1, 4.0, 3.8), with the guides and the full API reference, the tutorials and the demos,
the catalog of official plugins, the release notes since 1.0.0 and the migration guides; for 1.0–3.7, which the site
does not have, the `docs/` folder of the repository at every stable tag and `typings.d.ts` from npm; the README of
every stable npm version; the changelogs and the READMEs of the plugins, `lwc-toolkit`, `create-lwc-plugin`, two
official skills for coding assistants, the code of the plugin and indicator examples; the wrappers for Android
(Kotlin) and iOS (Swift) — the README from the tags, the releases and the code. The reader `sitemap-html` got two
fields: `min_chars` (for the short pages of type aliases) and `inline_titles` (the subheadings "Parameters", "Returns"
and "Default Value" of the TypeDoc reference become labels inside the section of a member). Only stable versions are
included. 2,052 documents, 3,630 excerpts.

- port `8826`; the Claude Code entry is `lightweight-charts-docs`, address `http://127.0.0.1:8826/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-lightweight-charts`, embedding model `bge-small`; `slug_rewrite` and `families` merge the
  pages of all the versioned copies of the site into one;
- the version is a line of the library: `version: "5"` keeps all of 5.x, `"4.2"` keeps the 4.2 line; the wrappers
  number their releases after the library; when no version is named, the prompt says to answer for 5.2 — the most
  widely used by npm downloads (64%) — and, for code written against the 4.x API, for 4.2;
- example question for the agent:
  `./df lightweight-charts ask "How do I add a volume histogram under candlesticks in v5?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/lightweight-charts/README.md](instances/lightweight-charts/README.md).

### wagmi

The documentation of Wagmi — the wevm library for the frontend of Ethereum applications — in English: the site of
every stable version from the wevm/wagmi repository — 3.x (wagmi.sh) and 2.x (2.x.wagmi.sh) from the `site/` folder,
1.x (1.x.wagmi.sh) and 0.x from the `docs/pages` folder — with the React hooks, the Vue composables, the Solid
primitives, the `@wagmi/core` actions, the connectors and the transports, the CLI with its plugins, the migration
guides and the Tempo hooks and actions; the changelogs of all seven packages (`wagmi`, `@wagmi/core`,
`@wagmi/connectors`, `@wagmi/vue`, `@wagmi/solid`, `@wagmi/cli`, `create-wagmi`) since the first version and the
tables of their stable versions from npm. With the new field `vitepress` of the reader `ghdocs-history` (module
`_vitepress`), the VitePress includes (`<!--@include-->`, `<<< @/snippets`), the `{{…}}` variables from
`<script setup>` and from the fields of `package.json` and the `:::` containers become text, and the edition of a page
takes the included text into account. Only stable versions are included. 4,965 documents, 16,981 excerpts.

- port `8827`; the Claude Code entry is `wagmi-docs`, address `http://127.0.0.1:8827/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-wagmi`, embedding model `bge-small`; `families` merges the pages of all the lines of the
  site into one;
- the version is a line of the `wagmi` package: `version: "3"` keeps all of 3.x, `"2.19"` keeps the 2.19 line; when no
  version is named, the prompt says to answer for wagmi 2 — the most widely used by npm downloads (73%) — and to show
  how the same thing is written in wagmi 3; when no framework is named, the answer is for React, with a line about the
  counterpart in Vue, Solid, Core or Tempo;
- example question for the agent:
  `./df wagmi ask "How do I wait for a transaction receipt with confirmations in wagmi 2?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/wagmi/README.md](instances/wagmi/README.md).

### viem

The documentation of Viem — the TypeScript library by wevm for working with Ethereum — in English: the site of every
stable version from the wevm/viem repository — 2.0.10–2.57.4 (viem.sh) from the `site/pages` folder on Vocs,
2.0.0–2.0.6, 1.x (v1.viem.sh) and 0.x from the `site/` folder on VitePress — with the clients, the transports, the
public, wallet and test actions, the contracts, the accounts, the chains, the ABI, the utilities, ENS, SIWE, EIP-7702
and the sections OP Stack, ZKsync, Account Abstraction, Experimental, Circle USDC, Tempo and Tokens; the examples from
the `examples/` folder at the last tag of every line; the changelog of all versions and the table of stable versions
from npm. With the new field `vocs` of the reader `ghdocs-history` (module `_vocs`), the code includes `// [!include
~/snippets/…]` and the MDX pieces (`<WriteParameters />`) are expanded, the auxiliary twoslash material (the type
cache, the lines before `// ---cut---`) is removed, and the edition of a page is computed without the cache. Only
stable versions are included. 4,057 documents, 11,096 excerpts.

- port `8828`; the Claude Code entry is `viem-docs`, address `http://127.0.0.1:8828/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-viem`, embedding model `bge-small`; `families` merges the pages of all the lines of the site
  into one and the examples of three lines into one, and `slug_rewrite` gives a common key to the pages of the two
  layouts of the site (`site/docs` and `site/pages/docs`);
- the version is a line of the `viem` package: `version: "2"` keeps all of 2.x, `"2.21"` keeps the 2.21 line; when no
  version is named, the prompt says to answer for viem 2 — 99% of the weekly npm downloads install it;
- example question for the agent:
  `./df viem ask "How do I wait for a transaction receipt with confirmations in viem?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/viem/README.md](instances/viem/README.md).

### foundry

The documentation of Foundry — the Rust toolkit by foundry-rs for Ethereum smart contracts (forge, cast, anvil,
chisel) — in English: the Foundry Book (getfoundry.sh) as of the day on which every stable version 0.3.0–1.8.5 came
out — the site has no versions, so for each version the last commit of the foundry-rs/book repository before its
release is taken, across three periods (mdBook in `src/`, Vocs in `vocs/docs`, Vocs in `src/pages`) — with the guides,
the tests, the fuzz and invariant tests, the forks, the scripts and deployment, the `foundry.toml` settings, and the
references of the cheatcodes, of forge-std and of the CLI; the documentation of the foundry-rs/foundry repository at
every stable tag; the notes of the stable releases; forge-std — the README, the code of the `src/` folder and the
release notes of every version, with the label "forge-std-…"; the npm version table of `@foundry-rs/forge`, `cast`,
`anvil`, `chisel`. The new field `mdbook` of the reader `ghdocs-history` (module `_mdbook`) expands the
`{{#include …}}` includes; the field `outline` of the reader `ghcode-history` splits a Solidity file into contracts,
groups and members with their NatSpec. Only stable versions are included. 4,424 documents, 13,822 excerpts.

- port `8829`; the Claude Code entry is `foundry-docs`, address `http://127.0.0.1:8829/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-foundry`, embedding model `bge-small`; `families` merges the three periods of the site into
  one, `slug_rewrite` gives a common key to the pages that moved between folders, and `max_per_doc` is 1;
- the version is the Foundry number: `version: "1.8"` keeps all of 1.8.x, `"1"` keeps all of 1.x; forge-std is
  `"forge-std-1.17"`; when no version is named, the prompt says to answer for the latest stable one, 1.8.5, which is
  the one that foundryup installs;
- example question for the agent:
  `./df foundry ask "How do I test that a call reverts with a custom error in Foundry?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/foundry/README.md](instances/foundry/README.md).

### drizzle

The documentation of Drizzle — the ORM for TypeScript by drizzle-team (PostgreSQL, MySQL, SQLite, SingleStore),
together with the migrations CLI drizzle-kit, Drizzle Studio, drizzle-seed and the generators of validation schemas —
in English, stable versions only: the site orm.drizzle.team as it stood at every stable version of
drizzle-orm 0.29.1–0.45.4 — the site has no versions, so for each version the tip of the branch of the
drizzle-orm-docs repository before the next version came out is taken, across three layouts of the site; since
December 2025 the site has described 1.0 RC, so the snapshots end with the last state before the beta — with get
started for every driver, the schema, the column types, the queries, Relational Queries, the migrations and the
drizzle-kit commands, the guides and the release notes; the monorepo drizzle-team/drizzle-orm at every stable tag
0.17.0–0.45.4 (the READMEs of the packages and of the modules — up to 0.29 they are the full reference of pg-core,
mysql-core and sqlite-core); the changelogs of every stable version of every package; the drizzle-kit releases
0.17–0.23.1 from drizzle-kit-mirror; the npm version tables of twelve packages. The new field `astro_mdx` of the
reader `ghdocs-history` (module `_astromdx`) expands the MDX pieces of the Astro site, labels the dialect tabs and
turns `<Npm>`/`<Npx>` into commands; the field `path_title` gives a title from the path of the file; the npm readers
got the fields `version_prefix` and `gzip`. 1,404 documents, 4,383 excerpts.

- port `8830`; the Claude Code entry is `drizzle-docs`, address `http://127.0.0.1:8830/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-drizzle`, embedding model `bge-small`; `slug_rewrite` gives a common key to the pages of the
  three layouts of the site, and `max_per_doc` is 1;
- the version is a line of drizzle-orm: `version: "0.45"` keeps all of 0.45.x; the other packages carry a label
  (`"drizzle-kit-0.31"`, `"drizzle-zod-0.8"`); when no version is named, the prompt says to answer for the most
  popular ones by npm downloads, drizzle-orm 0.45 (0.45.2) and drizzle-kit 0.31 (0.31.10);
- example question for the agent: `./df drizzle ask "How do I upsert a row with onConflictDoUpdate in Drizzle?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/drizzle/README.md](instances/drizzle/README.md).

### prisma

The documentation of Prisma — the ORM for TypeScript and Node.js (the Prisma schema, Prisma Client, Prisma Migrate,
the CLI) for PostgreSQL, MySQL, MariaDB, SQLite, SQL Server, CockroachDB and MongoDB, together with the Prisma
platform (Prisma Postgres, Accelerate, Optimize, Studio, Console) — in English, stable versions only: the site
prisma.io/docs as it stood at every stable version 2.0.0–7.10.1 — the site has no versions, so for each version the
tip of the branch of the prisma/web repository (formerly prisma/docs) before the next version came out is taken,
across three site engines (Gatsby, Docusaurus, Fumadocs) — and, separately, the site for Prisma 8.0.1, the first
stable version of Prisma 8 (22 December 2026); the monorepo prisma/orm (formerly prisma/prisma) at every stable tag
(the READMEs of the packages, of the driver adapters and of instrumentation); the notes of every stable release; the
documentation of Prisma 1 (versions 1.0–1.34) and its releases; the npm version tables of thirty-nine packages. The
new field `prisma_mdx` of the reader `ghdocs-history` (module `_prismamdx`) labels the tabs, the parts of a page meant
for one database and the output of commands, expands the shared MDX pieces that have conditions on properties, and
takes the title of the Prisma 1 pages from `export const meta`. 14,120 documents, 45,512 excerpts.

- port `8831`; the Claude Code entry is `prisma-docs`, address `http://127.0.0.1:8831/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-prisma`, embedding model `bge-small`; `slug_rewrite` gives a common key to the pages that
  moved between folders (313 rules, 242 of them from the official redirects of the site), and `max_per_doc` is 1;
- the version is a line of Prisma: `version: "7"` keeps all of 7.x, `"1"` keeps Prisma 1; the packages with their own
  numbering carry a label (`"extension-accelerate-2"`, `"ppg-1"`); when no version is named, the prompt says to answer
  for the two most popular lines by npm downloads, Prisma 7 (7.10.1) and Prisma 6 (6.19.3), and for both where they
  differ; Prisma 8 is built differently (a contract, `db.orm`, the `@prisma/orm-*` packages), and it is searched with
  `version: "8"`;
- example question for the agent: `./df prisma ask "How do I use upsert in Prisma Client?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/prisma/README.md](instances/prisma/README.md).

### biome

The documentation of Biome — the toolkit for web projects by biomejs (a formatter, a linter with rules for JavaScript,
TypeScript, JSX, JSON, CSS, GraphQL, HTML and Markdown, the assist, the CLI, the language server, GritQL plugins) — in
English, stable versions only: the site biomejs.dev as it stood at every stable version 0.1.2–2.5.15 from the npm
registry — until April 2024 this is the `website/` folder of the biomejs/biome repository at the release commit, and
after that the biomejs/website repository as it stood at the moment of the release (before the first synchronisation
of the generated pages with code that the release does not contain) — with getting started, the `biome.json`
configuration, the references of the CLI and of the configuration, a page for every linter rule and every assist
action with examples, diagnostics output and options, the formatter, the migrations from ESLint and Prettier and to
Biome 2, the editors, the recipes and the blog; the changelogs of Biome 1.0.0–1.9.4 and 2.0.0–2.5.15; the npm version
table of the `@biomejs/biome` package. The new field `biome_mdx` of the reader `ghdocs-history` (module `_biomemdx`)
makes text out of the diagnostics output of the rules, the icons of the rule tables, the components for package
manager commands and for editor settings, the generated `.astro` files and the Starlight tabs. 9,326 documents, 18,059
excerpts.

- port `8832`; the Claude Code entry is `biome-docs`, address `http://127.0.0.1:8832/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-biome`, embedding model `bge-small`; `families` merges the two periods of the site into one,
  and `slug_rewrite` gives a common key to the pages of three path schemes (257 rules);
- the version is a line of two numbers: `version: "2.5"` keeps all of 2.5.x, `"1.9"` keeps all of 1.9.x; when no
  version is named, the prompt says to answer for the two most popular lines by npm downloads, Biome 2 (2.5.15) and
  Biome 1 (1.9.4), and for both where they differ;
- example question for the agent: `./df biome ask "What options does the noUnusedVariables rule have in Biome?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/biome/README.md](instances/biome/README.md).

### iron-session

The documentation of iron-session — an npm package that keeps the session in a signed and encrypted cookie, with no
store on the server (Next.js App Router and Pages Router, Express, Koa, Node, Bun, Deno) — in English, stable versions
only: the README, `MIGRATION.md` and the types of every version of iron-session 1.0.1–9.0.1, of its predecessor
next-iron-session 1.1.0–4.2.0 and of the encryption library iron-webcrypto 0.0.1–2.0.0, from the npm packages;
`SECURITY.md` from the 9.x tags; the changelogs; the notes of the stable GitHub releases (v6.0.0 and v8.0.0 are
migration instructions); the examples from every stable tag (express, koa, next.js, later a Next.js application with
App Router and Pages Router scenarios); the npm version tables of the three packages. No new readers were needed. 359
documents, 1,053 excerpts.

- port `8833`; the Claude Code entry is `iron-session-docs`, address `http://127.0.0.1:8833/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-iron-session`, embedding model `bge-small`;
- the version is a line of the package: `version: "8"` keeps all of 8.x; the numbers of the three packages overlap, so
  the title of an excerpt says which package it belongs to; when no version is named, the prompt says to answer for
  the 8.x line, the most popular by npm downloads, and, where 6.x does it differently (`withIronSessionApiRoute`
  instead of `getIronSession`), for that line too;
- example question for the agent: `./df iron-session ask "How do I read the session in a Next.js Server Action?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/iron-session/README.md](instances/iron-session/README.md).

### jose

The documentation of jose — an npm package that implements JOSE (JWT, JWS, JWE, JWK, JWKS) on the Web Crypto API for
Node.js, browsers, Deno, Bun and edge — in English, stable versions only: `README.md`, `SECURITY.md` and the `docs/`
folder of the panva/jose repository at each of the 264 stable tags v0.9.0–v6.2.12 (including the first name,
@panva/jose; the reference of 1.x–2.x is a single `docs/README.md`, that of 3.x–6.x is TypeDoc); the changelog; the 35
release notes that add to the changelog (the other 222 repeat it word for word); the npm version tables of jose and
@panva/jose. The new reader `ghdocs-history-typedoc` (module `ghtypedoc`) turns the subheadings of TypeDoc members
("Parameters", "Returns") into labels inside the section and cuts out the identical service sections ("💗 Help the
project", "Defined in"). 7,301 documents, 8,413 excerpts.

- port `8834`; the Claude Code entry is `jose-docs`, address `http://127.0.0.1:8834/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-jose`, embedding model `bge-small`; `families` merges the two sources of the `docs/` folder
  (3.x and the rest of the tags) into one family;
- the version is a line of jose: `version: "6"` keeps all of 6.x; when no version is named, the prompt says to answer
  for the 6.x line, the most popular by npm downloads, and to put the version number only in the `version` parameter,
  not in the text of the query;
- example question for the agent: `./df jose ask "How do I verify a JWT with a remote JWKS in jose?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/jose/README.md](instances/jose/README.md).

### next-themes

The documentation of next-themes — an npm package that switches the theme of a React application (light, dark, system,
custom ones) without a flash on load, with the Next.js App Router and Pages Router — in English, only the stable
versions 0.0.1–0.4.6: the README of every version from the npm packages (the README of 0.3.0, which the package does
not contain, comes from the tag v0.3.0), the types from the packages, 9 GitHub release notes (there is no changelog
file), the examples at every stable version (for the versions without a tag, from the last commit before the
publication to npm), the npm version tables. There is no separate documentation site. No new readers were needed. 71
documents, 198 excerpts.

- port `8835`; the Claude Code entry is `next-themes-docs`, address `http://127.0.0.1:8835/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-next-themes`, embedding model `bge-small`; `slug_rewrite` merges the README from the tag
  with the READMEs of the packages, and the `example/` folder of the early versions with `examples/example/`;
- the version is a line of two numbers (`version_line_depth: 2`): `version: "0.4"` keeps all of 0.4.x; when no version
  is named, the prompt says to answer for the 0.4.x line, the most popular by npm downloads;
- example question for the agent: `./df next-themes ask "How do I avoid the hydration mismatch with next-themes?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/next-themes/README.md](instances/next-themes/README.md).

### nuqs

The documentation of nuqs — an npm package that keeps React state in the address bar, with types (`useQueryState`,
`useQueryStates`, parsers, adapters for Next.js, React SPA, Remix, React Router and TanStack Router) — in English,
stable versions only: the site nuqs.dev (documentation and blog) from the 47ng/nuqs repository at every stable tag
1.15.0–2.10.2; the README of every stable version of nuqs and of its predecessor next-usequerystate 1.0–1.20; the
notes of the stable releases; the npm version tables of both packages. The new reader `ghdocs-history-nuqs` (module
`ghnuqs`) keeps, out of the pair `HumanContent`/`LLMContent`, the text version of the page, and turns the
`FeatureSupportMatrix` badge into the sentence "Introduced in nuqs X". 312 documents, 971 excerpts.

- port `8836`; the Claude Code entry is `nuqs-docs`, address `http://127.0.0.1:8836/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-nuqs`, embedding model `bge-small`;
- the version is a line of nuqs: `version: "2"` keeps all of 2.x, `"1"` keeps 1.x and next-usequerystate; when no
  version is named, the prompt says to answer for 2.x (98.5% of npm downloads) and to put the version number only in
  the `version` parameter;
- example question for the agent:
  `./df nuqs ask "How do I keep a page number in the URL with nuqs in the Next.js app router?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/nuqs/README.md](instances/nuqs/README.md).

### next-intl

The documentation of next-intl — the internationalisation library for Next.js (ICU messages, date and number
formatting, locale-based routing, the App Router and the Pages Router) — together with its core use-intl and the 4.x
packages icu-minify and next-intl-swc-plugin-extractor, in English, stable versions only: the site next-intl.dev
(documentation and blog) from the amannn/next-intl repository at every stable tag 1.2.0–4.14.9, although the
documentation folder moved four times over that period; the README of every stable version of the four packages; the
changelog 0.1.1–4.14.9; the npm version tables. The new reader `ghdocs-history-nextintl` (module `ghnextintl`) puts
the name of its file before a code block and labels the tabs. 1,121 documents, 2,987 excerpts.

- port `8837`; the Claude Code entry is `next-intl-docs`, address `http://127.0.0.1:8837/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-next-intl`, embedding model `bge-small`;
- the version is a line of next-intl: `version: "4"` keeps all of 4.x, `"3.22"` keeps 3.22.x; when no version is
  named, the prompt says to answer for 4.x (93.6% of npm downloads) and to put the version number only in the
  `version` parameter;
- example question for the agent:
  `./df next-intl ask "How do I set up next-intl with locale-based routing in the App Router?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/next-intl/README.md](instances/next-intl/README.md).

### mongodb

The MongoDB server documentation, in English: the Database Manual of every line from 2.2 to 9.0 — all the major and
minor ones, together with the rapid releases 5.1–5.3, 6.1–6.3, 7.1–7.3 and 8.3 (21 frozen branches and 4 folders of
the `mongodb/docs` monorepo), with the example tabs of all languages; mongosh 2.1 and 2.13; Database Tools 100.19. The
new reader `snooty-history` handles the Snooty rST format: the includes, `sharedinclude` from `10gen/docs-shared`, the
tabs in both notations, the YAML steps and the extracts of the old branches, the constants and substitutions, and the
object directives as headings. The raw store was seeded from a bare clone, and the corpus was built without the
network. 32,653 documents, 90,554 excerpts.

- port `8850`; the Claude Code entry is `mongodb-docs`, address `http://127.0.0.1:8850/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-mongodb`, embedding model `bge-small`;
- the version is a line of the server: `version: "4.4"` keeps the 4.4 manual; mongosh and Database Tools have their
  own numbering and carry a label: `"mongosh-2.13"`, `"database-tools-100.19"`;
- example question for the agent: `./df mongodb ask "How does insertMany behave with ordered: false?"`;
- the corpus and the raw store are in the archive;
- member of the Mongo family (section "Instance families"): start it together with `node-mongodb` and `mongoose`;
- more detail in [instances/mongodb/README.md](instances/mongodb/README.md).

### node-mongodb

The documentation of the official MongoDB driver for Node.js, in English: the site of every minor line 3.6–7.10 (48
branches of `mongodb/docs-node` and the monorepo), the code of `src/` with TSDoc (91 tags 4.0.0–8.0.0) and of `lib/`
with JSDoc (338 tags 0.6.8–3.7.4), the integration and unit tests of every stable release, `HISTORY.md` and the
release notes, the `bson` library (158 tags, the changelog, the releases), the npm registry and the READMEs of seven
packages, the `@types/mongodb` types from the tarball. 12,295 documents, 32,767 excerpts. For the driver 8.0.0 there
are the code, the tests and the release notes; the team has not published the site yet.

- port `8851`; the Claude Code entry is `node-mongodb-docs`, address `http://127.0.0.1:8851/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-node-mongodb`, embedding model `bge-small`;
- the version is a line of the documentation, `version: "6.17"`; the code, the tests and the changelog carry the full
  version of the tag (`"6.17.0"`), bson carries a prefix (`"bson-6.10"`), and the npm packages carry their name; when
  no version is named, the answer is for 7.x (49% of downloads) and 6.x (34%);
- example question for the agent: `./df node-mongodb ask "How do I resume a change stream after an error?"`;
- the corpus and the raw store are in the archive;
- member of the Mongo family (section "Instance families"): start it together with `mongodb` and `mongoose`;
- more detail in [instances/node-mongodb/README.md](instances/node-mongodb/README.md).

### mongoose

The Mongoose documentation, in English: `docs/*.md` of every stable release from 5.13.0 to 9.x (354 tags), the
snapshots of the site for 3.8.x and 4.x, the code of `lib/` with JSDoc, the types of `types/` and the tests of every
release (999 tags), `CHANGELOG.md` since 1.0.1 (a new reader, `changelog-slash-dated`, for the headings of the form
"9.11.2 / 2026-10-12"), the release notes, the npm registry and the README; the add-ons — `@nestjs/mongoose`,
Typegoose, mongodb-memory-server, connect-mongo, the plugins mongoose-autopopulate, mongoose-lean-virtuals,
mongoose-unique-validator, mongoose-paginate-v2 (the documentation, the code, the releases and npm for every release),
the `@types/mongoose` types. 18,058 documents, 48,158 excerpts.

- port `8852`; the Claude Code entry is `mongoose-docs`, address `http://127.0.0.1:8852/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-mongoose`, embedding model `bge-small`;
- the version is a full version of Mongoose (`version: "8.19.3"`) or a line (`"8.19"`); the add-ons carry the name of
  the package (`"typegoose-12"`, `"nestjs-11"`, `"memory-server-10"`); when no version is named, the answer is for 8.x
  (44% of downloads) and 9.x (34%);
- example question for the agent: `./df mongoose ask "How does populate work with nested paths?"`;
- the corpus and the raw store are in the archive;
- member of the Mongo family (section "Instance families"): start it together with `mongodb` and `node-mongodb`;
- more detail in [instances/mongoose/README.md](instances/mongoose/README.md).

### ollama

The Ollama documentation, in English: the whole site docs.ollama.com (the capabilities, the CLI, the Modelfile, the
context length, Linux/macOS/Windows/Docker, GPU support, the FAQ with the server variables, the integrations, the API
reference with the fields of every endpoint, the compatibility with OpenAI and Anthropic); from every stable tag of
ollama/ollama v0.0.1–v0.40.6 (263 tags) — the `docs/` folder with the old reference `api.md`, the README, the Go code
of `api/` and `envconfig/` with the tests, the release notes; the clients ollama-js and ollama-python — the code, the
tests, the examples and the releases of every stable tag, the README and the version tables from npm and PyPI. The
reader `ghcode-history` learned to split Go and Python files into sections (the field `outline` as a list of
languages); the site and the `docs/` folder are one family (`families`), and identical texts are merged. 1,710
documents, 5,693 excerpts.

- port `8854`; the Claude Code entry is `ollama-docs`, address `http://127.0.0.1:8854/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-ollama`, embedding model `bge-small`;
- the version is a line of Ollama (`version: "0.12"`); the clients carry the name of the package (`"ollama-js-0.6"`,
  `"ollama-python-0.5"`); the pages of the site have no versions and describe the current state;
- example question for the agent: `./df ollama ask "How do I unload a model right after a request with keep_alive?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/ollama/README.md](instances/ollama/README.md).

### jsonschema

The documentation of JSON Schema and Ajv, in English: the whole site json-schema.org (Understanding JSON Schema,
Learn, the release notes and the migration notes, the blog); the texts of the specifications draft-03…2020-12 (Core,
Validation, Hyper-Schema, Relative JSON Pointer, both editions of draft-07 and of 2020-12) and of the next release,
which is in development ("next", the main branch of json-schema-spec); the meta-schemas; the JSON Schema Test Suite;
the site ajv.js.org at every stable tag 7.0.0–8.20.0, the Ajv documentation before 7.0, the code and the tests of Ajv;
the README, the releases and the npm versions of Ajv and of the packages ajv-formats, ajv-errors, ajv-keywords,
ajv-i18n, ajv-cli, ajv-merge-patch, ajv-draft-04, json-schema-traverse; @types/json-schema. New here are the reader
`json-test-suite` (a group of tests is a section), the fields `jsonschema_org` and `vuepress` of the reader
`ghdocs-history`, and the field `version` of the reader `ietf-text`. 2,214 documents, 9,670 excerpts.

- port `8855`; the Claude Code entry is `jsonschema-docs`, address `http://127.0.0.1:8855/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-jsonschema`, embedding model `bge-small`;
- the version is the release of the specification, by name (`version: "2020-12"`, `"draft-07"`, `"next"`), for Ajv it
  is a line (`"8"`), and the other packages carry their name (`"ajv-formats-3"`); the pages of json-schema.org have no
  versions; when no release is named, the answer is for 2020-12 and says where draft-07 differs (`new Ajv()` validates
  against draft-07 specifically);
- example question for the agent:
  `./df jsonschema ask "How does unevaluatedProperties differ from additionalProperties?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/jsonschema/README.md](instances/jsonschema/README.md).

### opentelemetry

The OpenTelemetry documentation, in English: the whole site opentelemetry.io (the concepts, the pages of all
languages, zero-code, the Collector, the Operator and FaaS, the demo, the blog, the ecosystem registry); the
specification at every tag 0.1–1.61 with the OTEPs; the semantic conventions 1.21–1.44; the OTLP `.proto` files
0.3–1.11; opentelemetry-js at every release (the READMEs of the packages, the guides, the code with TSDoc, the tests,
the examples, the changelogs of four lines) and the archived opentelemetry-js-api; 78 packages of
opentelemetry-js-contrib, each at every release of its own (the documentation, the code, the tests, the changelog);
the Collector and the contrib Collector at every 0.x release (the READMEs of the components, `docs/`, the changelogs);
the declarative configuration, OpAMP, `@vercel/otel`, the npm registry of 22 key packages. New here are the readers
`ghcode-history-proto`, `changelog-otel` and `otel-registry`, the fields `otel_hugo` and `lead_comment` of the reader
`ghdocs-history`, and the tool `tools/seed_git_store.py` (it seeds the raw store from bare clones). 38,119 documents,
128,459 excerpts.

- port `8853`; the Claude Code entry is `opentelemetry-docs`, address `http://127.0.0.1:8853/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-opentelemetry`, embedding model `bge-small`;
- the version carries the name of the product: the stable line of the JS SDK is a bare number (`version: "2"`,
  `"2.12"`), the rest are `"api-1"`, `"experimental-0.223"`, `"spec-1.61"`, `"semconv-1.44"`, `"collector-0.163"`, and
  the contrib packages go by name (`"instrumentation-express-0"`); the pages of the site have no versions; when no
  version is named, the answer is for SDK 2.x (81–84% of downloads) and says where 1.x differs;
- example question for the agent:
  `./df opentelemetry ask "How does the BatchSpanProcessor behave when its queue is full?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/opentelemetry/README.md](instances/opentelemetry/README.md).

### libreoffice

The LibreOffice documentation, in English: all of the help at help.libreoffice.org for the final tag of every
line 3.3–26.8 (from `LibreOffice/help`: Writer, Calc with every function, Impress, Draw, Math, Base, Basic and
ScriptForge, the command-line parameters, the tables of conversion filters, the parameters of the CSV and PDF
filters); from `LibreOffice/core` of the same lines — the text of `soffice --help`, the declaration of every filter
and of every file type and the UNO API reference (the IDL of offapi and udkapi, from which api.libreoffice.org is
generated); the Developer's Guide and the release notes from the wiki; the security advisories; the conversion
wrappers libreoffice-convert, libreoffice-file-converter (npm), unoserver and unoconv (PyPI) — the README of every
version, the code, the tests, the changelogs. The new readers are `ghdocs-history-xhp` (`.xhp` pages with includes),
`ghcode-history-lo` (IDL with one member per section, the filters, `soffice --help`), `mediawiki-render` and
`html-details`; `tools/seed_git_store.py` knows them, and `--trees` stores the trees of the tags. 61,986 documents,
81,180 excerpts.

- port `8856`; the Claude Code entry is `libreoffice-docs`, address `http://127.0.0.1:8856/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-libreoffice`, embedding model `bge-small`;
- the version is a line of LibreOffice (`version: "26.2"`, `"7.6"`), and the wrappers carry their name
  (`"unoserver-3"`, `"libreoffice-convert-1.8"`); the security advisories and the Developer's Guide have no versions;
  when no version is named, the answer is for 26.8 ("fresh") and says where 26.2 ("still") differs;
- example question for the agent:
  `./df libreoffice ask "How do I convert DOCX to PDF headless with its own profile?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/libreoffice/README.md](instances/libreoffice/README.md).

### tesseract

The Tesseract OCR documentation, in English: the whole site tesseract-ocr.github.io/tessdoc (the command line,
recognition quality, language data and the list of languages, training for 3.x, 4.x and 5.x, C++ API examples, the
FAQ); from every stable tag of tesseract-ocr/tesseract 1.03–5.5.3 — the man pages (from 3.00 on), the README, the
public C/C++ API headers and the configuration files of `tessdata/configs`; the ChangeLog 1.0–5.5.0 and the releases;
tesstrain and the READMEs of tessdata, tessdata_best and tessdata_fast; the wrappers OCRmyPDF (the site
ocrmypdf.readthedocs.io at every tag v3.0–v17.13.0, the API, the release notes), tesseract.js and tesseract.js-core,
pytesseract, tesserocr and node-tesseract-ocr — their documentation, code, READMEs and the npm and PyPI version
tables. The new readers are `ghdocs-history-asciidoc` (man pages in AsciiDoc, where an option or a parameter becomes a
subsection), `ghdocs-history-myst` (a Sphinx site in MyST Markdown) and `changelog-tesseract`. 1,662 documents, 5,704
excerpts.

- port `8858`; the Claude Code entry is `tesseract-docs`, address `http://127.0.0.1:8858/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-tesseract`, embedding model `bge-small`;
- the version is a Tesseract line (`version: "5.5"`, `"4.1"`), and the wrappers take the package name
  (`"ocrmypdf-17"`, `"tesseract.js-6"`, `"pytesseract-0.3"`); the tessdoc site has no versions; when no version is
  named, the answer is for the newest one;
- example question for the agent: `./df tesseract ask "How do I OCR Ukrainian text to TSV with --psm 6?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/tesseract/README.md](instances/tesseract/README.md).

### doc-tools

The documentation of file tools, in English: poppler (the man pages of pdfinfo, pdftotext, pdftoppm, pdftocairo,
pdfimages, pdffonts, pdfseparate, pdfunite, pdfsig, pdftohtml, pdftops, pdfdetach and pdfattach for every stable
release 0.5–26.10 from gitlab.freedesktop.org, NEWS, the API reference for glib, Qt5, Qt6 and C++), librsvg and
`rsvg-convert`, `file` and libmagic (file(1), magic(5), libmagic(3) 3.27–5.48, the ChangeLog, the Magdir rules),
ImageMagick 6 and 7 (the `www/` site of every line 6.9.4–7.1.2 with the MagickCore and MagickWand API, the current
site, the man pages, `policy.xml` and `delegates.xml`, the ChangeLog), img2pdf, Ghostscript 6.0–10.08, qpdf and
pikepdf, ExifTool (exiftool.org with the tag tables of every production release), resvg and CairoSVG; the npm wrappers
(node-poppler, pdf2pic, gm, magick-wasm, file-type, mmmagic, wasmagic, resvg-js, exiftool-vendored) and the PyPI
wrappers (pdf2image, python-poppler, pdftotext, Wand, python-magic, file-magic, PyExifTool, ghostscript) — their
READMEs, documentation, code, changelogs and version tables; the man pages of all these tools in Ubuntu 22.04, 24.04
and 26.04. The new readers are `gitlab-history` (the tag history of a project on GitLab), `ghdocs-history-html` (a
site in HTML taken from tags), `changelog-regex` (a changelog of any format, read by a regular expression) and an mdoc
converter for `ghdocs-history-roff` (an option becomes a subsection). 17,963 documents, 63,582 excerpts.

- port `8857`; the Claude Code entry is `doc-tools-docs`, address `http://127.0.0.1:8857/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-doc-tools`, embedding model `bge-small`;
- the version always carries the name of the tool (`version: "poppler-24.02"`, `"imagemagick-7.1"`,
  `"ghostscript-10.08"`, `"file-5.45"`), the wrappers take the package name (`"node-poppler-11"`, `"pdf2image-1.17"`)
  and the Ubuntu pages take the Ubuntu release (`"ubuntu-24.04"`); the poppler API has no versions; when no version is
  named, the answer is for the newest one;
- example question for the agent:
  `./df doc-tools ask "How do I render page 1 of a PDF to PNG at 150 dpi with pdftoppm?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/doc-tools/README.md](instances/doc-tools/README.md).

### gvisor

The documentation of gVisor, an application kernel for containers, and of its OCI runtime `runsc`, in English: the
gvisor.dev/docs pages from the `g3doc` folder (installation, Docker, Kubernetes, containerd and CRI-O, the systrap and
KVM platforms, networking, the file system with overlay and directfs, GPU with nvproxy, TPU, checkpoint/restore,
observability, Runtime Monitoring, the architecture guide) and the root files of google/gvisor at every release
20190304.1–20261012.0 (283 weekly tags); the flags and subcommands of `runsc` from the code of `runsc/config` and
`runsc/cmd` at the same releases; the gvisor.dev pages outside the documentation (the system call tables for
linux/amd64 and linux/arm64, application compatibility, the history of vulnerabilities, the blog 2019–2026); the
archived site of 2019–2020 and the archived gvisor-containerd-shim 0.0.1–0.0.4; the release notes from 20260817.0 on;
the `runsc` package in APT; the netstack reference (`pkg/tcpip` and its subpackages, `pkg/buffer`) on pkg.go.dev. The
new readers are `sitemap-html-rel` (a sitemap whose paths have no host), `ghdocs-history-jekyll` and
`ghdocs-history-toml` (wrappers over `ghdocs-history` for the leftovers of Jekyll and for the TOML front matter of a
Hugo site), `apt-packages` (the index of an APT repository) and `pkgsite` (the reference of Go packages from
pkg.go.dev). 1,219 documents, 5,792 excerpts.

- port `8859`; the Claude Code entry is `gvisor-docs`, address `http://127.0.0.1:8859/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-gvisor`, embedding model `bge-small`;
- the version is the release date (`version: "20261012.0"` or the whole date `"20261012"`; the year and the `release-`
  prefix find nothing), and the archived shim is `"containerd-shim-0.0.4"`; the gvisor.dev pages outside `g3doc`, the
  archived site and netstack are searched without a version; when no version is named, the answer is for the newest
  one;
- example question for the agent: `./df gvisor ask "How do I run a Docker container with runsc on the KVM platform?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/gvisor/README.md](instances/gvisor/README.md).

### nvidia-container-toolkit

The NVIDIA Container Toolkit documentation, in English — how containers get NVIDIA GPUs: the docs.nvidia.com site of
every published version 1.6.0–1.20.1 (35 folders: installation through apt, dnf and zypper, configuring Docker,
containerd, CRI-O and Podman through `nvidia-ctk runtime configure`, the variables `NVIDIA_VISIBLE_DEVICES` and
`NVIDIA_DRIVER_CAPABILITIES`, CDI and the `nvidia-cdi-refresh` service, the architecture, troubleshooting, the release
notes); the README, CONTRIBUTING and the READMEs of the commands `nvidia-ctk`, `nvidia-container-runtime` and
`nvidia-cdi-hook` at every stable tag v1.0.5–v1.20.1, the CHANGELOG and the releases; the code of the commands with
their urfave/cli flags at the same tags; the Go code and the tests of v1.20.1; the README of `nvidia-container-cli`,
the changelog and the releases of libnvidia-container; the archived nvidia-docker 1.0–2.14 and
nvidia-container-runtime 3.0–3.14; the Container Device Interface specification (SPEC.md, README and TUTORIAL at the
tags v0.3.0–v1.1.1); seven packages of the APT repository with all their versions; the public Go packages
(`pkg/nvcdi`, `pkg/config`…) on pkg.go.dev. The new readers are `sphinx-html` (a Sphinx site in HTML with a folder for
every version), `changelog-prerelease` (a changelog in which the changes of a stable release are written under its
`-rc`) and `apt-packages-versions` (an APT index with all the versions of a package). 1,092 documents, 4,439 excerpts.

- port `8861`; the Claude Code entry is `nvidia-container-toolkit-docs`, address `http://127.0.0.1:8861/mcp`; the
  tools are `search_docs` and `read_section`;
- Qdrant collection `docs-nvidia-container-toolkit`, embedding model `bge-small`;
- the version follows the numbering that the toolkit and libnvidia-container share (`version: "1.20.1"` or the line
  `"1.17"`), and products with their own numbering take a label (`"nvidia-docker-2.14.0"`,
  `"nvidia-container-runtime-3.14.0"`, `"cdi-1.1.1"`); when no version is named, the answer is for the newest one;
- example question for the agent: `./df nvidia-container-toolkit ask "How do I configure containerd to use the NVIDIA
  runtime with nvidia-ctk?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/nvidia-container-toolkit/README.md](instances/nvidia-container-toolkit/README.md).

### anthropic-api

The Anthropic API documentation, in English — calling the Claude models (Haiku, Sonnet, Opus, Fable) through the
Messages API and the official SDKs: the whole site platform.claude.com/docs (the models, each with a page of its own,
pricing, limits, errors, versions and beta headers, the Messages API, streaming, thinking and effort, tool use and
server tools, prompt caching, batch processing, files, structured outputs, MCP, Agent Skills, Managed Agents, the
Admin API, the cloud platforms Bedrock, Vertex AI, Microsoft Foundry and Claude Platform on AWS, prompt engineering,
the changelogs and the system prompts, the HTTP API reference); the API reference in its Python SDK and TypeScript SDK
editions; the README, `api.md`, the helpers and MIGRATION from every stable tag of the TypeScript SDK
(v0.2.1–sdk-v0.135.0), the Python SDK (v0.2.1–v1.15.0), the Go, Ruby and C# SDKs and the `ant` CLI, with their release
notes; the code and the examples of the TypeScript SDK 0.135.0 and the Python SDK 1.15.0; the version tables and the
READMEs of `@anthropic-ai/sdk` and of the wrappers bedrock, vertex, foundry, aws and google-cloud on npm, and of
`anthropic` on PyPI; the recipes of claude-cookbooks. The new readers are `md-index` (a table of contents in markdown
with links to `.md` files, including nested links and links that start from the site root) and `ghdocs-history-ipynb`
(a wrapper over `ghdocs-history` that turns Jupyter notebooks into markdown). 6,316 documents, 92,404 excerpts.

- port `8860`; the Claude Code entry is `anthropic-api-docs`, address `http://127.0.0.1:8860/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-anthropic-api`, embedding model `bge-small`;
- the version carries the name of the SDK (`version: "python-1.15"`, `"typescript-0.135.0"`, `"go-1.82"`,
  `"bedrock-sdk-0.35"`); the site pages, the API reference and the cookbooks are searched without a version; when no
  version is named, the answer is for the newest one;
- example question for the agent: `./df anthropic-api ask "What does claude-haiku-5-5 cost per MTok, and what is its
  context window?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/anthropic-api/README.md](instances/anthropic-api/README.md).

### stripe

The Stripe documentation, in English — for financial transactions in our programs: the whole site docs.stripe.com (the
guides with every integration variant — Checkout, Elements, mobile for iOS and Android, Direct API — and with server
examples in seven languages: Node.js, Python, Go, Ruby, Java, .NET and the Stripe CLI; the API reference; the API
changelog of every version from `2011-06-21` to `2026-08-26.dahlia`; the Stripe.js reference); the full OpenAPI
specification v1 and v2 — one resource per document and one object per document, with the field types and the enum
lists; the README and MIGRATING from every stable tag of stripe-node (0.0.2–23.0.0), Stripe.js, React Stripe.js, React
Native and Connect.js, and from the last tag of every minor line of the Python, Go, Ruby, Java, .NET, PHP, CLI, iOS
and Android SDKs; the release notes of all fifteen repositories; the code of the newest JS SDKs; the version tables
from npm, PyPI, RubyGems, Packagist, NuGet, Maven and CocoaPods. The new readers are `stripe-md` (the markdown twins
of the pages: the code of every language is gathered through `?lang=` into one document, and a list of variants is
expanded into the variants), `openapi-stripe` (a specification without tags), `ghraw-history` (known files from every
tag through raw.githubusercontent.com, without asking the API for trees) and `pkg-registry` (the version tables of
RubyGems, Packagist, NuGet, Maven and CocoaPods). 14,499 documents, 113,886 excerpts.

- port `8863`; the Claude Code entry is `stripe-docs`, address `http://127.0.0.1:8863/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-stripe`, embedding model `bge-small`;
- the version carries the name of the SDK (`version: "node-23.0"`, `"python-16.0"`, `"go-87.0"`) or of the API version
  (`"api-2025-03-31.basil"`); the guides of the site are searched without a version; when no version is named, the
  answer is for the newest one;
- example question for the agent: `./df stripe ask "How do I pass an amount in JPY to the PaymentIntents API, and what
  is the minimum charge?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/stripe/README.md](instances/stripe/README.md).

### aspnetcore

The documentation of ASP.NET Core and of classic ASP.NET, in English, every stable major and minor version: the site
learn.microsoft.com/aspnet/core in every edition 1.0–10.0 (3.1–10.0 from the `main` branch, the older ones from
historical commits of dotnet/AspNetCore.Docs) and the site of classic ASP.NET (Web Forms, MVC, Web API, Web Pages,
SignalR 2, Identity, OWIN/Katana); the API reference of every line of ASP.NET Core 1.0–10.0 and of the classic MVC
4.0–5.3, Web API 4.0–5.3, Web Pages 2.0–3.3, SignalR 1.0–2.4, Identity 1.0–2.2, Katana 2.0–4.2 and System.Web 4.8.1 —
from the XML documentation of the NuGet packages; the versions, dependencies and READMEs of 283 NuGet packages and
five npm packages; the markdown of dotnet/aspnetcore at ten tags 2.1–10.0; the API diffs 3.0–10.0, the release notes
of .NET 9 and 10 and the GitHub releases. The new readers are `docfx` (the source of the Learn site: monikers,
includes, code samples from neighbouring repositories, `xref`, tabs and zones), `nuget-xmldoc` (an API reference from
the XML documentation of a package) and `nuget-package` (the NuGet registry). 56,153 documents, 126,194 excerpts.

- port `8862`; the Claude Code entry is `aspnetcore-docs`, address `http://127.0.0.1:8862/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-aspnetcore`, embedding model `bge-small`;
- the version is a bare number for ASP.NET Core (`version: "8.0"`) and carries the product name for classic ASP.NET
  (`"mvc-5.2"`, `"signalr-2.4"`, `"netfx-4.8.1"`); the guides of classic SignalR, MVC and Web API take their version
  from the folder (`older-versions*` holds the old releases), and the rest of the pages of the classic site are
  searched without a version; when no version is named, the answer is for the newest one;
- example question for the agent:
  `./df aspnetcore ask "How do I configure a fixed window rate limiter in ASP.NET Core 8?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/aspnetcore/README.md](instances/aspnetcore/README.md).

### sqlserver

The documentation of Microsoft SQL Server and Azure SQL, in English: the site learn.microsoft.com/sql in every edition
— SQL Server 2017, 2019, 2022 and 2025 together with SQL Server on Linux, SQL Server 2016 from the last commit before
its moniker was cut out, and the same pages for Azure SQL Database, Managed Instance, Synapse, Fabric Data Warehouse
and SQL database in Fabric (T-SQL, the database engine, backups, availability groups, security, Linux and containers,
drivers, SSMS, SSRS, SSIS, MDX/DMX, SSMA); learn.microsoft.com/azure/azure-sql in three editions and /data-migration;
the support articles of learn.microsoft.com/troubleshoot/sql; the Books Online archive of SQL Server 2014, 2012, 2008
R2, 2008 and 2005 from previous-versions; the packages `mssql` and `tedious` (the README of every stable version),
`Microsoft.Data.SqlClient`, `mssql-python` and `mssql-jdbc`; the tags of the image `mcr.microsoft.com/mssql/server`;
sql-server-samples; the changelogs and releases of go-sqlcmd, DacFx, SqlClient, mssql-jdbc, mssql-python, node-mssql,
tedious and the MSSQL extension for VS Code. The new readers are `learn-archive` (the previous-versions archive, which
survives only as pages) and `registry-tags` (the tags of an image from an OCI registry); `docfx` learned monikers
without a number (`sql-server-ver16`, `azuresqldb-current`), together with the folder monikers from docfx.json. The
vectors are computed on the GPU (the venv of this instance has `fastembed-gpu`). 159,532 documents, 353,420 excerpts.

- port `8864`; the Claude Code entry is `sqlserver-docs`, address `http://127.0.0.1:8864/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-sqlserver`, embedding model `bge-small`;
- the version is the year of SQL Server (`version: "2022"`, `"2008 R2"`), the name of a cloud product
  (`"azure-sql-database"`, `"fabric-sql-database"`) or a driver or tool with its name (`"mssql-12.7"`,
  `"sqlclient-7.1"`, `"jdbc-13.6"`); the support articles, data-migration and the samples are searched without a
  version; when no version is named, the answer is for SQL Server 2025;
- example question for the agent: `./df sqlserver ask "How do I restore a database to a point in time with RESTORE LOG
  STOPAT?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/sqlserver/README.md](instances/sqlserver/README.md).

### entityframework

The Entity Framework documentation, in English, every stable major and minor version: the site learn.microsoft.com/ef
for EF Core 1.0–10.0 (snapshots of dotnet/EntityFramework.Docs taken a week after every release — the docset has no
monikers — and the current `main` branch) and for EF6 (6.3–6.5 and the current version); the API reference of every
line of EF Core 1.0–10.0 (with the specification tests) and of Entity Framework 4.2–6.5, from the XML documentation of
the NuGet packages; the versions, dependencies and READMEs of 27 EF Core packages with `dotnet-ef`, of the
EntityFramework packages 4.1–6.5 and of 62 provider packages from the official EF Core and EF6 lists (Npgsql, Pomelo,
MySQL, Oracle, MongoDB, Couchbase, KEFCore, Firebird, IBM, Jet, Spanner, YDB, DuckDB, Devart and others); the API
reference of the providers that ship XML; the code and tests of dotnet/efcore at the last release of every line and of
dotnet/ef6 6.0–6.5; the GitHub releases; the documentation of npgsql.org/efcore and mongodb.com/docs/entity-framework,
the READMEs and changelogs of the providers. The reader `ghcode-history` learned to split C# into types and members
(`outline: ["csharp"]`), `nuget-package` learned to take the SemVer 2.0 registry (`registration: "gz-semver2"`), and
`snooty-history` learned a name prefix (`name_prefix`). The vectors are computed on the GPU. 66,635 documents, 346,092
excerpts.

- port `8865`; the Claude Code entry is `entityframework-docs`, address `http://127.0.0.1:8865/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-entityframework`, embedding model `bge-small`;
- the version is a bare number for EF Core (`version: "8.0"`), takes `ef-` for classic Entity Framework (`"ef-6.5"`,
  `"ef-4.3"`) and takes the name of a provider for that provider's own numbering (`"npgsql-10.0"`, `"pomelo-9.0"`,
  `"mongodb-9.1"`); provider READMEs and documentation that have no version are searched without one; when no version
  is named, the answer is for EF Core 10.0;
- the server holds about 5.6 GB in memory and builds the word index in about a minute: two thirds of the excerpts are
  the code and tests of efcore;
- example question for the agent: `./df entityframework ask "How do I update many rows with ExecuteUpdateAsync in EF
  Core 8?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/entityframework/README.md](instances/entityframework/README.md).

### testcontainers-dotnet

The Testcontainers for .NET documentation, in English, every stable version 0.0.4–4.16.0: the site
dotnet.testcontainers.org at each of the 32 tags 2.2.0–4.16.0 (the `docs/` folder of the repository, with the examples
that the site inserts from the tests) and the README, which was the documentation before the site existed
(0.0.4–2.1.0, when the library was called DotNet.Testcontainers); the API reference of the core and of the modules for
every minor line 2.2–4.16, from the XML documentation of the NuGet packages; the versions, dependencies and READMEs of
the 69 packages of the owner Testcontainers (the core, Xunit, XunitV3, 66 modules) and of DotNet.Testcontainers; the
code, tests and examples of the repository at the last tag of every minor line; 48 GitHub releases. Together with it
comes Docker.DotNet.Enhanced, the Docker Engine API client that the core is built on: eight NuGet packages, the API
reference 4.2–4.3, the README with the table of Docker API versions, the code, tests and releases of the lines
3.125–4.3. The reader `site-history` learned `--8<--` includes with named sections (`snippet_sections`) and links to
the pages of the site (`site`), `nuget-xmldoc` learned links to nuget.org (`link: "nuget"`), `nuget-package` learned
to cut off another author's old versions (`since`), and `ghcode-history` learned C# code indented by two spaces
(`outline_indent: "auto"`). The vectors are computed on the GPU. 17,270 documents, 26,851 excerpts.

- port `8867`; the Claude Code entry is `testcontainers-dotnet-docs`, address `http://127.0.0.1:8867/mcp`; the tools
  are `search_docs` and `read_section`;
- Qdrant collection `docs-testcontainers-dotnet`, embedding model `bge-small`;
- the version is the exact number of a release or a line (`version: "4.16"`, `"4.8.1"`, `"4"`); Docker.DotNet.Enhanced
  takes the label `docker-dotnet-` (`"docker-dotnet-4.3"`); when no version is named, the answer is for Testcontainers
  4.16.0;
- Testcontainers 0.0.1–0.0.2.107 on NuGet is a package by another author under the same identifier, and it is not
  taken;
- example question for the agent: `./df testcontainers-dotnet ask "How do I wait until a container's HTTP endpoint
  returns 200 in Testcontainers for .NET?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/testcontainers-dotnet/README.md](instances/testcontainers-dotnet/README.md).

### dotnet

The .NET 1.0–10.0 documentation, in English, every stable major and minor version: the site learn.microsoft.com/dotnet
(snapshots of dotnet/docs taken a week after every release — the docset has no monikers — and the current `main`
branch: what's new, the `dotnet` CLI, breaking changes, diagnostics and built-in metrics, deployment, fundamentals,
F#, Visual Basic, .NET Framework, architecture, AI, Orleans; the `docs/csharp/` folder is in the instance `csharp`);
the breaking changes of the Visual Basic and Razor compilers by .NET version and the Visual Basic specification; the
API reference from dotnet/dotnet-api-docs (ECMA XML with C# examples and "Applies to") and from the XML documentation
of the packages Microsoft.NETCore.App 2.0–10.0 and Microsoft.Extensions.* (every stable minor line of 123
identifiers); the release metadata of dotnet/core (the lines, the support phase and the end of support, CVEs, the
versions of the runtime, the SDK, C# and ASP.NET Core) and the release notes; the documentation of dotnet/runtime and
dotnet/sdk. The new readers are `ecma-xml` and `dotnet-releases`; `docfx` got `tilde_root`, `snippet_prefix` and
`quote_paths`, and `ghdocs` got the tree of a single folder. The code samples of the snapshots 1.1–3.1 come from
dotnet/samples at the commit of the snapshot's day; there are 1,880 `slug_rewrite` rules for renamed pages. The
vectors are computed on the GPU. 253,774 documents, 503,464 excerpts (before 22 October 2026, with C#, there were
274,390 and 541,504).

- **The documentation of the C# language is not here**: the language reference and guide, the standard ECMA-334, the
  feature specifications and the documentation of the Roslyn compiler are in the instance `csharp` (server
  `csharp-docs`, port 8878); here C# appears only as the language of the examples in the API reference;
- port `8866`; the Claude Code entry is `dotnet-docs`, address `http://127.0.0.1:8866/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-dotnet`, embedding model `bge-small`;
- the version is a bare number for .NET (`version: "8.0"`, and `"8.0.5"` for a release), the monthly minors of the
  dotnet/extensions packages (`"9.5"`, `"10.11"`), and the package name for a package's own numbering (`"azure-1.14"`,
  `"ml-5.0"`); the documentation of runtime and sdk and the Visual Basic specification are searched without a version;
  when no version is named, the answer is for .NET 10.0;
- the server holds about 7 GB in memory and builds the word index from the cache in about a minute;
- example question for the agent:
  `./df dotnet ask "How do I validate options at startup with ValidateOnStart in .NET 8?"`;
- the corpus, the excerpt cache and the raw store are local only, as in `patterns`: the passport and the cache outgrow
  GitHub's limit of 100 MiB; the archive is `C:\Distr\dotnet-corpus-2026-10-22.tar.gz`;
- more detail in [instances/dotnet/README.md](instances/dotnet/README.md).

### typeorm

The TypeORM documentation, in English, every stable version 0.0.1–1.1.2: the site typeorm.io 1.0.0–1.1.2,
v0.typeorm.io 0.3.25–0.3.31 and the flat folder `docs/*.md` 0.1.0–0.3.24 — all from the tags of the repository
typeorm/typeorm, because the site keeps only the newest version of every line (entities and columns, relations,
`DataSource` and the options of every driver, `EntityManager` and `Repository`, the `find` options, QueryBuilder,
migrations and the CLI, transactions, the 1.0 notes and the migration from 0.3); the README of the typeorm package for
every stable version, `CHANGELOG.md`, the GitHub releases; the `src/` code with JSDoc and the tests of every stable
tag 0.0.2–1.1.2; `@typeorm/codemod` (code transformation 0.3 → 1.0) and `@typeorm/legacy-naming-strategies`; the npm
registry of the three packages. The new reader `ghdocs-history-typeorm` labels the database tabs `<DatabaseTabs>` and
removes the table of contents of the flat pages; `ghcode-history-ts` got the fields `indent` and `join_same` (code
indented by four spaces, overloads together with their implementation), and `changelog-regex` got the group `w` (one
entry for two versions). 19,759 documents, 54,916 excerpts, 94% of them code and tests; the vectors are computed on
the CPU.

- port `8868`; the Claude Code entry is `typeorm-docs`, address `http://127.0.0.1:8868/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-typeorm`, embedding model `bge-small`;
- the version is a line or a release (`version: "0.3"`, `"1.1"`, `"0.2.45"`); `@typeorm/codemod` takes the label
  `codemod-` (`"codemod-1.0.3"`) and legacy-naming-strategies takes `legacy-naming-strategies-`; when no version is
  named, the answer is for both lines, 0.3 (0.3.31, 78% of npm downloads) and 1.1 (1.1.2), together with what 1.0
  changed between them;
- a query for a documentation page should carry the name of the page's topic next to the identifiers ("Column options
  nullable default"): identifiers alone bring back mostly code and tests;
- example question for the agent: `./df typeorm ask "How do I define a many-to-one relation with a custom join column
  in TypeORM 0.3?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/typeorm/README.md](instances/typeorm/README.md).

### dotnet-testing

The documentation of the libraries for testing .NET applications, in English, every stable major and minor version:
xUnit.net (v2 and v3, the analysers, the Visual Studio adapter), NUnit (3–5 and NUnit 2.2–2.6, the adapter, the
analysers, the console and the engine), bUnit, FluentAssertions with FluentAssertions.Json, Shouldly, Moq, NSubstitute
with NSubstitute.Analyzers, AngleSharp with all its official packages (Css, Js, Xml, XPath, Io, Wasm, Renderer,
Wrappers, Diffing; `MarkupMatches` of bUnit is built on Diffing) and Respawn. The sites xunit.net and docs.nunit.org
are in their current state (they have no tags), bunit.dev is at the last tag of each of its 54 minor lines,
fluentassertions.com, docs.shouldly.org, nsubstitute.github.io and the AngleSharp documentation come from every stable
tag, and there is the Moq wiki; the README of every library from every stable tag, the changelogs and the releases;
the API reference of every minor line from the XML documentation of the NuGet packages; the versions, dependencies and
READMEs of 73 packages; the code and tests of the main libraries at the last tag of every major line (the add-ons,
analysers, adapters and console of NUnit come without code, with their documentation and releases). The new reader is
`ghdocs-history-kramdown` (Jekyll markup, kramdown and mdsnippets, includes from YAML data); `docfx` got `title_from`,
`ghdocs-history-html` got `title_heading`, `ghcode-history` got `outline_tabs` for code indented with tabs, and the
search got the field `demote`, which moves code tests five places below the documentation. The vectors are computed on
the GPU (the first half of the first stage was computed on the CPU). 81,241 documents, 149,944 excerpts.

- port `8870`; the Claude Code entry is `dotnet-testing-docs`, address `http://127.0.0.1:8870/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-dotnet-testing`, embedding model `bge-small`;
- the version carries the product name: `version: "nunit-3.13"`, `"xunit-2.9"`, `"xunit-v3-3.2"`,
  `"fluentassertions-6"`, `"moq-4.20"`; when no version is named, the answer is for the most downloaded one (xUnit.net
  2.4.1, NUnit 3.13.3, bUnit 2.7.2 and 1.40.0, FluentAssertions 6.12.0, Shouldly 4.3.0, Moq 4.20.72, NSubstitute
  5.3.0, AngleSharp 0.17.1, Respawn 6.2.1);
- example question for the agent: `./df dotnet-testing ask "How do I share a fixture between test classes with
  ICollectionFixture in xUnit.net v3?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/dotnet-testing/README.md](instances/dotnet-testing/README.md).

### nuget

The documentation of NuGet, the .NET package manager, in English: the pages of learn.microsoft.com/nuget (the guides,
the reference for `nuget.exe`, `dotnet nuget`, `.nuspec`, `nuget.config` and `PackageReference`, the `NU…` errors and
warnings, the Server API section of the V3 protocol, the release notes 1.1–7.10), the README and `docs/` of the
repository NuGet.Client at every stable release 4.0.0–7.9.0, its code and tests at the last release of every major
line (4.9.7, 5.11.7, 6.14.3, 7.9.0), the design specifications of NuGet/Home, the documentation and releases of
NuGetGallery, 52 packages of the owner `nuget` on nuget.org with every stable version, and the API reference from the
XML documentation of the client libraries `NuGet.*` for every minor line. The commit of every NuGet.Client release is
taken from the nuspec of its package (the build tags have four parts, and the highest one is not always a release).
The vectors are computed on the GPU. 30,366 documents, 61,656 excerpts.

- port `8869`; the Claude Code entry is `nuget-docs`, address `http://127.0.0.1:8869/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-nuget`, embedding model `bge-small`;
- the version is a NuGet release (`version: "7.9"`, `"6"`), and products with their own numbering carry a label
  (`"vs-17.14"`, `"mcp-1.4"`, `"gallery-2024.12"`); when no version is named, the answer is for the most downloaded
  one: the client `nuget.exe` 7.6.0, the libraries NuGet.Packaging and NuGet.Protocol 6.11.0;
- the pages of learn.microsoft.com, the Home specifications and the NuGetGallery documentation have no versions: a
  question about a particular release should be searched both with the version and without it; the API reference
  exists for the lines 3.2–6.4 and 6.12–7.9;
- example question for the agent: `./df nuget ask "How do I enable Central Package Management and override a version
  for one project?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/nuget/README.md](instances/nuget/README.md).

### passport

The Passport.js documentation, in English, every stable version: the package passport 0.1.0–0.7.0 (33 releases) and
thirteen strategy packages — passport-local, passport-jwt, passport-oauth2, passport-google-oauth20, passport-github2,
passport-facebook, passport-http-bearer, passport-openidconnect, passport-saml (up to 3.2.4), passport-azure-ad,
passport-twitter, passport-discord and passport-strategy (the base class of a strategy). The official site
passportjs.org is a single snapshot, recorded under 0.7.0 (the concepts, the guides "username and password", Google,
email with a link and Auth0, the normalised profile); the README of every stable version (for versions published to
npm without a README, it comes from the tag); the changelogs; the migration guides of passport-jwt; the code of `lib/`
and `src/` and the tests of `test/` at every stable tag of the fourteen repositories (for versions without a tag, at
the publication commit); the npm registry with the Node requirements. No new readers were needed. 1,401 documents,
5,418 excerpts, 79% of them code and tests; the vectors are computed on the GPU.

- port `8871`; the Claude Code entry is `passport-docs`, address `http://127.0.0.1:8871/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-passport`, embedding model `bge-small`;
- the version is a line of two numbers (`version: "0.7"`, `"0.6"`, `"4.0"`); the numbers of the fourteen packages
  overlap (almost every strategy has a 1.0.0, and "0.7" also takes the old passport-saml 0.7.x), so the query names
  the package, and the title of a document shows whose it is; when no version of passport is named, the answer is for
  0.7 (77% of npm downloads in the week before 19 October 2026), and where 0.5 or 0.6 works differently, for them as
  well (`req.logout` with a mandatory callback since 0.6);
- not included: Express, express-session, NestJS, other strategies (passport-apple, passport-auth0, passport-steam…),
  `@node-saml/passport-saml` (the successor of passport-saml from version 4 on), and OAuth, OpenID Connect and JWT as
  specifications;
- example question for the agent: `./df passport ask "How do I log out with req.logout in passport 0.7, and why does
  it need a callback?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/passport/README.md](instances/passport/README.md).

### rxjs

The RxJS documentation, in English, every stable version of the package rxjs 5.0.0–7.8.2 (70 releases, 22 minor
lines). The official sites rxjs.dev (a snapshot of 7.8.2: the guides, the deprecated features and the 6→7 changes, an
API reference of 365 pages) and v6.rxjs.dev (a snapshot of 6.6.7); the README of every stable version; the changelog
5.0.0–7.8.2; the documentation from the tags of the repository ReactiveX/rxjs (`doc/`, `docs_app/content`,
`MIGRATION.md`, `CONTRIBUTING.md`); the code of `src/` and the tests of `spec/` and `spec-dtslint/` at every stable
tag; the npm registry with the Node requirements. The sites are single-page Angular applications and their text is
stored as JSON: the reader `aio-json` (`engine/readers/aiojson.py`) was added for this. 5,196 documents, 23,924
excerpts, 86% of them code and tests; the vectors are computed on the GPU.

- port `8872`; the Claude Code entry is `rxjs-docs`, address `http://127.0.0.1:8872/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-rxjs`, embedding model `bge-small`;
- the version is a line of two numbers (`version: "7.8"`, `"6.6"`, `"5.5"`); when no version is named, the answer is
  for 7.8 (81% of npm downloads in the week before 20 October 2026), and where 6.x differs (the import from
  `rxjs/operators`, deprecated arguments and operators), the model gives both ways; each site is a single snapshot
  (rxjs.dev is 7.8.2, v6.rxjs.dev is 6.6.7), and the other versions come from the tags;
- not included: Angular, NgRx, redux-observable, `rxjs-compat`, RxJS 8 and 9 (pre-releases only), the other ReactiveX
  languages;
- example question for the agent: `./df rxjs ask "How do I replace toPromise with firstValueFrom, and since which
  version is it deprecated?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/rxjs/README.md](instances/rxjs/README.md).

### bcrypt

The documentation of bcrypt password hashing for Node.js — of two npm packages at every stable version: `bcrypt`
(kelektiv/node.bcrypt.js, a binding to an implementation in C++; 53 releases, 0.1.2–6.0.0) and `bcryptjs`
(dcodeIO/bcrypt.js, the same algorithm in pure JavaScript with no native module; 30 releases, 0.1.0–3.0.3). The corpus
holds the README of every version of both packages, the TypeScript types of `bcryptjs`, the changelog and the security
policy of `bcrypt`, the GitHub releases, the wikis of both repositories (five pages of `bcrypt` — Installation
Instructions, Frequently Asked Questions, Security Issues and Concerns, Windows Support, bcrypt vs bcrypt.js — and the
Benchmark page of `bcryptjs`) and the npm registry with the Node requirements (`engines`). The packages have no
official site (their home page leads to GitHub). 144 documents, 407 excerpts; no new readers were needed.

- port `8873`; the Claude Code entry is `bcrypt-docs`, address `http://127.0.0.1:8873/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-bcrypt`, embedding model `bge-small`;
- the version is a line of one number (`version: "6"`) or of two (`"5.1"`); the versions of `bcryptjs` carry a label,
  because lines 1, 2 and 3 exist in both packages: `"bcryptjs-3"` is `bcryptjs` 3.x, a bare `"3"` is `bcrypt` 3.x;
  when no package is named, the prompt tells the model to answer for `bcrypt` and to mention `bcryptjs`; when no
  version of `bcrypt` is named, the answer is for 6 (6.0.0, about 69% of npm downloads in the week before
  20 October 2026; 5.1.1 has about 27%), and where 5.x differs (a Node older than 18, a build through `node-pre-gyp`)
  the model mentions 5.x as well; for `bcryptjs` the answer is for 3.0.3 (58%) and 2.4.3 (39%), for both when they
  differ; the registry marks every version of `bcrypt` before 5.0.0 as deprecated (a NUL byte in the password); the
  wikis and the security policy have no versions;
- not included: argon2, scrypt, `node:crypto`, NestJS and Passport;
- example question for the agent: `./df bcrypt ask "Which Node.js versions does bcrypt 6 support, and what happens to
  passwords longer than 72 bytes?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/bcrypt/README.md](instances/bcrypt/README.md).

### class-validator

The documentation of the npm package `class-validator` (validation of classes with decorators,
typestack/class-validator) at every stable version: the README of all 44 releases (0.3.0–0.15.1), the `docs` folder of
the repository, the changelog, the GitHub releases and the npm registry with the dependencies (`validator`,
`libphonenumber-js`). The package has no official site (its home page leads to GitHub). 85 documents, 405 excerpts; no
new readers were needed (the reader `changelog-regex` reads the changelog with a custom expression).

- port `8874`; the Claude Code entry is `class-validator-docs`, address `http://127.0.0.1:8874/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-class-validator`, embedding model `bge-small`;
- the version is a line of two numbers (`version: "0.14"`) or an exact one (`"0.14.4"`); when no version is named, the
  prompt tells the model to search for line 0.14 (about 72% of npm downloads in the week before 20 October 2026;
  0.14.4 has 32%) and to mention 0.15 (0.15.1 has 25%) where it differs; version 0.15.0 does not exist in npm — there
  is only a tag and a release on GitHub;
- not included: class-transformer, `ValidationPipe` from NestJS, validator.js, Zod, Joi and Yup;
- the table of all decorators in the README (about 30,000 characters) is cut into rows by the field
  `split_long_tables` in the `config.json` of the instance; in the other instances the field is not set, and their
  search results have not changed;
- example question for the agent: `./df class-validator ask "Since which version is forbidUnknownValues enabled by
  default, and what does it break?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/class-validator/README.md](instances/class-validator/README.md).

### class-transformer

The documentation of the npm package `class-transformer` (conversion of plain objects into class instances and back
with decorators, typestack/class-transformer) at every stable version: the README of all 21 releases (0.1.0–0.5.1),
the `docs` folder of the repository, the changelog and the npm registry. The package has no official site (its home
page leads to GitHub). The GitHub releases are not taken: all six are empty. 31 documents, 137 excerpts; no new
readers were needed (the reader `changelog-regex` reads the changelog with a custom expression).

- port `8875`; the Claude Code entry is `class-transformer-docs`, address `http://127.0.0.1:8875/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-class-transformer`, embedding model `bge-small`;
- the version is a line of two numbers (`version: "0.5"`) or an exact one (`"0.4.1"`); when no version is named, the
  prompt tells the model to search for line 0.5 (0.5.1 has about 97% of npm downloads in the week before
  20 October 2026); the README of every version still calls the functions `plainToClass`, `classToPlain`,
  `classToClass`, and the new names (`plainToInstance` and the others) appear only in the changelog, so the prompt
  tells the model to search for both;
- not included: class-validator, `ValidationPipe` from NestJS and other validation or mapping libraries;
- example question for the agent: `./df class-transformer ask "Since which version does the Transform decorator
  receive one wrapper object, and what did the old signature look like?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/class-transformer/README.md](instances/class-transformer/README.md).

### supertest

The documentation of the npm package `supertest` (testing of Node.js HTTP servers with a chain of calls on top of
superagent, forwardemail/supertest) at every stable version: the README of all 78 releases (0.0.1–7.3.2), the
History.md of the early versions (0.1.0–3.4.1), the GitHub release notes (v1.2.0–v7.3.2) and the npm registry with the
Node.js requirements (`engines`) and the superagent dependency. The package has no official site (its home page leads
to GitHub). 127 documents, 231 excerpts; no new readers were needed (the reader `changelog-regex` reads History.md
with a custom expression).

- port `8876`; the Claude Code entry is `supertest-docs`, address `http://127.0.0.1:8876/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-supertest`, embedding model `bge-small`;
- the version is a major (`version: "7"`), a minor (`"7.2"`) or an exact one (`"7.2.2"`); when no version is named,
  the prompt tells the model to search for line 7 (about 80% of npm downloads in the week before 24 December 2026;
  7.2.2 has 33%) and to mention 6.x (about 17%) where it differs;
- not included: superagent, Jest, Mocha, Express, NestJS, the `@types/supertest` types, HTTP mocking libraries;
- example question for the agent: `./df supertest ask "Since which version does supertest have cookie assertions, and
  which Node.js does it require?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/supertest/README.md](instances/supertest/README.md).

### ws

The documentation of the npm package `ws` (a WebSocket client and server for Node.js, websockets/ws) at every stable
version: the README of all 182 releases (0.2.6–8.22.0), the API reference `doc/ws.md` at the tags of the repository
(0.4.12–8.22.0), the History.md of the early versions (0.1.2–0.6.4), the GitHub release notes (0.7–8.22.0) and the npm
registry with the Node.js requirements (`engines`) and the optional `bufferutil` and `utf-8-validate`. The companion
packages of the same organisation — `bufferutil` (1.0.0–4.1.0), `utf-8-validate` (1.0.0–6.0.6) and `wscat`
(1.0.0–6.1.0) — come with the README of every version and the npm registry, and their versions carry the package name;
the `@types/ws` types (0.0.27–8.18.2, the file `index.d.ts`) are there as well. The package has no official site (its
home page leads to GitHub). 444 documents, 1,162 excerpts; no new readers were needed (the reader `changelog-regex`
reads History.md with a custom expression).

- port `8877`; the Claude Code entry is `ws-docs`, address `http://127.0.0.1:8877/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-ws`, embedding model `bge-small`;
- the version is a major (`version: "8"`), a minor (`"8.17"`, `"0.4"`) or an exact one (`"8.17.1"`); when no version
  is named, the prompt tells the model to search for line 8 (about 78% of npm downloads in the week before
  20 October 2026; 8.21.0 has 19%) and to mention 7.x (about 17%) and 6.x (about 3.5%) where they differ; the versions
  of the companion packages and of the types carry the name (`"bufferutil-4"`, `"utf-8-validate-6"`, `"wscat-6"`,
  `"types-ws-8"`);
- not included: socket.io, engine.io, the browser WebSocket and the http module of Node.js;
- example question for the agent: `./df ws ask "Since which version does the message event pass an isBinary flag, and
  what type is the data?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/ws/README.md](instances/ws/README.md).

### csharp

The documentation of the C# language, in English — and of the language only, apart from the platform: the pages of
learn.microsoft.com/dotnet/csharp (the folder `docs/csharp/` of dotnet/docs) as of the release day of every C# version
7.0, 7.1, 7.2, 7.3, 8, 9, 10, 11, 12, 13, 14 and the current branch `main` — the language overview, the fundamentals,
the language reference with keywords, operators and compiler messages, the programming guide, LINQ, asynchronous
programming, what's new; the ECMA-334 standard in all its editions — 1–4 as Ecma PDFs (C# 1.0 and 2.0), 5–7 and the
drafts 8–14 from dotnet/csharpstandard; Microsoft's C# 6 specification (the tag `ms-spec-text` of csharplang); the
feature specifications of C# 6.0–14.0 (dotnet/csharplang); the documentation of the Roslyn compiler and the breaking
changes of the C# compiler in .NET 5–10, with the C# version that shipped with them. Versions are numbered by C# only.
The reader `pdf` received the fields `headings: "markdown"` and `line_numbers` (the 1st edition prints the number of
every line). The site snapshots come from the raw store, which was seeded from a bare clone of dotnet/docs; the
vectors are computed on the GPU. 18,933 documents, 43,165 excerpts.

- port `8878`; the Claude Code entry is `csharp-docs`, address `http://127.0.0.1:8878/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-csharp`, embedding model `bge-small`;
- the version is the language version in all layers (`version: "12.0"`, `"7"` for all of 7.x, `"7.3"` is a separate
  line); the editions of the standard carry the version of the language they describe (`"1.0"`, `"2.0"`, `"5.0"`,
  `"6.0"`, `"7.3"`, the drafts `"8.0"`–`"14.0"`), and the breaking changes of the compiler carry the C# version of
  their .NET (`"9.0"` = .NET 5); Roslyn has no version; when no version is named, the answer is for C# 14;
- not included: the rest of the site learn.microsoft.com/dotnet (the core of .NET, the API reference, F#, Visual Basic
  — the instance `dotnet`), the meeting notes of the language team, the proposals that did not ship, the C# 15
  preview, the changes of the VB and Razor compilers;
- example question for the agent: `./df csharp ask "Since which version can a struct declare a parameterless
  constructor, and what does the standard say about default values?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/csharp/README.md](instances/csharp/README.md).

### nestjs-cls

The documentation of the npm package `nestjs-cls` (continuation-local storage for NestJS on `AsyncLocalStorage`,
Papooch/nestjs-cls) at every stable version: the pages of the site papooch.github.io/nestjs-cls from the tags of the
core 3.5.1–7.0.1 (the folder `docs/docs`, 35 tags, 45 pages), the README of all 73 releases (0.1.0–7.0.1; before 3.5.1
the README was the documentation), the GitHub release notes (v1.0.0–7.0.1) and the npm registry with the peer
dependencies on NestJS and the Node.js requirements. Together with the core come the transactions plugin
`@nestjs-cls/transactional` (1.0.1–4.0.1) and eight adapters `@nestjs-cls/transactional-adapter-*` (Prisma, TypeORM,
Drizzle ORM, Kysely, Knex, Mongoose, MongoDB, pg-promise; up to 2.0.1): the README of every version, the releases and
the registry, with versions that carry the package prefix (`transactional-3`, `adapter-prisma-2`). 389 documents,
1,074 excerpts; no new readers were needed (the reader `ghreleases-stable` reads the releases of the monorepo by the
tag prefix of each package).

- port `8879`; the Claude Code entry is `nestjs-cls-docs`, address `http://127.0.0.1:8879/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major (`version: "6"`), a minor (`"6.2"`) or an exact one (`"6.2.1"`); when no version is named,
  the prompt tells the model to search for line 6 (about 63% of npm downloads in the week before 22 October 2026) and
  to mention 7.x (about 12%, the newest) where it differs; for the plugin it is `"transactional-3"` (about 80%);
- not included: NestJS, `AsyncLocalStorage`, Prisma, TypeORM, Drizzle, Kysely, Knex, Mongoose, the MongoDB driver,
  pg-promise (they are separate instances);
- example question for the agent: `./df nestjs-cls ask "Since which version does nestjs-cls have proxy providers, and
  how do I propagate a Prisma transaction with the Transactional plugin?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/nestjs-cls/README.md](instances/nestjs-cls/README.md).

### nestjs-pino

The documentation of the npm package `nestjs-pino` (a logger for NestJS on pino and pino-http with the request context
in every log line, iamolegga/nestjs-pino) at every stable version: the README of all 57 releases (0.1.0–5.3.1; the
package has no site, the README is the documentation), the GitHub release notes (2.0.1–5.3.1) and the npm registry
with the peer dependencies on pino, pino-http and NestJS and the Node.js requirements. 82 documents, 259 excerpts; no
new readers were needed.

- port `8880`; the Claude Code entry is `nestjs-pino-docs`, address `http://127.0.0.1:8880/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major (`version: "4"`), a minor (`"4.6"`) or an exact one (`"4.6.1"`); when no version is named,
  the prompt tells the model to search for line 4 (about 75% of npm downloads in the week before 24 October 2026) and
  to mention 5.x where it differs;
- not included: pino, pino-http, pino-pretty and NestJS itself (the README only says which of their options go into
  the field `pinoHttp`);
- example question for the agent: `./df nestjs-pino ask "Since which version does nestjs-pino have runInContext, and
  how do I add a field to every log line of one request?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/nestjs-pino/README.md](instances/nestjs-pino/README.md).

### csrf-csrf

The documentation of the npm package `csrf-csrf` (protection of Express against CSRF by the signed Double Submit
Cookie pattern, Psifi-Solutions/csrf-csrf) at every stable version: the README of all 30 releases (1.0.0–4.0.3; the
package has no site, the README is the documentation) and the README of the main branch with corrected examples, the
FAQ, the guide to moving from 3.x to 4.x, the changelog (3.0.0–4.0.3), the examples of the repository (Express with an
HTML form; a backend on Express with sessions and a client on React) and the npm registry. 48 documents, 235 excerpts;
no new readers were needed, and the README readers received the field `html_headings` for headings written as tags.

- port `8881`; the Claude Code entry is `csrf-csrf-docs`, address `http://127.0.0.1:8881/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major (`version: "4"`), a minor (`"3.2"`) or an exact one (`"3.2.2"`); when no version is named,
  the prompt tells the model to search for line 4 (about 76% of npm downloads in the week before 24 October 2026) and
  to mention 3.x where it differs;
- not included: Express, express-session, cookie-parser, NestJS and the sibling package `csrf-sync`;
- example question for the agent: `./df csrf-csrf ask "What changed in csrf-csrf 4.0.0, and how do I bind the token to
  the session?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/csrf-csrf/README.md](instances/csrf-csrf/README.md).

### casl

The documentation of CASL — an isomorphic authorisation library for JavaScript (permissions by attributes, conditions
in the MongoDB query language; stalniy/casl): the site casl.js.org v4–v7 (pages from 17 tags of `@casl/ability`
4.0.8–7.0.2) and the old site v1–v3, the README of every stable version of the packages `@casl/ability`,
`@casl/react`, `@casl/vue`, `@casl/angular`, `@casl/aurelia`, `@casl/mongoose`, `@casl/prisma` and of the old `casl`
(289 versions), the changelogs, the examples of stalniy/casl-examples and the npm registry. 575 documents, 1,701
excerpts; no new readers were needed.

- port `8882`; the Claude Code entry is `casl-docs`, address `http://127.0.0.1:8882/mcp`; the tools are `search_docs`
  and `read_section`;
- the version of `@casl/ability` is written without a prefix (`version: "6"`, `"6.8"`, `"6.8.1"`; lines 0–1 are the
  old `casl`), the versions of the wrappers with a prefix (`"react-5"`, `"prisma-2"`); when no version is named, the
  prompt tells the model to search for line 6 (about 70% of npm downloads in the week before 24 October 2026) and to
  mention 7.x where it differs;
- not included: React, Vue, Angular, Aurelia, Mongoose, Prisma, MongoDB, Express and NestJS (they are separate
  instances);
- example question for the agent: `./df casl ask "How do I let a user update only their own articles, and fetch them
  with Prisma?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/casl/README.md](instances/casl/README.md).

### orval

The documentation of orval — a generator of typed TypeScript clients from an OpenAPI specification (axios, fetch,
TanStack Query for React, Vue, Svelte, Solid and Angular, SWR, Zod, MSW mocks with Faker, servers for Hono and MCP;
orval-labs/orval): the site orval.dev from the tag of every minor version 3.0–8.44 (111 tags), the README of 1.0–4.x,
the GitHub release notes 2.2.0–8.44.0 and the old changelog 1.x–2.1, the examples in `samples/` from the tag v8.44.0
and the npm registry. 751 documents, 4,319 excerpts; no new readers were needed.

- port `8883`; the Claude Code entry is `orval-docs`, address `http://127.0.0.1:8883/mcp`; the tools are `search_docs`
  and `read_section`;
- the version is a major (`version: "8"`), a minor (`"7.21"`) or an exact one (`"8.44.0"`); when no version is named,
  the prompt tells the model to search for line 8 (about 84% of npm downloads in the week before 24 October 2026) and
  to mention 7.x where it differs;
- not included: OpenAPI, TanStack Query, SWR, Zod, MSW, Faker, Hono, Angular, axios, Effect (separate instances where
  they exist) and the README of the subpackages `@orval/*` (they are stubs);
- example question for the agent: `./df orval ask "How do I use my own axios instance with orval, and what changed for
  it in version 8?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/orval/README.md](instances/orval/README.md).

### openapi-typescript

The documentation of openapi-typescript — a generator of TypeScript types from an OpenAPI 3.0/3.1 schema — and of its
family: openapi-fetch, openapi-react-query, swr-openapi, openapi-typescript-helpers, openapi-metadata
(openapi-ts/openapi-typescript): the site openapi-ts.dev from the tag of every minor version 6.2–7.13 (19 tags), the
README of every stable version of the six packages, the changelogs (changesets) of four packages, the old site and the
releases of swr-openapi from htunnicliff/swr-openapi, the releases of swr-openapi and openapi-metadata in the
monorepo, the examples of openapi-fetch and the npm registry. 538 documents, 1,260 excerpts; no new readers were
needed (the VitePress reader now also substitutes the fields of the page front matter).

- port `8884`; the Claude Code entry is `openapi-typescript-docs`, address `http://127.0.0.1:8884/mcp`; the tools are
  `search_docs` and `read_section`;
- the version of openapi-typescript is written without a prefix (`version: "7"`, `"6.7"`, `"7.13.0"`), the versions of
  the other packages with the prefix `fetch-`, `react-query-`, `swr-`, `helpers-`, `metadata-`; when no version is
  named, the prompt tells the model to search for line 7 (about 94% of npm downloads in the week before
  24 October 2026) and for openapi-fetch 0.17 (46%);
- not included: OpenAPI, TypeScript, TanStack Query, SWR, Redocly (separate instances where they exist) and the
  generated types from `packages/openapi-typescript/examples`;
- example question for the agent: `./df openapi-typescript ask "How do I add an auth header to every openapi-fetch
  request, and since which version is middleware there?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/openapi-typescript/README.md](instances/openapi-typescript/README.md).

### mikro-orm

The documentation of MikroORM — an ORM for TypeScript and Node.js based on Data Mapper, Unit of Work and Identity Map
(PostgreSQL, MySQL, MariaDB, SQLite, libSQL, MS SQL Server, MongoDB; mikro-orm/mikro-orm) — and of the module
@mikro-orm/nestjs: the site mikro-orm.io from the tag of every minor version 3.0–7.2 (33 tags) and the old Jekyll site
2.0–2.7, the README of the package mikro-orm at every version, the changelogs 2.0.0–7.2.5, the README, the changelog
and the releases of @mikro-orm/nestjs, the npm registry of three packages. 1,109 documents, 4,901 excerpts; no new
readers were needed.

- port `8885`; the Claude Code entry is `mikro-orm-docs`, address `http://127.0.0.1:8885/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major (`version: "6"`), a minor (`"5.9"`) or an exact one (`"7.2.5"`), and the NestJS module
  carries the prefix `nestjs-`; lines 6 and 7 are both current (about 56% and 36% of the downloads of
  `@mikro-orm/core` in the week before 24 October 2026), so the prompt tells the model to answer for both;
- not included: SQL, databases, Knex, Kysely, TypeScript, NestJS (separate instances where they exist) and the README
  of the packages `@mikro-orm/*` (they are the same as the one in mikro-orm);
- example question for the agent: `./df mikro-orm ask "Why must I fork the EntityManager per request, and how does
  RequestContext do it in versions 6 and 7?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/mikro-orm/README.md](instances/mikro-orm/README.md).

### kafka

The documentation of Apache Kafka — a distributed event streaming platform (KRaft brokers and controllers, producers
and consumers, Kafka Connect, Kafka Streams; apache/kafka-site, apache/kafka): the site kafka.apache.org — the folder
of every minor version 0.7–4.4 (35 versions) with the full parameter tables and the protocol schemas, the release
announcements 3.5.0–4.3.1, the downloads, CVE and security pages, the README of the repository at 34 tags 0.8.0–4.4.0.
1,911 documents, 10,816 excerpts; the new reader `kafka-hugo` (`engine/readers/kafkasite.py`) expands the Hugo inserts
of generated tables.

- port `8886`; the Claude Code entry is `kafka-docs`, address `http://127.0.0.1:8886/mcp`; the tools are `search_docs`
  and `read_section`;
- the version is a major (`version: "3"`), a minor (`"3.9"`, `"0.10"`) or an exact one (`"0.10.2"`, `"4.3.2"`); Kafka
  publishes no download statistics by version, so the prompt tells the model to answer for the supported line 4 and,
  when the question is about ZooKeeper, for 3.9 as well;
- not included: Javadoc, the KIPs, the JIRA release notes, the clients outside Apache Kafka (KafkaJS, librdkafka,
  Spring for Apache Kafka) and the Confluent products;
- example question for the agent: `./df kafka ask "Since which version are idempotence and acks=all the producer
  defaults, and what does min.insync.replicas change?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/kafka/README.md](instances/kafka/README.md).

### kafkajs

The documentation of KafkaJS — an Apache Kafka client for Node.js in pure JavaScript, on which the Kafka transport of
NestJS microservices runs (tulios/kafkajs, kafka.js.org); the second instance of the Kafka family, after `kafka`: the
pages of the site from the tag of every minor version 0.1–2.2 (28 tags), the README of every stable version from npm,
the changelog 0.1.0–2.2.4, the npm registry. 196 documents, 709 excerpts; no new readers were needed.

- port `8887`; the Claude Code entry is `kafkajs-docs`, address `http://127.0.0.1:8887/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major (`version: "1"`), a minor (`"1.16"`) or an exact one (`"2.2.4"`); 2.2.4 of 27 February 2023
  is the last release and has about 92% of npm downloads in the week before 25 October 2026, so the prompt tells the
  model to answer for 2.2;
- not included: Apache Kafka itself (the instance `kafka`), librdkafka, other clients, NestJS, Node.js, the types and
  examples of the repository;
- example question for the agent: `./df kafkajs ask "How do I commit offsets manually with eachBatch, and since which
  version is resolveOffset there?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/kafkajs/README.md](instances/kafkajs/README.md).

### confluent-kafka-javascript

The documentation of Confluent JavaScript Client for Apache Kafka — the package `@confluentinc/kafka-javascript`, a
Kafka client for Node.js from Confluent built on librdkafka, with an API compatible with KafkaJS and a callback API
compatible with node-rdkafka (confluentinc/confluent-kafka-javascript); the third instance of the Kafka family: the
guide and the migration page of docs.confluent.io 1.0–1.11, the documents of the repository from 15 tags 0.2–1.11, the
README and the librdkafka configuration properties (`CONFIGURATION.md`) from every stable npm version, the changelog,
the npm registry. 78 documents, 535 excerpts; no new readers were needed.

- port `8888`; the Claude Code entry is `confluent-kafka-javascript-docs`, address `http://127.0.0.1:8888/mcp`; the
  tools are `search_docs` and `read_section`;
- the version is a major (`version: "1"`), a minor (`"1.10"`) or an exact one (`"1.10.1"`); the most npm downloads in
  the week before 25 October 2026 went to 1.10 (about 31%), so the prompt tells the model to answer for 1.10 and, when
  the question is about something new, for 1.11.0 as well;
- not included: Apache Kafka itself (the instance `kafka`), KafkaJS (the instance `kafkajs`), node-rdkafka, Confluent
  Cloud, the C API of librdkafka, the JSDoc reference, the types and examples;
- example question for the agent: `./df confluent-kafka-javascript ask "Which KafkaJS consumer options behave
  differently after migrating, and how do I commit offsets manually?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/confluent-kafka-javascript/README.md](instances/confluent-kafka-javascript/README.md).

### platformatic-kafka

The documentation of @platformatic/kafka — a modern Apache Kafka client for Node.js in pure TypeScript from
Platformatic (platformatic/kafka): a producer, a consumer with message streams, an admin client, transactions,
metrics, diagnostics channels; the fourth and last instance of the Kafka family: `docs/` from the tag of every minor
version 0.1–2.14 (55 tags), the README of every stable version from npm, the GitHub release notes, the npm registry.
181 documents, 597 excerpts; no new readers were needed.

- port `8889`; the Claude Code entry is `platformatic-kafka-docs`, address `http://127.0.0.1:8889/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major (`version: "2"`), a minor (`"2.11"`) or an exact one (`"2.12.1"`); the most npm downloads in
  the week before 25 October 2026 went to 2.11.0 (about 34%), so the prompt tells the model to answer for 2.11 and,
  when the question is about something new, for 2.14.0 as well;
- not included: Apache Kafka itself (the instance `kafka`), the other clients (`kafkajs`,
  `confluent-kafka-javascript`), the Platformatic application server, Node.js, the internal notes in
  `docs/internals/`;
- example question for the agent: `./df platformatic-kafka ask "How do I consume a MessagesStream with autocommit
  disabled and commit offsets myself?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/platformatic-kafka/README.md](instances/platformatic-kafka/README.md).

### rabbitmq

The documentation of RabbitMQ — a message broker for AMQP 0-9-1, AMQP 1.0, MQTT, STOMP and streams (rabbitmq-website,
rabbitmq-server): the site rabbitmq.com of versions 3.13–4.4 and the old site 3.11 and 3.12, the JavaScript tutorials,
the blog 2010–2026, the pages of the client libraries and of the Kubernetes operators, the notes of every release
1.1.1–4.4.0. 1,726 documents, 12,640 excerpts; the new reader `ghdocs-filever` (`engine/readers/ghversionfiles.py`)
takes the version of a note from the file name.

- port `8890`; the Claude Code entry is `rabbitmq-docs`, address `http://127.0.0.1:8890/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major (`version: "3"`), a minor (`"4.3"`) or an exact one (`"3.13.7"`); RabbitMQ publishes no
  download statistics by version, so the prompt tells the model to answer for the lines the project patches — 4.4 and
  4.3 — and, when the question is about an old cluster, for 3.13 as well;
- not included: the client libraries as separate projects (amqplib, amqp-connection-manager, NestJS), the tutorials
  for other languages, the AMQP specifications, Erlang, Kubernetes;
- example question for the agent: `./df rabbitmq ask "When should I use a quorum queue instead of a classic queue, and
  what changed for mirrored queues in 4.0?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/rabbitmq/README.md](instances/rabbitmq/README.md).

### amqplib

The documentation of amqplib — an AMQP 0-9-1 client for Node.js, which is used to work with RabbitMQ and on which the
RabbitMQ transport of NestJS microservices is built (amqp-node/amqplib); the second instance of the RabbitMQ family,
after `rabbitmq`: the pages of the site (the branch `gh-pages`) as of the time of every minor version 0.0–2.2, the
README of every stable version from npm, the changelog, the npm registry. 88 documents, 398 excerpts; no new readers
were needed.

- port `8891`; the Claude Code entry is `amqplib-docs`, address `http://127.0.0.1:8891/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major (`version: "2"`), a minor (`"0.10"`) or an exact one (`"0.10.9"`); line 0.10 has about 64% of
  npm downloads in the week before 25 October 2026 and line 2 has 22%, so the prompt tells the model to answer for
  both;
- not included: RabbitMQ itself (the instance `rabbitmq`), amqp-connection-manager, NestJS, Node.js, the examples of
  the repository;
- example question for the agent: `./df amqplib ask "How do I use a confirm channel and wait for confirms, and did it
  change between 0.10 and 2.x?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/amqplib/README.md](instances/amqplib/README.md).

### amqp-connection-manager

The documentation of amqp-connection-manager — a library for Node.js that wraps amqplib with automatic reconnection to
RabbitMQ and that, together with amqplib, underlies the RabbitMQ transport of NestJS microservices
(jwalton/node-amqp-connection-manager); the third instance of the RabbitMQ family: the README of every stable version
1.0–5.0 from npm, the GitHub release notes, the npm registry. 82 documents, 195 excerpts; no new readers were needed.

- port `8892`; the Claude Code entry is `amqp-connection-manager-docs`, address `http://127.0.0.1:8892/mcp`; the tools
  are `search_docs` and `read_section`;
- the version is a major (`version: "4"`), a minor (`"4.1"`) or an exact one (`"5.0.1"`); lines 4.1 and 5 have almost
  equal shares of npm downloads in the week before 25 October 2026 (46% and 45%), so the prompt tells the model to
  answer for both;
- not included: amqplib (the instance `amqplib`), RabbitMQ itself (the instance `rabbitmq`), NestJS;
- example question for the agent: `./df amqp-connection-manager ask "How do I re-declare my queues after a reconnect
  with addSetup, and what happens to messages published while disconnected?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/amqp-connection-manager/README.md](instances/amqp-connection-manager/README.md).

### golevelup-nestjs-rabbitmq

The documentation of @golevelup/nestjs-rabbitmq — a NestJS module for RabbitMQ from Golevelup, built on amqplib and
amqp-connection-manager, with the handlers `@RabbitSubscribe` and `@RabbitRPC` (golevelup/nestjs); the fourth and last
instance of the RabbitMQ family: the page of the module on golevelup.github.io/nestjs, the README of every stable
version 1.6–9.1 from npm, the changelog, the npm registry. 116 documents, 311 excerpts; no new readers were needed.

- port `8893`; the Claude Code entry is `golevelup-nestjs-rabbitmq-docs`, address `http://127.0.0.1:8893/mcp`; the
  tools are `search_docs` and `read_section`;
- the version is a major (`version: "5"`), a minor (`"9.1"`) or an exact one (`"5.7.0"`); lines 9 and 5 have almost
  equal shares of npm downloads in the week before 25 October 2026 (27% and 25%), so the prompt tells the model to
  answer for both;
- not included: NestJS and its `Transport.RMQ`, amqplib, amqp-connection-manager, RabbitMQ itself (separate instances
  where they exist), the other packages of golevelup/nestjs;
- example question for the agent: `./df golevelup-nestjs-rabbitmq ask "How do I bind a @RabbitSubscribe handler to a
  routing key and nack a message on error?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/golevelup-nestjs-rabbitmq/README.md](instances/golevelup-nestjs-rabbitmq/README.md).

### nats

The documentation of NATS — the messaging system nats-server with core NATS and JetStream (nats.docs.v2, nats.docs,
nats-architecture-and-design, nats-server); the first instance of the NATS family: the reference docs.nats.io of
versions 2.11, 2.12, 2.14 and 2.15, the sections Learn, Concepts and Tutorials, the old GitBook documentation (the
repository was archived in August 2026), the ADRs of the team and the notes of every stable release of nats-server
0.5.6–2.15.1. 3,449 documents (1,375 unique), 7,433 excerpts; no new readers were needed.

- port `8894`; the Claude Code entry is `nats-docs`, address `http://127.0.0.1:8894/mcp`; the tools are `search_docs`
  and `read_section`;
- the version is a major (`version: "2"`), a minor (`"2.14"`) or an exact one (`"2.12.15"`); the server has no
  downloads by version, so the prompt answers for the lines the project patches: 2.15 and 2.14;
- not included: the client libraries as separate projects (nats.js is the instance `nats-js`), the NATS transport in
  NestJS, the code examples in the client languages, which the site inserts at build time, Kubernetes and Go;
- example question for the agent: `./df nats ask "How do I make a JetStream stream drop a message once one worker has
  acked it, and since which version can a single message carry its own TTL?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/nats/README.md](instances/nats/README.md).

### nats-js

The documentation of nats.js — the official NATS client for JavaScript and TypeScript, in both lines: the package
`nats` 2.x, on which the NATS transport of NestJS microservices is built, and the modular packages `@nats-io/*` 3.x
(nats-io/nats.js, nats-io/nats.deno); the second and last instance of the NATS family: the README of every stable
version of `nats` 0.2–2.29 from npm, the README, jetstream.md and services.md of the shared client nats-base-client
from the nats.deno tag of every minor 2.0–2.29, the README of the packages `@nats-io/*` with migration.md from the
tags 3.0–3.4, the TypeDoc reference 3.4, the JavaScript examples of the site docs.nats.io, the npm registry and the
releases. 585 documents, 3,114 excerpts; no new readers were needed.

- port `8895`; the Claude Code entry is `nats-js-docs`, address `http://127.0.0.1:8895/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major (`version: "2"` is the package `nats`, `"3"` is `@nats-io/*`), a minor (`"3.4"`) or an exact
  one (`"3.3.1"`); both lines have hundreds of thousands of npm downloads in the week before 25 October 2026, so the
  prompt tells the model to answer for both;
- not included: the NATS server itself (the instance `nats`), the NATS transport in NestJS, the clients for other
  languages, the code and tests of the repository;
- example question for the agent: `./df nats-js ask "How do I consume a JetStream consumer and ack each message, and
  how did this change from nats 2.x to @nats-io/jetstream?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/nats-js/README.md](instances/nats-js/README.md).

### resend

The documentation of Resend — an email sending API for developers — and of its SDK for Node.js, the `resend` package
(resend.com/docs, resend/resend-node); the first instance of the Resend family: all 423 pages of the site (sending
from Node.js and other environments, the REST API reference, webhooks, the dashboard, domains and DNS,
deliverability), the README of every stable version of `resend` 0.1–6.34, the npm registry and the releases of
resend-node. 559 documents, 3,045 excerpts; no new readers were needed — the `sitemap-mintlify` reader received a
`drop_code` field, which leaves out the examples in eight languages and keeps only those for Node.js, cURL and the
CLI.

- port `8896`; the Claude Code entry is `resend-docs`, address `http://127.0.0.1:8896/mcp`; the tools are
  `search_docs` and `read_section`;
- the pages of the site have no version; the version of the package is a major (`version: "6"`), a minor (`"6.34"`) or
  an exact one (`"4.8.0"`); line 6 holds 81% of the npm downloads in the week before 25 October 2026, so the prompt
  answers for 6.x;
- not included: React Email (the `react-email` instance), Next.js, Nodemailer and email services as separate projects,
  the SDKs for other languages;
- example question for the agent: `./df resend ask "How do I send a scheduled email with an idempotency key from
  Node.js, and how do I verify the webhook that reports its delivery?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/resend/README.md](instances/resend/README.md).

### react-email

The documentation of React Email — a library for building HTML emails with React and TypeScript, from the Resend team
(resend/react-email); the second instance of the Resend family: the react.email/docs site from the tag of every minor
2.1–6.11 (the components and their props, `render()`, the CLI and the preview server, the integrations with email
services), the README of `@react-email/components` and `@react-email/render` for every version, the changelogs of
seven packages, the npm registry. 654 documents, 1,517 excerpts; no new readers were needed — the `changelog-regex`
reader now skips the empty entries of changesets changelogs.

- port `8897`; the Claude Code entry is `react-email-docs`, address `http://127.0.0.1:8897/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major (`version: "6"`), a minor (`"6.11"`) or an exact one (`"5.2.10"`); line 6 holds 60% of the
  npm downloads in the week before 25 October 2026, so the prompt answers for 6.x, and for code that uses
  `@react-email/components` it also answers for 5.x;
- not included: Resend itself (the `resend` instance), React, Tailwind CSS and email services as separate projects,
  the README of the `react-email` package itself (the tarballs of some versions are larger than 50 MB);
- example question for the agent: `./df react-email ask "How do I render a template with the Tailwind component to
  HTML and plain text, and what changes when I update from 5.x to 6.0?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/react-email/README.md](instances/react-email/README.md).

### vercel-ai-sdk

The documentation of the AI SDK by Vercel — a TypeScript toolkit for applications and agents built on language models
(vercel/ai): the ai-sdk.dev site from the tag of every minor of `ai` 2.1–7.0 (AI SDK Core, UI, RSC, agents, the API
reference, the migration guides, the cookbook, the providers), the README of the last version of every minor of `ai`
and of 88 `@ai-sdk/*` packages, the changelogs of all 89 packages from the last tag of every major, the npm registry.
25,369 documents, 47,870 excerpts; no new readers were needed — `jsx_props` of the `ghdocs-history` reader now parses
the `<PropertiesTable>` of the API reference.

- port `8898`; the Claude Code entry is `vercel-ai-sdk-docs`, address `http://127.0.0.1:8898/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major (`version: "7"`), a minor (`"4.3"`) or an exact one (`"6.0.315"`), and the `@ai-sdk/*`
  packages are given with the package name (`"openai-3"`); lines 7 and 6 are almost equal (44% and 42% of the
  downloads of `ai` in the week before 25 October 2026), so the prompt says to answer for both;
- not included: the providers' own APIs, React, Next.js, Vue, Svelte, Zod and the Vercel platform as separate
  projects, the code of the packages and `examples/`;
- example question for the agent: `./df vercel-ai-sdk ask "How do I let a model call a tool several times with
  stopWhen, and what replaced maxSteps after 4.x?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/vercel-ai-sdk/README.md](instances/vercel-ai-sdk/README.md).

### sanity

The documentation of Sanity — a content platform: Sanity Studio, Content Lake, the GROQ query language and the
JavaScript libraries (sanity-io/*): all 687 pages of www.sanity.io/docs (Studio and the schema types, Content Lake,
GROQ, the HTTP API and CLI references, Visual Editing, Functions, Blueprints, the guides for frameworks), the API
reference reference.sanity.io (3,612 TypeDoc pages), the README of every stable version of nine packages (`sanity`,
`groq`, `@sanity/vision`, `@sanity/cli`, `@sanity/client`, `next-sanity`, `@sanity/image-url`,
`@sanity/visual-editing`, `@portabletext/react`), their npm registry and the releases of seven repositories. 7,888
documents, 49,042 excerpts; there is a new reader, `sitemap-md-suffix` (the markdown twin of a page under an arbitrary
address suffix, cleaning with expressions, a limit on heading depth), and the `npm-readme` reader received the fields
`version_prefix` and `gzip`.

- port `8899`; the Claude Code entry is `sanity-docs`, address `http://127.0.0.1:8899/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major (`version: "6"`) or a minor (`"6.20"`) for `sanity`, `groq` and `@sanity/vision`, and the
  other packages are given with the package name (`"client-8"`, `"next-sanity-13"`); line 6 of `sanity` holds 52% of
  the downloads in the week before 25 October 2026;
- not included: Next.js, React, Astro, Nuxt and Vercel as separate projects, the code and tests of the packages, the
  courses of sanity.io/learn;
- example question for the agent: `./df sanity ask "How do I define a reference field with a filter in a Sanity
  schema, and how do I follow that reference in a GROQ query?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/sanity/README.md](instances/sanity/README.md).

### uploadthing

The documentation of UploadThing — a file upload service and library for full-stack TypeScript applications
(pingdotgg/uploadthing): the docs.uploadthing.com site from the last tag of every minor of `uploadthing` 3.0–7.7
(getting started with Next.js, Astro, Expo, Nuxt, Remix, SolidStart, SvelteKit and TanStack Start, file routes,
uploading from the client and from the server, the Express, Fastify, Fetch and H3 adapters, authorisation, errors,
regions and ACL, styling, the reference of `uploadthing/server`, `uploadthing/client`, `UTApi`, React, Solid, Svelte,
Vue, Expo and OpenAPI, the migration to v7, the FAQ, the blog), the changelogs of ten packages, their npm registry and
the examples in `examples/`. 694 documents, 1,790 excerpts; the `ghdocs-history` reader received a `protocol_mdx`
field (the `<Property>` tags, the heading annotations and the page titles of the Tailwind UI Protocol template), and
the shared MDX parsing removes multi-line `import`/`export` statements whole.

- port `8900`; the Claude Code entry is `uploadthing-docs`, address `http://127.0.0.1:8900/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major (`version: "7"`), a minor (`"7.7"`) or an exact one (`"6.13.3"`); line 7 holds 90% of the
  downloads in the week before 25 October 2026;
- not included: the package READMEs from npm (stubs with a link to the site), the GitHub releases (they repeat the
  changelogs), the code and tests of the packages, Next.js, React, Nuxt, Express and S3 as separate projects;
- example question for the agent: `./df uploadthing ask "How do I restrict a file route to two images of 4MB and check
  the user in middleware before the upload?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/uploadthing/README.md](instances/uploadthing/README.md).

### payload

The documentation of Payload — an open-source headless CMS and TypeScript application framework that is installed into
a Next.js application (payloadcms/payload): the `docs/` folder from the last tag of every minor of `payload` 0.0–3.92
(the config, collections and globals, all field types, access control, hooks, authentication, the Local API, REST and
GraphQL, queries, file uploads, versions and drafts, localisation, database adapters and migrations, the admin panel
and custom components, Lexical, live preview, the jobs queue, email, plugins, the migration guides), the README of 44
packages, the release notes of the stable versions, the `examples/` and `templates/` folders, the npm registry, the
payloadcms.com blog and Community Help (an archive of Discord threads and GitHub Discussions). 3,408 documents, 16,774
excerpts; no new readers were needed — there is one snapshot per major, with the tags of all its minors, so an
identical file is fetched only once; the `demote` field places the blog and the threads below the documentation.

- port `8901`; the Claude Code entry is `payload-docs`, address `http://127.0.0.1:8901/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major (`version: "3"`), a minor (`"3.92"`) or an exact one (`"2.32.3"`); line 3 holds 91% of the
  downloads in the week before 25 October 2026;
- not included: the documentation of 4.0 beta, the code and tests of the packages, Next.js, React, MongoDB,
  PostgreSQL, Drizzle and Lexical as separate projects;
- example question for the agent: `./df payload ask "How do I restrict updates of a collection to the document's
  author and set the author automatically in a beforeChange hook?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/payload/README.md](instances/payload/README.md).

### grafana

The documentation of Grafana — an open-source platform for dashboards, visualisation, alerting and the exploration of
metrics, logs and traces (grafana/grafana): the `docs/sources` folder, from which the grafana.com/docs/grafana site is
built, from the last tag of every minor 2.0–13.2 (installation and `grafana.ini`, authentication, administration and
RBAC, provisioning, dashboards, variables, visualisations, transformations, all built-in data sources, Grafana
Alerting, Explore, the HTTP API, plugin development, the upgrade guides and "What's new"), the README of the
`@grafana/*` packages, the release notes of the stable versions, the npm registry of 19 `@grafana/*` packages; the
plugin development site plugin-tools (create-plugin, plugin-e2e, signing and publishing) from the tag of every minor
of the site 0.0–5.6, the documentation of the Scenes library 0.0–9.0, the README of the `grafana` Helm chart for each
of the 607 versions 5.6.0–14.0.1 (grafana-community/helm-charts). There is a new reader, `ghdocs-history-grafana` (a
wrapper around `ghdocs-history`): the shared pieces of `docs/shared` from the same tag are inserted, callouts, tabs
and collapsible blocks become captions, the TOML headers of 2.x–6.x become YAML, and the imported MDX pieces of
Docusaurus sites (`@shared/…`) take the place of the component. 9,467 documents, 60,435 excerpts.

- port `8902`; the Claude Code entry is `grafana-docs`, address `http://127.0.0.1:8902/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major (`version: "13"`), a minor (`"12.4"`) or an exact one (`"11.6.16"`); the latest stable
  version is 13.2.4; plugin-tools, Scenes and the chart are given with a prefix (`"plugin-tools-5.6.1"`, `"scenes-9"`,
  `"chart-10"`);
- not included: pre-releases, Prometheus, Loki, Tempo, Mimir, Alloy, k6, Grafana Cloud as separate projects, the code
  and the tests;
- example question for the agent: `./df grafana ask "How do I provision a Prometheus data source and a dashboard from
  files when Grafana starts in Docker?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/grafana/README.md](instances/grafana/README.md).

### trpc

The documentation of tRPC — a library for type-safe APIs in TypeScript without schemas and without code generation
(trpc/trpc): the trpc.io site (the `www/docs` folder, the blog) from the last tag of every minor 3.3–11.21 (routers
and procedures, context, middleware, validators, errors, data transformers, server-side calls, the standalone,
Express, Fastify, Fetch, Next.js and AWS Lambda adapters, subscriptions over SSE and WebSocket, the client and its
links, TanStack React Query and the classic integration with React Query, Next.js with the App Router and the Pages
Router, the migrations v9→v10 and v10→v11, the FAQ), the README of the root and of the packages from the tags
0.7–11.21, the agent skills `packages/*/skills`, the stable GitHub releases, the npm registry of eight `@trpc/*`
packages and the examples in `examples/`. 1,394 documents, 5,037 excerpts; no new readers were needed.

- port `8903`; the Claude Code entry is `trpc-docs`, address `http://127.0.0.1:8903/mcp`; the tools are `search_docs`
  and `read_section`;
- the version is a major (`version: "11"`), a minor (`"10.45"`) or an exact one (`"9.27.4"`); line 11 holds 90% of the
  downloads of `@trpc/server` in the week before 26 October 2026; the tags 11.20.0 and 11.21.0 exist in the repository
  but not in npm (npm has 11.19.0);
- not included: the typedoc reference of the site, pre-releases, the code and tests of the packages, Next.js, React,
  TanStack Query, Zod, Express and Fastify as separate projects;
- example question for the agent: `./df trpc ask "How do I protect a tRPC procedure with a middleware that checks the
  user from createContext and throws UNAUTHORIZED?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/trpc/README.md](instances/trpc/README.md).

### contentful

The documentation of Contentful — a headless content platform with an API: the contentful.com/developers/docs site as
it stands today (the concepts and the data model, the reference of the Content Delivery, Content Preview, Content
Management, GraphQL, Images, User Management and SCIM APIs, App Framework, App SDK, webhooks, the SDK pages, the
guides, Compose, Experiences, Personalization), the README and the documentation files of 12 contentful/* repositories
(contentful.js, contentful-management.js, contentful-cli, contentful-migration, contentful-import, contentful-export,
rich-text, App SDK, live-preview, Experiences SDK, create-contentful-app, the MCP server) from the last tag of every
minor, their stable GitHub releases and the npm registry of twenty packages. 5,088 documents, 15,194 excerpts. The
site stands behind a Vercel check and serves only the markdown twins of its pages, so a new reader, `mdcrawl`,
collects the list of pages by following the links between them.

- port `8904`; the Claude Code entry is `contentful-docs`, address `http://127.0.0.1:8904/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major (`version: "11"`), a minor (`"10.6"`) or an exact one (`"11.5.25"`); every package has its
  own numbering, so the query names the package together with the version; the pages of the site have no version;
- not included: the Help Center for editors (the Vercel check closes it completely), Forma 36, the developers/docs
  pages that no other page links to, pre-releases, the code and tests of the packages, Next.js, React, Gatsby and
  GraphQL as separate projects;
- example question for the agent: `./df contentful ask "How do I fetch entries with their linked entries resolved
  using the include parameter of the Content Delivery API?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/contentful/README.md](instances/contentful/README.md).

### next-safe-action

The documentation of next-safe-action — a library for type-safe, validated Server Actions in Next.js
(next-safe-action/next-safe-action): the next-safe-action.dev site from the last tag of every minor 4.0–8.7 (the
action client `createSafeActionClient`, input validation through Standard Schema, the action result and error
handling, middleware and context, the hooks `useAction`, `useOptimisticAction` and `useStateAction`, form actions,
bind arguments, metadata, the integrations with React Hook Form, TanStack Query and Better Auth, the API reference,
the migrations v3→v4 … v7→v8), the README of the root and of the package from the tags 1.0–8.7, the README and the
changelogs of the adapter packages, the stable GitHub releases, the npm registry of four packages. 522 documents,
1,955 excerpts; no new readers were needed.

- port `8905`; the Claude Code entry is `next-safe-action-docs`, address `http://127.0.0.1:8905/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major (`version: "8"`), a minor (`"7.10"`) or an exact one (`"7.10.8"`); line 8 holds 80% of the
  downloads of `next-safe-action` in the week before 26 October 2026;
- not included: the code and tests of the package, the playground application, pre-releases, Next.js, React, Zod,
  React Hook Form, TanStack Query and Better Auth as separate projects;
- example question for the agent: `./df next-safe-action ask "How do I add a middleware that checks the session and
  passes the user to the action through ctx?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/next-safe-action/README.md](instances/next-safe-action/README.md).

### turborepo

The documentation of Turborepo — a build system for JavaScript and TypeScript monorepos, from Vercel
(vercel/turborepo): the turborepo.dev site from the last tag of every minor 0.8–2.11 (the core concepts, the structure
of a repository, tasks and `turbo.json`, caching and Remote Caching, environment variables, CI, the guides for
frameworks and tools, the reference of `turbo.json` and of all commands, the Remote Cache API, the error messages),
the blog, the agent skill `skills/turborepo`, the README of the root and of the packages, the stable GitHub releases,
the examples in `examples/` at 2.11.10, the npm registry of nine packages. 1,425 documents, 6,471 excerpts; no new
readers were needed.

- port `8906`; the Claude Code entry is `turborepo-docs`, address `http://127.0.0.1:8906/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major (`version: "2"`), a minor (`"1.13"`) or an exact one (`"2.11.10"`); line 2 holds 98% of the
  downloads of `turbo` in the week before 26 October 2026;
- not included: Turbopack, the Rust source code of `turbo`, pre-releases and canary releases, Next.js and the package
  managers as separate projects;
- example question for the agent: `./df turborepo ask "How do I make the build task of an app wait for the build of
  the internal packages it depends on?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/turborepo/README.md](instances/turborepo/README.md).

### argocd

The documentation of Argo CD — a declarative GitOps continuous delivery tool for Kubernetes (argoproj/argo-cd): the
argo-cd.readthedocs.io site (the `docs/` folder and the README) from the last tag of every minor 0.1–3.5
(`Application` and `AppProject`, automated sync, `selfHeal` and `prune`, sync waves and hooks, `ApplicationSet` and
generators, SSO and RBAC, Notifications, the CLI, the manifest reference, the upgrade guides), the changelog up to
2.4.8, the stable GitHub releases; the `argo-cd` Helm chart (the README with the values table from the last tag of
every minor of the chart 3.0–9.x), Argo CD Image Updater 0.1–1.4 and argocd-vault-plugin 0.1–1.18 (the site, the
README, the releases). 4,588 documents, 14,908 excerpts; no new readers were needed.

- port `8907`; the Claude Code entry is `argocd-docs`, address `http://127.0.0.1:8907/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major (`version: "3"`), a minor (`"2.14"`) or an exact one (`"3.5.6"`); the project supports the
  three latest minors (on 26 October 2026 they are 3.5, 3.4 and 3.3); the chart and the companion projects are given
  with a prefix (`"chart-9"`, `"image-updater-1.4.0"`, `"avp-1"`);
- not included: pre-releases, the code and the tests, argocd-operator, Autopilot, Argo Rollouts, Workflows and Events,
  Kubernetes, Helm, Kustomize and Vault as separate projects;
- example question for the agent: `./df argocd ask "How do I make Argo CD revert manual changes in the cluster and
  delete resources that were removed from Git?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/argocd/README.md](instances/argocd/README.md).

### flux

The documentation of Flux — a set of GitOps tools for Kubernetes, from the CNCF (fluxcd/flux2): the fluxcd.io site and
the blog from the branch of every minor v2-0…v2-10 of the fluxcd/website repository (`flux bootstrap`, `GitRepository`
and `OCIRepository`, `Kustomization`, `HelmRelease`, notifications and webhooks, SOPS, automated image updates, the
guides), the `docs/` folder and the README of flux2 for Flux 0.x, the stable releases; the CRD specifications, the API
references, the README and the changelogs of seven controllers (source, kustomize, helm, notification,
image-reflector, image-automation, source-watcher); Flagger, Flux Operator with the charts `flux-operator` and
`flux-instance`, and terraform-provider-flux (the documentation and the releases). 3,565 documents, 14,715 excerpts;
no new readers were needed.

- port `8908`; the Claude Code entry is `flux-docs`, address `http://127.0.0.1:8908/mcp`; the tools are `search_docs`
  and `read_section`;
- the version is a major (`version: "2"`), a minor (`"2.6"`) or an exact one (`"2.10.0"`); the latest version is
  2.10.0; the controllers and the companion projects are given with a prefix (`"helm-controller-1"`,
  `"flagger-1.45.0"`, `"flux-operator-0.62.0"`, `"terraform-1.10.0"`);
- not included: the CLI command reference of 2.x (the site generates it from the binary; the 0.x reference is
  present), pre-releases, the code and the tests, Flux v1, tofu-controller, weave-gitops, Kubernetes, Helm, Kustomize,
  SOPS and Terraform as separate projects;
- example question for the agent:
  `./df flux ask "How do I send a Slack message when a Kustomization fails to reconcile?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/flux/README.md](instances/flux/README.md).

### sealed-secrets

The documentation of Sealed Secrets — a Kubernetes controller and the `kubeseal` utility, from Bitnami, which encrypt
a `Secret` into a `SealedSecret` resource that can be committed to Git (bitnami/sealed-secrets): the README and
`docs/` from the last tag of every minor 0.1–0.41, the sealed-secrets.netlify.app site 0.18–0.41, the README of the
Helm chart from the tag of every minor of the chart 1.13–2.22, the changelog `RELEASE-NOTES.md` and the stable
releases (scopes, the rotation and the backups of keys, offline decryption, metrics). 314 documents, 1,061 excerpts;
no new readers were needed.

- port `8909`; the Claude Code entry is `sealed-secrets-docs`, address `http://127.0.0.1:8909/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major (`version: "0"`), a minor (`"0.41"`) or an exact one (`"0.41.2"`); the latest version is
  0.41.2; the chart is given with a prefix (`"chart-2"`);
- not included: pre-releases, the chart tags with a revision, the `bitnami/charts` chart, sealed-secrets-web, the code
  and the tests, Kubernetes, Helm and Kustomize as separate projects;
- example question for the agent: `./df sealed-secrets ask "How do I back up the sealing key and restore it in a new
  cluster?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/sealed-secrets/README.md](instances/sealed-secrets/README.md).

### prometheus

The documentation of Prometheus — a monitoring system and time series database of the CNCF (prometheus/prometheus) —
and of Alertmanager (prometheus/alertmanager): the `docs/` folder of the server from the last tag of every minor
1.8–3.15 (the configuration file, `scrape_config` and target discovery, relabeling, `remote_write`, recording and
alerting rules, `promtool`, PromQL, the HTTP API, storage, native histograms, the migration to 3.0), the `docs/`
folder of Alertmanager 0.21–0.34 (routes, receivers, silences, notification templates), the pages of the prometheus.io
site and the blog (a snapshot of 24 October 2026), the stable releases of both; the exporters `node_exporter`,
`blackbox_exporter` and `pushgateway` from the tag of every minor; the README of the Helm charts
`kube-prometheus-stack` and `prometheus` from the tag of every major; the Node.js client `prom-client` 1.0–15.1 and
its successor `@prometheus-io/client`. 1,390 documents, 5,410 excerpts; no new readers were needed.

- port `8910`; the Claude Code entry is `prometheus-docs`, address `http://127.0.0.1:8910/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major (`version: "3"`), a minor (`"3.15"`) or an exact one (`"3.15.1"`); the latest version is
  3.15.1, and the long-term support line is 3.13; the other parts are given with a prefix (`"alertmanager-0.34"`,
  `"node-exporter-1.12"`, `"kps-92"`, `"chart-29"`, `"prom-client-15"`);
- not included: the tags of the Go module `v0.35`–`v0.315`, pre-releases, the code and the tests, Prometheus Operator,
  Thanos, Mimir, the client libraries for other languages, Grafana and Kubernetes as separate projects;
- example question for the agent: `./df prometheus ask "How do I alert when the error rate of a service stays above 5%
  for ten minutes?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/prometheus/README.md](instances/prometheus/README.md).

### loki

The documentation of Grafana Loki — a log aggregation system that indexes only the labels of a stream, not the text
(grafana/loki): the `docs/sources` folder, from which the grafana.com/docs/loki site is built, from the last tag of
every minor 1.6–3.7 (architecture and components, deployment modes, installation with Helm, Docker and Tanka, the
upgrade notes, the full configuration reference, storage and schemas, labels and structured metadata, sending logs
through Alloy, Promtail, Fluent Bit and OpenTelemetry, LogQL, alerting and recording rules, the retention and deletion
of logs, multi-tenancy, limits, the HTTP API, `logcli`), the plain `docs/` folder 0.1–1.5, the README from the tag of
every minor, the stable GitHub releases and the changelog of the `loki` Helm chart 3.0–7.5; the README of the `loki`
chart for OSS from grafana-community/helm-charts (the chart moved there in March 2026) from the tag of every minor
7.0–20.0; the documentation of Loki Operator (`LokiStack`, the loki-operator.dev site) 0.4–0.12 and its changelog; the
third-party Node.js log transports `pino-loki` and `winston-loki` (the README of every version, the npm registry, the
releases). The `ghdocs-history-grafana` reader received a `shared_source` field: the Loki configuration reference is
inserted as a piece with `source="loki"`. 2,320 documents, 10,756 excerpts.

- port `8911`; the Claude Code entry is `loki-docs`, address `http://127.0.0.1:8911/mcp`; the tools are `search_docs`
  and `read_section`;
- the version is a major (`version: "3"`), a minor (`"2.9"`) or an exact one (`"3.7.9"`); the latest stable version is
  3.7.9; the other parts are given with a prefix (`"chart-6"`, `"community-chart-20"`, `"operator-0.12"`,
  `"pino-loki-3"`, `"winston-loki-6"`);
- not included: pre-releases, the releases of the chart for OSS and of the operator, Grafana, Alloy, Prometheus, pino
  and winston as separate projects, the code and the tests;
- example question for the agent:
  `./df loki ask "How do I keep logs for 30 days and delete older ones with the compactor?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/loki/README.md](instances/loki/README.md).

### htdp

The book "How to Design Programs, Second Edition" — Matthias Felleisen, Robert Bruce Findler, Matthew Flatt, Shriram
Krishnamurthi; MIT Press, 2018 — in the authors' online edition on htdp.org of 28 May 2026: the preface, the prologue,
six parts (Fixed-Size Data, Arbitrarily Large Data, Abstraction, Intertwined Data, Generative Recursion,
Accumulators), five intermezzos and the epilogue; each of the 528 exercises is a separate section, "Exercise N (exN)".
Next to the book stands the docs.racket-lang.org reference (Racket 9.3) of the teaching languages BSL, BSL+, ISL,
ISL+, ASL and of the libraries `2htdp/image`, `2htdp/universe`, `2htdp/batch-io`, `2htdp/abstraction`, `2htdp/web-io`,
`2htdp/itunes`, Planet Cute, `htdp/dir`. There is a new reader, `scribble`: the code tables and the grammar of
Scribble become code blocks, and the definition boxes become subheadings with the name of the function. 29 documents,
3,196 excerpts.

- port `8912`; the Claude Code entry is `htdp-book`, address `http://127.0.0.1:8912/mcp`; the tools are `search_docs`
  and `read_section`;
- there are no versions (`versions: false`); exercise N is found with the query "Exercise N exN";
- the corpus and the index are outside git (the text of the book is protected by copyright), and the corpus is in the
  archive;
- not included: the first edition, Racket in general, Typed Racket, the DrRacket guide, the pictures and the formulas;
- example question for the agent: `./df htdp ask "What does the design recipe say a template for a list-processing
  function should look like?"`;
- more detail in [instances/htdp/README.md](instances/htdp/README.md).

### go

The documentation of the Go language: the standard library from pkg.go.dev in every minor 1.0–1.27 (one document per
package; the identical text of several versions is one document with a list of the versions) and the toolchain
commands 1.4–1.27 (`go`, `gofmt`, `vet`, `cgo`, `pprof`…); the specification, the memory model, go1compat, the
assembler guide and GODEBUG from `doc/` of golang/go at 28 tags; the go.dev site from golang/website — Effective Go,
the FAQ, the tutorials, the modules reference, the release notes, the blog since 2009, A Tour of Go, the talks of the
Go team; the wiki, the design documents of the proposals, gopls; next to them, Go by Example, Learn Go with Tests, the
style guides of Google and Uber, the interview questions of rixtrayker/golang-interview. A new reader,
`ghdocs-history-godev`, expands the go.dev templates and the present format, and `pkgsite` received a `versions`
field. The preparation for the Ardan Labs certification is kept apart: the material of the Ultimate Go class
(ardanlabs/gotraining) and the sample service ardanlabs/service, with the ids `cert-…` and the titles "Ardan Labs …
(certification prep)". 3,901 documents, 37,123 excerpts.

- port `8913`; the Claude Code entry is `go-docs`, address `http://127.0.0.1:8913/mcp`; the tools are `search_docs`
  and `read_section`;
- Go versions (`versions: true`): the filter `"1.22"` or `"1.22.12"` keeps the library, the commands, `doc/` and the
  release notes;
- the corpus is in the archive, and git holds the passport and the excerpt cache;
- not included: the `golang.org/x/…` packages, third-party libraries, the Go source code, books (they are in
  `learning-go`);
- the learning plan for the backend in Go — an alternative to the NestJS plan in the full-stack family, with an Ardan
  Labs certification track — is in [instances/go/LEARNING.md](instances/go/LEARNING.md);
- example question for the agent: `./df go ask "Since which Go release is a loop variable created per iteration?"`;
- more detail in [instances/go/README.md](instances/go/README.md).

### learning-go

Books for learning Go: "Learning Go, 2nd Edition" (Jon Bodner; O'Reilly, 2024) and "Go by Example: Programmer's guide
to idiomatic and testable code" (Inanc Gumus; Manning, 2025) from the user's PDFs, where every chapter and every
exercise is a separate section; the code of the first book from the 28 repositories of learning-go-book-2e; "100 Go
Mistakes and How to Avoid Them" (100go.co) and "Go 101" (go101.org). There is a new reader, `pdf-book`: it recognises
headings by font size and typeface and code by a monospaced typeface with indentation, and it places margin notes
after the code block. 549 documents, 3,656 excerpts.

- port `8914`; the Claude Code entry is `learning-go-book`, address `http://127.0.0.1:8914/mcp`; the tools are
  `search_docs` and `read_section`;
- there are no versions (`versions: false`);
- the corpus and the index are outside git (the rights to the books do not allow publishing the text), and the corpus
  is in the archive;
- not included: the official Go documentation (it is in the `go` instance), the pictures of the books;
- example question for the agent: `./df learning-go ask "Why does the book say accept interfaces, return structs?"`;
- more detail in [instances/learning-go/README.md](instances/learning-go/README.md).

### sqlc

The documentation of sqlc (sqlc-dev/sqlc) — a generator of typed Go code from SQL queries: the docs.sqlc.dev site from
the tag of every minor version 0.1–1.31 (the tutorials for PostgreSQL, MySQL and SQLite, the how-tos, the reference of
the `sqlc.yaml` configuration, of query annotations, of macros and of data types, the guide "Using Go and pgx"), the
changelog, and the schemas, queries and configuration of the examples. `ghdocs-history` with the `sphinx` field reads
the reStructuredText pages of Sphinx. 367 documents, 1,064 excerpts.

- port `8916`; the Claude Code entry is `sqlc-docs`, address `http://127.0.0.1:8916/mcp`; the tools are `search_docs`
  and `read_section`;
- sqlc versions (`versions: true`): the filter is `"1"`, `"1.27"` or `"1.27.0"`;
- the corpus is in the archive, and git holds the passport and the excerpt cache;
- not included: the generated code of the examples, the plugins for other languages as projects, PostgreSQL, pgx and
  goose (separate instances);
- example question for the agent: `./df sqlc ask "How do I make a WHERE filter optional with sqlc.narg?"`;
- more detail in [instances/sqlc/README.md](instances/sqlc/README.md).

### pgx

The documentation of pgx (github.com/jackc/pgx) — a PostgreSQL driver and toolkit for Go: the package reference from
pkg.go.dev for every minor version of v5 (5.0–5.11) and v4 (4.0–4.18) — pgx, pgxpool, pgconn, pgtype, pgproto3,
stdlib, tracelog; the README of pgx, pgconn and pgproto3 from the tag of every minor 2.0–5.11; the changelogs of 4.x
and 5.x; the code of the examples. 229 documents, 2,658 excerpts.

- port `8915`; the Claude Code entry is `pgx-docs`, address `http://127.0.0.1:8915/mcp`; the tools are `search_docs`
  and `read_section`;
- pgx versions (`versions: true`): the filter is `"5"`, `"4"`, `"5.7"` or `"5.7.6"`;
- the corpus is in the archive, and git holds the passport and the excerpt cache;
- not included: the wiki of the repository, the separate modules of the v4 era (pgconn, pgtype, pgproto3, puddle),
  PostgreSQL and sqlc;
- example question for the agent: `./df pgx ask "How do I scan rows into a slice of structs with pgx v5?"`;
- more detail in [instances/pgx/README.md](instances/pgx/README.md).

### goose

The documentation of goose (pressly/goose) — a database migration tool and library for Go: the pressly.github.io/goose
site from the gh-pages branch (SQL annotations, the CLI commands, `Provider`, a custom version store, environment
variables) and the authors' blog; the README and the examples from the tag of every minor 2.0–3.29; the pkg.go.dev
reference 3.0–3.29; the changelog; the code of the examples. `ghdocs-history-html` with the fields `start` and `end`
reads the MkDocs site. 119 documents, 551 excerpts.

- port `8917`; the Claude Code entry is `goose-docs`, address `http://127.0.0.1:8917/mcp`; the tools are `search_docs`
  and `read_section`;
- goose versions (`versions: true`): the filter is `"3"`, `"3.24"` or an exact version; the site and the blog have no
  version;
- the corpus is in the archive, and git holds the passport and the excerpt cache;
- not included: SQL and databases, sqlc, pgx and golang-migrate (separate instances);
- example question for the agent: `./df goose ask "How do I embed SQL migrations in the binary with goose?"`;
- more detail in [instances/goose/README.md](instances/goose/README.md).

### golang-migrate

The documentation of golang-migrate (github.com/golang-migrate/migrate) — a database migration tool and library for
Go: README, GETTING_STARTED, MIGRATIONS, FAQ, CLI and the README of every database driver and every migration source
from the tag of every minor 1.2–4.20, the release notes, the pkg.go.dev reference 4.0–4.20 (migrate, database, source,
the drivers postgres, pgx, pgx/v5, the sources file and iofs). 232 documents, 604 excerpts.

- port `8918`; the Claude Code entry is `golang-migrate-docs`, address `http://127.0.0.1:8918/mcp`; the tools are
  `search_docs` and `read_section`;
- versions (`versions: true`): the filter is `"4"`, `"4.18"` or `"4.18.3"`;
- the corpus is in the archive, and git holds the passport and the excerpt cache;
- not included: the pkg.go.dev reference of the other drivers and sources (only their READMEs are present), SQL,
  goose, sqlc, pgx;
- example question for the agent: `./df golang-migrate ask "How do I fix a dirty database version?"`;
- more detail in [instances/golang-migrate/README.md](instances/golang-migrate/README.md).

### oapi-codegen

The documentation of oapi-codegen (github.com/oapi-codegen/oapi-codegen) — a generator of Go code from OpenAPI 3
documents — together with the libraries that the generated code rests on: the README, `docs/` and the READMEs of the
examples from the tag of every minor version 1.0–2.8, the releases, the code of the examples without the generated
files; `github.com/oapi-codegen/runtime` and `nethttp-middleware` on pkg.go.dev; kin-openapi — the README from the tag
of every minor version 0.1–0.152 and the reference of openapi3, openapi3filter and routers for the last twelve
releases. 473 documents, 2,452 excerpts.

- port `8919`; the Claude Code entry is `oapi-codegen-docs`, address `http://127.0.0.1:8919/mcp`; the tools are
  `search_docs` and `read_section`;
- versions (`versions: true`): every library has its own numbering (oapi-codegen 2.x, kin-openapi 0.x);
- the corpus is in the archive, and git holds the passport and the excerpt cache;
- not included: the internal packages of the generator, the kin-openapi reference before 0.141, the OpenAPI
  specification, the generators of TypeScript clients (separate instances);
- example question for the agent:
  `./df oapi-codegen ask "How do I generate a strict net/http server and validate requests?"`;
- more detail in [instances/oapi-codegen/README.md](instances/oapi-codegen/README.md).

### golang-x

The documentation of three golang.org/x modules — packages of the Go project outside the standard library — from
pkg.go.dev at every minor version: `golang.org/x/crypto` (only `argon2` and `bcrypt`, 0.1–0.58), `golang.org/x/sync`
(`errgroup`, `semaphore`, `singleflight`, `syncmap`, 0.1–0.24), `golang.org/x/time` (`rate`, 0.1–0.16). 27 documents,
120 excerpts.

- port `8920`; the Claude Code entry is `golang-x-docs`, address `http://127.0.0.1:8920/mcp`; the tools are
  `search_docs` and `read_section`;
- versions (`versions: true`): every module has its own 0.x numbering;
- the corpus is in the archive, and git holds the passport and the excerpt cache;
- not included: the other packages of x/crypto and the other golang.org/x modules, the standard library (the `go`
  instance);
- example question for the agent: `./df golang-x ask "How do I limit an errgroup to five goroutines?"`;
- more detail in [instances/golang-x/README.md](instances/golang-x/README.md).

### golang-jwt

The documentation of golang-jwt (github.com/golang-jwt/jwt) — an implementation of JSON Web Token for Go: the site
golang-jwt.github.io/jwt (the jwt-docs repository), README, MIGRATION_GUIDE, VERSION_HISTORY and SECURITY from the tag
of every minor version 3.0–5.3, the release notes, the pkg.go.dev reference of v5 (5.0–5.3) and v4 (4.0–4.5) together
with the subpackage `request`. 63 documents, 510 excerpts.

- port `8921`; the Claude Code entry is `golang-jwt-docs`, address `http://127.0.0.1:8921/mcp`; the tools are
  `search_docs` and `read_section`;
- versions (`versions: true`): the filter is `"5"`, `"4"`, a minor or an exact version; the site has no version;
- the corpus is in the archive, and git holds the passport and the excerpt cache;
- not included: the JWT and JOSE specifications (the `webstandards` instance), other JWT and JWE libraries;
- example question for the agent:
  `./df golang-jwt ask "How do I restrict the accepted signing algorithm when parsing?"`;
- more detail in [instances/golang-jwt/README.md](instances/golang-jwt/README.md).

### coder-websocket

The documentation of coder/websocket (github.com/coder/websocket, formerly nhooyr.io/websocket) — a minimal WebSocket
library for Go on top of `net/http` and `context`: the README and the READMEs of the examples from the tag of every
minor version 0.1–1.8, the pkg.go.dev reference under the new path (1.8) and under the old one, `nhooyr.io/websocket`
(1.0–1.8), the code of the chat and echo examples, the releases. 78 documents, 280 excerpts.

- port `8922`; the Claude Code entry is `coder-websocket-docs`, address `http://127.0.0.1:8922/mcp`; the tools are
  `search_docs` and `read_section`;
- versions (`versions: true`): the filter is `"1.8"` or an exact version;
- the corpus is in the archive, and git holds the passport and the excerpt cache;
- not included: RFC 6455 and the browser API (the `webstandards` and `mdn` instances), gorilla/websocket and
  socket.io;
- example question for the agent: `./df coder-websocket ask "How do I restrict which origins may open a WebSocket?"`;
- more detail in [instances/coder-websocket/README.md](instances/coder-websocket/README.md).

### river

The documentation of River (github.com/riverqueue/river) — a job queue for Go on PostgreSQL: the site
riverqueue.com/docs (the built HTML of the pages, together with River Pro), the README and `docs/` from the tag of
every minor version 0.0–0.50, the changelog, the pkg.go.dev reference of river, rivermigrate, rivertest and riverlog
for the last twenty minor versions. 201 documents, 1,279 excerpts.

- port `8924`; the Claude Code entry is `river-docs`, address `http://127.0.0.1:8924/mcp`; the tools are `search_docs`
  and `read_section`;
- versions (`versions: true`): the filter is `"0.50"` or an exact version; the site has no version;
- the corpus is in the archive, and git holds the passport and the excerpt cache;
- not included: the source files of the site, the clients for other languages, the separate driver modules, PostgreSQL
  and pgx (separate instances);
- example question for the agent: `./df river ask "How do I insert a job in the same transaction as my data?"`;
- more detail in [instances/river/README.md](instances/river/README.md).

### testcontainers-go

The documentation of testcontainers-go (github.com/testcontainers/testcontainers-go) — a Go library that starts
temporary Docker containers from tests: the site golang.testcontainers.org from the tag of every minor version
0.0–0.44 (quick start, containers, waiting, networks, compose, Ryuk, configuration, CI; the postgres, redis and
compose modules), the pkg.go.dev reference of the core, of `wait`, of `network` and of the postgres module, the
releases. 451 documents, 1,914 excerpts.

- port `8923`; the Claude Code entry is `testcontainers-go-docs`, address `http://127.0.0.1:8923/mcp`; the tools are
  `search_docs` and `read_section`;
- versions (`versions: true`): the filter is `"0.44"` or an exact version;
- the corpus is in the archive, and git holds the passport and the excerpt cache;
- not included: the other seventy modules, testcontainers for other languages, Docker and PostgreSQL (separate
  instances);
- example question for the agent: `./df testcontainers-go ask "How do I reset a Postgres container between tests?"`;
- more detail in [instances/testcontainers-go/README.md](instances/testcontainers-go/README.md).

### golangci-lint

The documentation of golangci-lint (golangci/golangci-lint) — a fast runner of Go linters and formatters: the site
golangci-lint.run from the tag of every minor version 2.0–2.15 (installing locally and in CI, `.golangci.yml` of
version 2, the CLI, linters and formatters, false positives, plugins, integrations, migration from v1, FAQ; the Hugo
shortcodes are expanded), the site data (the list of linters and formatters) and the changelogs of v2 and v1. 156
documents, 387 excerpts.

- port `8925`; the Claude Code entry is `golangci-lint-docs`, address `http://127.0.0.1:8925/mcp`; the tools are
  `search_docs` and `read_section`;
- versions (`versions: true`): the filter is `"2"`, `"1"`, `"2.15"` or an exact version; the site data has no version;
- the corpus is in the archive, and git holds the passport and the excerpt cache;
- not included: the reference file `.golangci.reference.yml` (it is larger than the limit of the code reader), the
  documentation of the linters themselves, the v1 site;
- example question for the agent:
  `./df golangci-lint ask "How do I exclude generated files and report only new issues?"`;
- more detail in [instances/golangci-lint/README.md](instances/golangci-lint/README.md).

### claude-code

The documentation of Claude Code — Anthropic's agent for programming in the terminal, in an IDE, in the desktop app
and in the browser: the whole site code.claude.com/docs in English (settings and permissions, `CLAUDE.md` and memory,
skills, subagents, hooks, MCP, plugins and marketplaces, mods, administration, the reference of the CLI, of the
commands and of the environment variables, the Agent SDK, What's New), the per-version changelog of Claude Code
0.2.21–2.1.312 and the table of npm versions; the Agent SDK for TypeScript and Python (changelogs, READMEs, examples,
npm and PyPI); claude-code-action at the tags v1.0.264 and v0.0.63; the examples of the repository
anthropics/claude-code; Claude Tag (Claude in Slack) from claude.com/docs; the official skills of anthropics/skills
and the marketplace claude-plugins-official; the community handbook sfrangulov/claude-code-handbook-ru, in Russian.
1,795 documents, 17,824 excerpts.

- port `8926`; the Claude Code entry is `claude-code-docs`, address `http://127.0.0.1:8926/mcp`; the tools are
  `search_docs` and `read_section`;
- versions (`versions: true`): Claude Code — `"2.1"` or an exact version; the Agent SDK — `"agent-sdk-ts-0.3"`,
  `"agent-sdk-py-0.2"`; claude-code-action — `"action-1.0"`; the site, Claude Tag, the skills, the plugins and the
  handbook have no version;
- the handbook in Russian is found with Russian words: the field `cyrillic_words` turns Cyrillic into words of the
  index;
- the corpus is in the archive, and git holds the passport and the excerpt cache;
- not included: the translations of the site, the rest of claude.com/docs (the Claude apps), the Anthropic API (the
  `anthropic-api` instance), the pages that the handbook links to;
- example question for the agent: `./df claude-code ask "Which hook event can block a tool call, and how?"`;
- more detail in [instances/claude-code/README.md](instances/claude-code/README.md).

### angular

The Angular documentation, in English, every stable minor line 2.0–22.2 (67 lines), and also AngularJS 1.0 and
1.2–1.8, Angular Material and the CDK 5.0–22.2 and the Angular CLI. The guides, the tutorials and the error reference
of angular.dev and angular.io come from the tags of angular/angular (`adev/src/content` 17.0–22.2, `aio/content`
4.0–17.3), with the code of the examples substituted in; the API reference comes from the code at every minor tag (the
symbols and the declarations come from the golden files of the public API, the description comes from the JSDoc of the
types in the npm tarball); the API and CLI reference of the sites angular.dev v18–v22 and v4–v17.angular.io;
v2.angular.io; AngularJS from code.angularjs.org; Material and the CDK from `material2-docs-content`; the old CLI
documentation 1.0–8.3; the changelogs, the CLI releases up to 12.0, the READMEs of the repositories and of the
packages, the npm registry of 12 packages. For this, the readers `adev-html`, `ng2-site`, `angularjs-docs`
(`engine/readers/ngsites.py`) and `ng-api-history` (`engine/readers/ngapi.py`) and the field `ng_docs` in
`ghdocs-history` (`engine/readers/_ngdocs.py`) were added, and for the API reference of Material and the CDK 6.0–6.3
the reader `npm-dts-api` (`engine/readers/npmdtsapi.py`, the types of the npm tarball). 26,145 documents, 96,473
excerpts; the vectors are computed on the GPU.

- port `8927`; the Claude Code entry is `angular-docs`, address `http://127.0.0.1:8927/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-angular`, embedding model `bge-small`;
- the version is a major (`version: "22"`, `"17"`), AngularJS is `"1"`, the old CLI documentation 1.x is `"cli-1"`;
  when no version is named, the answer is for 22, and where 21 differs, the model gives both ways (22 and 21 have 30%
  and 28% of the downloads of `@angular/core` in the week before 28 October 2026);
- not included: the guides 2.0–2.3 (they lived in the angular.io repository without tags, as Jade templates),
  pre-releases, RxJS (the `rxjs` instance), NgRx, Nx, Ionic, AngularFire;
- example question for the agent: `./df angular ask "How does linkedSignal differ from computed, and since which
  version is it stable?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/angular/README.md](instances/angular/README.md).

### solidjs

The SolidJS documentation, in English, for every stable release, and also Solid Router, SolidStart, Solid Meta and
Solid Primitives. The site docs.solidjs.com (the repository solidjs/solid-docs, which has no tags) is taken as a
snapshot of the moment just before each next release: the core for the releases of solid-js 1.8–1.9, the Router, Start
and Meta sections for the releases of their own packages; the old documentation of solidjs.com 1.0–1.8
(`documentation/` in solidjs/solid until 22 July 2021, then solid-docs-legacy); the release candidate of Solid 2.0
(2.0.0-rc.19, the branch `v2-rebuild`) — the only unstable layer, with a mark in every document; the changelogs
without pre-releases, the GitHub releases of solid and solid-start, the README of every stable version and the npm
registry of eight packages and of 85 `@solid-primitives/*` packages. For this, the readers `ghsite-dated-prefixed` and
`changelog-named-prefixed` (`engine/readers/ghdatedprefix.py`) were added: they put the package prefix before the
version, so that Router 1.0 and Start 1.x do not get mixed with solid-js 1.x. 4,149 documents, 13,687 excerpts; the
vectors are computed on the GPU.

- port `8928`; the Claude Code entry is `solidjs-docs`, address `http://127.0.0.1:8928/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-solidjs`, embedding model `bge-small`;
- the version is a solid-js line (`version: "1.9"`, `"1"`), the release candidate is `"2.0.0-rc.19"`, the other
  packages take a prefix (`"router-0.15"`, `"start-2"`, `"primitives-storage-4"`); when no version is named, the
  answer is for 1.9 (over 95% of the downloads of solid-js in the week before 28 October 2026);
- not included: pre-releases other than the 2.0 release candidate, the translations of the old documentation, Kobalte,
  Solid UI, TanStack;
- example question for the agent: `./df solidjs ask "How does createResource handle errors, and what changed in Solid
  1.8?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/solidjs/README.md](instances/solidjs/README.md).

### vue

The Vue.js documentation, in English, for every stable release, and also Vue Router, Pinia, Vuex and Vue Test Utils.
The vuejs.org sites have no tags, so each of them is taken as a snapshot of the moment just before each next release
of vue: vuejs.org (vuejs/docs) for the releases 3.0–3.5, v2.vuejs.org for the releases 2.0–2.7, the old vuejs.org of
the same repository for the releases 0.7–1.0; the documentation of Router 4.0–5.4 and vue-router 0.5–3.6, Pinia
2.0–4.1, Vuex 0.3–4.1, Test Utils 2.0–2.5 and 1.0–1.3 comes from the tag of every minor version; the Vue 3 migration
guide, the blog (the new one and the old one), the accepted RFCs; the changelogs without pre-releases, except the
changelog of the Vue 3.6 pre-release (alpha, beta, release candidate), which has a mark in the title of every
document; the GitHub releases of Vue 2, Test Utils and create-vue; the README of every stable version and the npm
registry of nine packages. For this, the readers `ghsite-dated-vue`, `ghdocs-history-vue` and `ghdocs-vue`
(`engine/readers/ghvue.py`) were added: a page with two texts — one for the Options API and one for the Composition
API — gets captions that name the style, the version marks in headings become a line under them, and the VitePress
containers and the Hexo markup become plain text. 5,452 documents, 16,953 excerpts; the vectors are computed on the
GPU.

- port `8929`; the Claude Code entry is `vue-docs`, address `http://127.0.0.1:8929/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-vue`, embedding model `bge-small`;
- the version is a vue line (`version: "3.5"`, `"2.7"`, `"3"`), the other packages take a prefix (`"router-4.6"`,
  `"pinia-3.0"`, `"vuex-4.1"`, `"test-utils-2.4"`); when no version is named, the answer is for 3.5 (about 85% of the
  downloads of vue in the week before 29 October 2026), and the style is the Composition API with `<script setup>`,
  unless the user writes in the Options API;
- not included: the other pre-releases, translations, Nuxt, Vuetify, Quasar, PrimeVue, Vite itself; VueUse is in the
  `vueuse` instance;
- member of the Vue family (section "Instance families"): start it together with `vueuse`;
- example question for the agent: `./df vue ask "How does defineModel work, and since which version is it stable?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/vue/README.md](instances/vue/README.md).

### vueuse

The VueUse documentation, in English — VueUse is a collection of composable functions for Vue (state and browser
storage, elements and the DOM, sensors, network, `watch` helpers, utilities, components, integrations, helpers for Vue
Router, RxJS, Firebase, Electron, mathematics). The site vueuse.org lives in the code repository vueuse/vueuse (the
folder `packages/`, where the page of a function lies next to its code) and is taken from the last tag of every minor
version 4.0–15.0; the function pages of the lines 2.x and 3.x of 2020 (there are no tags) are taken as a snapshot of
the main branch at every release; the GitHub releases, the README of every stable version of `@vueuse/core` and the
npm registry of ten `@vueuse/*` packages; the separate projects of the organisation, which have their own numbering —
the documentation of `@vueuse/motion` 1.0–3.0 and `@vueuse/gesture` 1.0–2.0, the README and the registry of
`@vueuse/sound` and `@vueuse/head`, the changelog of motion, the releases of head. The reader is the same `ghvue` as
in the `vue` instance. 2,922 documents, 6,226 excerpts; the vectors are computed on the GPU.

- port `8930`; the Claude Code entry is `vueuse-docs`, address `http://127.0.0.1:8930/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-vueuse`, embedding model `bge-small`;
- the version is a VueUse line (`version: "14.4"`, `"10.11"`, `"14"`), the separate projects take a prefix
  (`"motion-3"`, `"gesture-2"`, `"sound-2"`, `"head-2"`); when no version is named, the answer is for 14.4, and for
  Vue 2 it is for 10.11 (the majors 10 and 14 have 29% and 28% of the downloads of `@vueuse/core` in the week before
  29 October 2026); where the lines differ, the answer covers both;
- not included: pre-releases, Vue itself (the `vue` instance), Nuxt, Unhead;
- member of the Vue family (section "Instance families"): start it together with `vue`;
- example question for the agent: `./df vueuse ask "How do I persist state with useStorage, and what changed in it
  since VueUse 10?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/vueuse/README.md](instances/vueuse/README.md).

### svelte

The Svelte documentation, in English, and also the CLI `sv`, `@sveltejs/vite-plugin-svelte` and `svelte-check`. The
documentation, the tutorial and the FAQ of svelte.dev live in the compiler repository sveltejs/svelte and are taken
from the last tag of every minor version 3.0–5.57; the guide of Svelte 1.x–2.x (v2.svelte.dev, there are no tags) is
taken as a snapshot at every release; svelte.dev as it is today provides the Svelte 5 tutorial, the blog since 2016,
the examples and the AI section; the documentation of `sv` and vite-plugin-svelte comes from the tags, and so do the
notes of language tools; the changelogs without pre-releases, the releases of svelte-check, the README of every stable
version and the npm registry of four packages. `slug_rewrite` removes the ordering numbers from the page names, so
that the editions of different versions merge; the module reference, generated from the types, comes from the
svelte.dev repository at every release since June 2024. 2,490 documents, 6,492 excerpts; the vectors are computed on
the GPU.

- port `8931`; the Claude Code entry is `svelte-docs`, address `http://127.0.0.1:8931/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-svelte`, embedding model `bge-small`;
- the version is a svelte line (`version: "5.57"`, `"5"`, `"4.2"`), the other packages take a prefix (`"sv-1.1"`,
  `"vite-plugin-svelte-7"`, `"svelte-check-4"`); when no version is named, the answer is for 5.57 (Svelte 5 has about
  85% of the downloads in the week before 29 October 2026), and for Svelte 4 code it is for 4.2;
- not included: SvelteKit, the adapters and Sapper (the `sveltekit` instance), pre-releases, third-party libraries,
  Vite itself;
- example question for the agent: `./df svelte ask "How do snippets replace slots in Svelte 5?"`;
- the corpus and the raw store have been in the archive from the very start;
- member of the Svelte family (section "Instance families"): start it together with `sveltekit`;
- more detail in [instances/svelte/README.md](instances/svelte/README.md).

### sveltekit

The SvelteKit documentation, in English, and also the documentation of the adapters, of `@sveltejs/package`, of
`@sveltejs/enhanced-img` and of Sapper. `documentation/docs` and the FAQ of the repository sveltejs/kit are taken from
the last tag of every minor version 1.0–3.1; the module reference (`$app/*`, `$env/*`, `@sveltejs/kit`), which the
site generates from the types, comes from the svelte.dev repository at every release since June 2024; the SvelteKit
tutorial from svelte.dev; the Sapper documentation from the tags; the changelogs without pre-releases, the README of
every stable version and the npm registry of `@sveltejs/kit`, of seven adapters (auto, node, static, vercel, netlify,
cloudflare, bun), of package, enhanced-img, create-svelte and sapper. 1,940 documents, 4,644 excerpts; the vectors are
computed on the GPU.

- port `8932`; the Claude Code entry is `sveltekit-docs`, address `http://127.0.0.1:8932/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-sveltekit`, embedding model `bge-small`;
- the version is a Kit line (`version: "2.70"`, `"2"`, `"3.1"`), the other packages take a prefix (`"adapter-node-5"`,
  `"package-2"`, `"sapper-0.29"`); when no version is named, the answer is for 2.70 (SvelteKit 2 has most of the
  downloads in the week before 29 October 2026); where 3.x differs, the answer covers both;
- not included: the `1.0.0-next` pre-releases, Svelte itself, `sv`, vite-plugin-svelte (the `svelte` instance), the
  adapter `cloudflare-workers`;
- example question for the agent: `./df sveltekit ask "How do form actions work, and what changed in SvelteKit 2?"`;
- the corpus and the raw store have been in the archive from the very start;
- member of the Svelte family (section "Instance families"): start it together with `svelte`;
- more detail in [instances/sveltekit/README.md](instances/sveltekit/README.md).

### d3

The D3 documentation, in English — the documentation of a data visualisation library and of all its modules. The site
d3js.org (the folder `docs/` of the repository d3/d3) is taken at every release of d3 since 7.8.5; the API reference
of 3.x (the former wiki, the repository d3/d3-3.x-api-reference); the README of the d3 package and of 42 modules (30
current ones, four removed from the package and eight outside it) for every stable version — until 2023 this README
was the reference of D3 4.0–7.8; `API.md` and `CHANGES.md` of the d3 package; the GitHub releases and the npm registry
of all 43 packages; 500 Observable notebooks of the D3 team (the gallery, Learn D3, examples for every module), read
by the new reader `observable-collections`. 3,044 documents, 10,300 excerpts; the vectors are computed on the GPU.

- port `8933`; the Claude Code entry is `d3-docs`, address `http://127.0.0.1:8933/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-d3`, embedding model `bge-small`;
- the version is a d3 line (`version: "7.9"`, `"7"`, `"3.5"`), the modules take a prefix (`"d3-scale-4"`,
  `"d3-array-3.2"`, `"d3-sankey-0.12"`); when no version is named, the answer is for 7.9 (D3 7 has about 95% of the
  downloads in the week before 29 October 2026), and for D3 3 code it is for 3.5;
- not included: pre-releases, the archived 3.x plugins (`d3/d3-plugins`), Observable Plot, TopoJSON;
- example question for the agent: `./df d3 ask "How does selection.join work, and what did it replace?"`;
- the corpus and the raw store have been in the archive from the very start;
- member of the D3 family (section "Instance families"): start it together with `observable-plot`;
- more detail in [instances/d3/README.md](instances/d3/README.md).

### observable-plot

The Observable Plot documentation, in English — Observable Plot is a charting library built on D3 by the Observable
team. The Plot site (the folder `docs/` of the repository observablehq/plot) is taken from the tag of every release
0.6.6–0.6.17; the README of every stable version 0.1–0.6.17 (before 0.6.6 the README was the whole reference); the
changelogs of 2021–2025, one document per release; the npm registry; 102 Observable notebooks from the Plot
collections (the old documentation, examples, cheat sheets, a course). 380 documents, 2,443 excerpts; the vectors are
computed on the GPU.

- port `8934`; the Claude Code entry is `observable-plot-docs`, address `http://127.0.0.1:8934/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-observable-plot`, embedding model `bge-small`;
- the version is a Plot release (`version: "0.6"`, `"0.6.17"`, `"0.4"`); when no version is named, the answer is for
  0.6.17 (the 0.6 line has about 99.8% of the downloads in the week before 29 October 2026);
- not included: pre-releases, the GitHub releases (they are the same entries as in the changelog), D3 itself (the `d3`
  instance), Observable Framework;
- example question for the agent: `./df observable-plot ask "How do I make a histogram with Plot.binX?"`;
- the corpus and the raw store have been in the archive from the very start;
- member of the D3 family (section "Instance families"): start it together with `d3`;
- more detail in [instances/observable-plot/README.md](instances/observable-plot/README.md).

### threejs

The three.js documentation, in English — three.js is a 3D graphics library for the browser. The site threejs.org (the
folders `docs/` and `manual/` of the repository mrdoob/three.js) is taken from the tag of every release r54–r186: the
API reference, the add-ons reference (controls, loaders, post-processing, TSL) and the guide, in three layouts over 13
years, which the reader `ghdocs-history-three` reduces to one text; 607 official examples of r186 with their full
code; the wiki (Migration Guide, Three.js Shading Language, the editor, the JSON formats); the README of every stable
version and the npm registry of `three`; the release notes r1–r186. 6,483 documents, 29,897 excerpts; the vectors are
computed on the GPU.

- port `8935`; the Claude Code entry is `threejs-docs`, address `http://127.0.0.1:8935/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-threejs`, embedding model `bge-small`;
- the version is the name of a three.js release (`version: "r186"`, `"r170"`), as on the site and in the changelog;
  the README and the npm registry take the npm number (`"0.186"`); when no release is named, the answer is for r186
  (28% of the downloads in the week before 29 October 2026; r170 has 14%);
- not included: the translations of the site, pre-releases, React Three Fiber and drei (the `react-three-fiber`
  instance), A-Frame;
- example question for the agent: `./df threejs ask "How do I load a glTF model and play its animation?"`;
- the corpus and the raw store have been in the archive from the very start;
- member of the three.js family (section "Instance families"): start it together with `react-three-fiber`;
- more detail in [instances/threejs/README.md](instances/threejs/README.md).

### react-three-fiber

The React Three Fiber documentation, in English — React Three Fiber is a React renderer for three.js — and the
documentation of drei, a library of ready-made components by the same team, pmndrs. The Fiber documentation
(docs.pmnd.rs, the folder `docs/` of the repository, in 1.x–6.x the folder `markdown/`) is taken from the last tag of
every minor version 1.0–9.8; the drei documentation (`docs/`) is taken from the tag of every minor version 10.0–10.7,
and for drei 1.5–9.x the corpus holds the README, which was the whole reference; the README of every stable version
and the npm registry of `@react-three/fiber`, `react-three-fiber`, `@react-three/drei`, `drei` and
`@react-three/test-renderer`; the GitHub releases of both repositories. 1,547 documents, 4,285 excerpts; the vectors
are computed on the GPU.

- port `8936`; the Claude Code entry is `react-three-fiber-docs`, address `http://127.0.0.1:8936/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-react-three-fiber`, embedding model `bge-small`;
- the version is a Fiber line (`version: "9.8"`, `"9"`, `"8.18"`), drei and test-renderer take a prefix
  (`"drei-10.7"`, `"drei-9"`, `"test-renderer-9"`); when no version is named, the answer is for Fiber 9.8 and drei
  10.7 (Fiber 9 has 82% of the downloads in the week before 29 October 2026, Fiber 8 has 18%);
- not included: pre-releases, three.js itself (the `threejs` instance), `@react-three/rapier`, `postprocessing`, `xr`
  and the other pmndrs libraries, the Fiber minor 8.4 (its publication commit is not in the repository);
- example question for the agent: `./df react-three-fiber ask "How do I animate a mesh with useFrame?"`;
- the corpus and the raw store have been in the archive from the very start;
- member of the three.js family (section "Instance families"): start it together with `threejs`;
- more detail in [instances/react-three-fiber/README.md](instances/react-three-fiber/README.md).

### cloudflare

The Cloudflare documentation, in English: the whole site developers.cloudflare.com — the developer platform (Workers,
Pages, R2, D1, KV, Durable Objects, Queues, Workflows, Workers AI, Agents and so on), DNS, cache and CDN, rules,
SSL/TLS, WAF, DDoS protection, Zero Trust and Cloudflare One, the network services, the changelog posts — as a current
snapshot (the site has no versions); the README of every stable version of `wrangler`, `@cloudflare/workers-types`,
`miniflare`, `create-cloudflare`, `@cloudflare/vitest-pool-workers` and its successor `@cloudflare/vitest-plugin`; the
changelogs of four packages of the repository workers-sdk. 10,198 documents, 65,309 excerpts; the vectors are computed
on the GPU.

- port `8937`; the Claude Code entry is `cloudflare-docs`, address `http://127.0.0.1:8937/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-cloudflare`, embedding model `bge-small`;
- only the packages have a version: `wrangler` without a prefix (`version: "4"`), the others with a prefix
  (`"miniflare-4"`, `"create-cloudflare-2"`, `"vitest-pool-workers-0"`, `"vitest-plugin-1"`, `"workers-types-4"`); the
  pages of the site carry no version;
- not included: the pre-releases of the packages, the listing pages of the changelog (they repeat the posts), the API
  reference of the REST API (`/api/` of the site, which is not in the sitemap);
- example question for the agent: `./df cloudflare ask "How do I bind a KV namespace to a Worker?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/cloudflare/README.md](instances/cloudflare/README.md).

### deno

The Deno documentation, in English: the site docs.deno.com (Runtime, `deno.json`, permissions, compatibility with
Node.js and npm, the CLI reference, tests, Web API, Deno KV, Deno Deploy, the linter rules, guides and examples) for
every minor version 1.37–2.9, the old guide 1.0–1.36, the API reference from the type files `lib.deno.*.d.ts` of every
minor version 1.0–2.9, `Releases.md` and the GitHub releases, the npm registry of `deno`, every post of the deno.com
blog, the JSR documentation, the standard library `@std/*` — 31 packages for every stable minor version and 12
packages without a 1.0 for every 0.x minor version, with the mark "Unstable" — and the release log of `@std`. 6,727
documents, 30,557 excerpts; the vectors are computed on the GPU.

- port `8938`; the Claude Code entry is `deno-docs`, address `http://127.0.0.1:8938/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-deno`, embedding model `bge-small`;
- version: Deno without a prefix (`version: "2"`, `"2.9"`, `"1.46"`), the `@std` packages with a prefix
  (`"std-fs-1.0"`, `"std-datetime-0.225"`); the blog and JSR carry no version; when no version is named, the documents
  of the 1.x era stand five places lower;
- the API reference is read by `ghcode-history-dts`: it makes a section for every declaration of the `Deno` namespace
  (`function Deno.readFile`, `Deno.Kv.atomic()`);
- not included: pre-releases and canary builds, the generated pages of docs.deno.com/api, the monolithic
  `deno.land/std` up to 0.196 and `deno.land/x`, Fresh;
- example question for the agent: `./df deno ask "How do I use an npm package in Deno?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/deno/README.md](instances/deno/README.md).

### bun

The Bun documentation, in English: bun.com/docs (the runtime, `bunfig.toml`, compatibility with Node.js, `Bun.serve`,
`Bun.file`, `bun:sqlite`, the shell `Bun.$`, the package manager and workspaces, the bundler and `--compile`,
`bun test`, `bun lint`, guides) for every stable patch 1.0.0–1.4.4 and the last patch of every minor version 0.1–0.8,
the API reference from the types of `packages/bun-types` for the same versions, the GitHub releases, the npm registry
of `bun`, `bun-types` and `@types/bun`, the tags of the Docker image `oven/bun` from Docker Hub, every post of the
bun.com blog. 4,753 documents, 27,077 excerpts; the vectors are computed on the GPU.

- port `8939`; the Claude Code entry is `bun-docs`, address `http://127.0.0.1:8939/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-bun`, embedding model `bge-small`;
- the version is the release number (`version: "1"`, `"1.2"`, `"1.2.5"`); for Docker it is a line (`"1.4"`), and the
  blog carries no version; when no version is named, the old documentation folders (`cli/`, `api/`, `install/`), the
  blog and the releases stand ten places lower;
- the Docker tags are read by `dockerhub-tags` (through the API of hub.docker.com: without a token the registry does
  not answer over the OCI protocol);
- not included: canary builds and pre-releases, the 0.0 line, the generated pages of bun.com/reference, the duplicates
  of the blog under `/blog/release-notes/`;
- example question for the agent: `./df bun ask "How do I install dependencies with Bun?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/bun/README.md](instances/bun/README.md).

### emberjs

The Ember.js documentation, in English: the guides of guides.emberjs.com (components, `@tracked`, routes, services,
Ember Data, tests, `<template>` and `.gjs`, the tutorial, the migration to Octane) for every minor version 1.10–7.2,
the API reference of api.emberjs.com for Ember 1.0–7.3 and Ember Data 1.13–5.5, the deprecations guide, the guides of
Ember CLI and WarpDrive, every blog post, 267 RFCs, the changelogs, the GitHub releases of `ember.js`, `ember-cli` and
`warp-drive`, the npm registry of `ember-source`, `ember-cli` and `ember-data`. 24,408 documents, 32,911 excerpts; the
vectors are computed on the GPU.

- port `8940`; the Claude Code entry is `emberjs-docs`, address `http://127.0.0.1:8940/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-emberjs`, embedding model `bge-small`;
- the version is a minor line (`version: "6"`, `"6.4"`); Ember Data takes a prefix (`"ember-data-5.4"`), Ember CLI is
  `"ember-cli-6"`; when no version is named, the RFCs, the blog, the changelogs and the releases stand ten places
  lower;
- the guides are read by `ghdocs-folders` (the version folders of one commit, with every distinct text taken once),
  the reference by `ember-api-json` (YUIDoc records in JSON), and the releases with tags like `v7.4.0-ember-source` by
  `ghreleases-pattern`;
- not included: pre-releases, the guides of 7.3 (they are not in the source yet), private class members;
- example question for the agent: `./df emberjs ask "How do I pass arguments to a component in Ember?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/emberjs/README.md](instances/emberjs/README.md).

### agent-harness-course

The open course Agent Harness Course (justxor) on how to build a harness of one's own — the code around a model that
makes the model an agent: nine modules in Russian, from the model API to evals, the final project, the references,
teaching code in Python without dependencies (every function is a separate section), lessons and tests. Next to the
course stand LearnHarness v0.4.1, which the course takes apart (documentation, prompts, releases, the code of
`src/agent`, `src/core`, `src/server`, `src/store`), HumanLayer 12-Factor Agents, and the articles of Anthropic, Simon
Willison and Hamel Husain from the "Resources" section of the course. 252 documents, 2,250 excerpts. The learning plan
is [instances/agent-harness-course/LEARNING.md](instances/agent-harness-course/LEARNING.md).

- port `8942`; the MCP client entry is `agent-harness-course-docs`, address `http://127.0.0.1:8942/mcp`; the tools are
  `search_docs` and `read_section`;
- there are no versions (`versions: false`); the course and 12-Factor Agents are pinned by a commit, LearnHarness by a
  tag;
- Cyrillic is in the word index (`cyrillic_words`): the course text is searched in Russian, the rest in English, and
  code by its exact name;
- the prompt turns on mentor mode: unless asked, it does not hand out a finished solution to a practical exercise, and
  it explains a mechanism in full;
- the corpus and the index are outside git (LearnHarness is under AGPL-3.0, the articles are under third-party
  copyright), and the corpus is in the archive;
- not included: other harnesses and frameworks, the MCP specification, the interface and the tests of LearnHarness;
- example question for the agent: `./df agent-harness-course ask "Why must compaction never cut on a tool result?"`;
- more detail in [instances/agent-harness-course/README.md](instances/agent-harness-course/README.md).

### devops-core-course

The course DevOps Engineering: Core Practices (inno-devops-labs): over sixteen weeks one web service goes the whole
way from Docker and CI through Terraform, Pulumi, Ansible, Loki and Prometheus to Kubernetes, Helm, OpenBao, Argo CD
and Argo Rollouts; the bonus is Cloudflare Workers and Nix. The corpus holds 16 lectures, 18 labs and the code of the
supporting services, from the `master` branch and the `s26` edition. 82 documents, 2,339 excerpts. The learning plan,
which is the fourth stage of the line Linux → Docker → Kubernetes, is in
[instances/devops-core-course/LEARNING.md](instances/devops-core-course/LEARNING.md).

- port `8943`; the MCP client entry is `devops-core-course-docs`, address `http://127.0.0.1:8943/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is `2026.7` (`master`) or `2026.4` (`s26`); when no version is given, the results hold both editions, so
  the prompt tells the model to pass `2026.7`;
- the prompt switches on mentor mode: the model does not give a finished solution to a lab unless it is asked for one,
  and it explains the mechanism in full;
- the corpus and the index are outside git (the course repository has no licence), and the corpus is in the archive;
- not included: the documentation of the tools themselves, the `s25` branch; the instances for Terraform and Pulumi,
  Ansible, Grafana Alloy, OpenBao, Argo Rollouts and Nix will be built when the turn of their labs comes, and the
  server itself reminds the user of this;
- example question for the agent: `./df devops-core-course ask "Why does pull beat push in GitOps?"`;
- more detail in [instances/devops-core-course/README.md](instances/devops-core-course/README.md).

### tanstack-start

The TanStack Start documentation, in English: the site tanstack.com/start as of the day of the snapshot, the
documentation from the repository for every minor 1.49–1.169 (server functions, `createMiddleware`, server routes,
selective SSR, prerendering, SPA mode), the READMEs of the packages from 1.31 on, the `start-*` examples, the agent
skills shipped in the packages, 14 blog posts, the changelogs and GitHub releases of the Start packages, the npm
registry of 37 packages. 4,370 documents, 13,342 excerpts; the vectors are computed on the GPU.

- port `8941`; the Claude Code entry is `tanstack-start-docs`, address `http://127.0.0.1:8941/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-tanstack-start`, embedding model `bge-small`;
- the version is a line (`version: "1"`, `"1.120"`); every minor is represented by its last release; the project
  itself calls only 1.169 and newer versions stable, and the earlier ones a beta and a release candidate;
- the copies of a page for React and Solid take one place in the results (`variant_pattern`), and a query that names
  the framework gets its own copy;
- the examples are read by `ghexamples` with the `only` field: the Router folders stay in `tanstack-router`;
- not included: pre-releases by npm label (among them the rc versions of the `@tanstack/solid-start` 2.0 line), the
  pages of Router itself, the rest of the blog;
- example question for the agent:
  `./df tanstack-start ask "How do I validate the input of a server function in TanStack Start?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/tanstack-start/README.md](instances/tanstack-start/README.md).

### python

The Python language documentation, in English: the CPython documentation (the tutorial, the language reference, the
standard library, the C API, What's New) at the last patch of every minor 2.6–3.15, the old docs.python.org site for
the lines 1.4–2.5, the CPython changelogs, every PEP, the package managers pip, uv and Poetry (every minor, the
changelogs, every stable version from the PyPI registry), the Python Packaging User Guide and the PyPI documentation.
16,852 documents, 117,603 excerpts; the vectors are computed on the GPU.

- port `8944`; the Claude Code entry is `python-docs`, address `http://127.0.0.1:8944/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-python`, embedding model `bge-small`;
- the version: the language is written without a prefix (`version: "3.12"`, `"2.7"`, `"3"`), the package managers with
  a prefix (`"pip-26.2"`, `"uv-0.13"`, `"poetry-2.5"`), and the PEPs as `"pep"`; when no version is named, the model
  searches in 3.12, the most widely used line by pip downloads;
- the CPython documentation and the PEPs are read by `ghdocs-history` with the `python_domain` field (the `_pydomain`
  layer): there is a section for every function, class and method, under its full name (`json.dumps`,
  `json.JSONEncoder.default`);
- not included: pre-releases, the lines 0.9–1.3, the `Lib/` code, third-party libraries;
- example question for the agent: `./df python ask "How do I pretty-print JSON with json.dumps?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/python/README.md](instances/python/README.md).

### rgpd

The laws on the protection of personal data that are in force in Portugal: the RGPD (GDPR in English, Regulation (EU)
2016/679) in both languages, Lei 58/2019, Lei 41/2004 and Decreto-Lei 7/2004 in the wording currently in force,
Directive 2002/58, the guidelines, regulations and decisions of the CNPD since 2018, its older guidance and site
pages, the EDPB guidelines 05/2020, 7/2020 and 1/2024. In all, 126 documents and 3,257 excerpts; new readers `eu-act`,
`pgdl-law`, `cnpd-decisions`, `pdf-list`, a new field `fold_accents` and a new model `minilm-multi`.

- port `8947`; the Claude Code entry is `rgpd-docs`, address `http://127.0.0.1:8947/mcp`; the tools are `search_docs`
  and `read_section`;
- not included: the opinions of the CNPD, its decisions before 2018, tax rules; the texts are not legal advice;
- example question for the agent:
  `./df rgpd ask "Pode uma associação enviar email a antigos alunos sem consentimento?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/rgpd/README.md](instances/rgpd/README.md).

### sender

The documentation of Sender.net, a service for email and SMS campaigns with the REST API `v2`. The instance holds the
api.sender.net reference, the whole help centre, the site, blog and templates of sender.net, llms.txt, the plugin page
on wordpress.org, the OpenAPI snapshot of 21 April 2021 from the web archive, the packages
`@sender-net/sender-transactional-nodejs` and `sendernet/sender-transactional-php`, and the code of the official
PrestaShop module and of the official WordPress plugin. In all, 1,464 documents and 21,478 excerpts; a new reader,
`sitemap-starlight`.

- port `8945`; the Claude Code entry is `sender-docs`, address `http://127.0.0.1:8945/mcp`; the tools are
  `search_docs` and `read_section`;
- the site pages have no version, because the API is one live service; only the packages have a version
  (`version: "0"`, `version: "php-1"`);
- not included: packages with similar names that do not belong to Sender.net, and also Mailchimp, Shopify, WooCommerce
  and WordPress as separate projects;
- example question for the agent:
  `./df sender ask "How do I add a subscriber to a group, and what are the API rate limits?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/sender/README.md](instances/sender/README.md).

### payments-pt

The documentation of four Portuguese online payment providers: ifthenpay, Easypay, Eupago and SIBS. One server
searches their APIs, guides, help centre, sites with prices, blogs, news, plugin READMEs and SDK packages. They are
alternatives to the `stripe` instance for clients whom Stripe does not suit. In all, 1,330 documents and 11,182
excerpts; a new reader, `html-query`.

- port `8948`; the Claude Code entry is `payments-pt-docs`, address `http://127.0.0.1:8948/mcp`; the tools are
  `search_docs` and `read_section`;
- the site pages have no version, because these are live services; only the SDK packages have a version; the prices
  are those of the day when the pages were downloaded;
- not included: Stripe, the SIBS API Market portal for third-party providers, the Spanish and French editions of the
  sites;
- example question for the agent: `./df payments-pt ask "Quanto custa um pagamento MB WAY na ifthenpay e na Eupago?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/payments-pt/README.md](instances/payments-pt/README.md).

### data-cleaning

The documentation of three Python libraries that are needed to read Excel files, clean tables and find duplicates:
pandas, openpyxl and RapidFuzz. The instance holds the pandas texts 0.4–3.1, its API reference 1.5–3.1, openpyxl
2.4–3.1, RapidFuzz 0.12–3.14 and the PyPI records of all three. In all, 18,093 documents and 31,198 excerpts.

- port `8949`; the Claude Code entry is `data-cleaning-docs`, address `http://127.0.0.1:8949/mcp`; the tools are
  `search_docs` and `read_section`;
- the sites no longer publish the older versions, so for those there is only what is left in the repositories and on
  PyPI;
- not included: other Python libraries, the Python language itself and Excel as a Microsoft product;
- example question for the agent:
  `./df data-cleaning ask "How do I read an Excel file and merge two tables on a key column?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/data-cleaning/README.md](instances/data-cleaning/README.md).

### civicrm

The documentation of CiviCRM, an open-source system for the contacts, memberships, contributions, events and mailings
of non-profit organisations. The instance holds the user, developer and administrator guides from docs.civicrm.org,
the documentation of about 95 extensions, the release notes of every version and the Packagist record. In all, 1,439
documents and 12,843 excerpts.

- port `8950`; the Claude Code entry is `civicrm-docs`, address `http://127.0.0.1:8950/mcp`; the tools are
  `search_docs` and `read_section`;
- the documentation site has no versions, so the guides describe the current release, and older versions can be seen
  only in the release notes;
- not included: the CiviCRM code, WordPress and Drupal as separate projects;
- example question for the agent: `./df civicrm ask "How do I find and merge duplicate contacts?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/civicrm/README.md](instances/civicrm/README.md).

### php

The documentation of the PHP language and of its package manager Composer: the manual from php.net, the `UPGRADING` and
`NEWS` files of every minor line 4.0–8.5, the RFCs from wiki.php.net, the Composer documentation of every minor line
1.0–2.11, the Packagist pages.

- port `8951`; the Claude Code entry is `php-docs`, address `http://127.0.0.1:8951/mcp`; the tools are `search_docs`
  and `read_section`;
- the guide exists in one current edition, so the old versions can be seen from the `Changelog` tables, the migration
  chapters and the `UPGRADING` files;
- not included: the comments left by readers of the manual, frameworks and libraries written in PHP;
- example question for the agent: `./df php ask "What changed in array_map in PHP 8?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/php/README.md](instances/php/README.md).

### mysql

The documentation of the MySQL server and of the drivers for it: the reference of the lines 26.10, 9.7, 8.4, 8.0 and
5.7, Connector/J, Connector/NET, Connector/Python and Connector/ODBC, the npm packages `mysql2`, `mysql` and
`@mysql/xdevapi`, the `mysql2` documentation, the Docker image.

- port `8952`; the Claude Code entry is `mysql-docs`, address `http://127.0.0.1:8952/mcp`; the tools are `search_docs`
  and `read_section`;
- the MySQL sites do not answer the downloader, so a person downloads the guides with a browser, and the instance
  reads them from local files;
- Oracle's terms forbid distributing this documentation, so the corpus and the index stay outside git, and the server
  works on this machine only;
- not included: the separate release notes, the 26.7 line, the lines older than 5.7, the error reference, the C API,
  Connector/C++;
- example question for the agent: `./df mysql ask "What does SELECT ... FOR UPDATE lock in MySQL 8.4?"`;
- more detail in [instances/mysql/README.md](instances/mysql/README.md).

### mariadb

The documentation of the MariaDB server and of the drivers for it: the server, the release notes, the connectors,
Galera Cluster, MaxScale, ColumnStore and the tools from the `mariadb-docs` repository, the releases of
`MariaDB/server`, the npm package `mariadb`, the Docker image.

- port `8953`; the Claude Code entry is `mariadb-docs`, address `http://127.0.0.1:8953/mcp`; the tools are
  `search_docs` and `read_section`;
- the site exists as one current edition, so the differences between versions can be seen only from the remarks in the
  text and from the release notes;
- not included: GridGain, MariaDB Cloud, Exa;
- example question for the agent: `./df mariadb ask "What does wsrep_sync_wait do?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/mariadb/README.md](instances/mariadb/README.md).

### wordpress

The WordPress documentation: the REST API, WP-CLI, the block editor and form plugins. The instance holds the whole
code reference (12,399 functions, classes, methods and hooks), the guides for developers, the wordpress.org
documentation with a page for every version, the notes for developers, Learn WordPress, the Gutenberg `docs/` of every
minor, the `@wordpress/*` packages, WP-CLI at every tag, Packagist, Docker, the requirements of every line 1.5–7.1,
the WordPress Importer plugin and the documentation of form plugins (Gravity Forms, WPForms, Fluent Forms, Formidable,
SureForms, Ninja Forms, Contact Form 7 and others). In all, 31,404 documents and 204,522 excerpts; a new reader,
`wprest`.

- port `8946`; the Claude Code entry is `wordpress-docs`, address `http://127.0.0.1:8946/mcp`; the tools are
  `search_docs` and `read_section`;
- a plain number in `version` is WordPress itself (`"6.8"`), and a prefix marks another project (`"gutenberg-22.0"`,
  `"cli-2.7"`);
- not included: the source code of the core of every line, `codex.wordpress.org` (closed behind a browser check), PHP,
  MySQL and React as separate projects;
- example question for the agent:
  `./df wordpress ask "How do I export all posts with WP-CLI and import them over the REST API?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/wordpress/README.md](instances/wordpress/README.md).

### xgboost

The documentation of XGBoost, a library that trains ensembles of decision trees by gradient boosting, and random
forests as well. The instance holds the `doc/` folder of the repository at the last patch of every line 0.40–3.4
(parameters, GPU, the model format, prediction, tutorials, R and JVM), the Python API reference and the Python
examples from the site for the lines 0.72–3.4, the GitHub release notes, the `NEWS.md` changelog and the PyPI records.
In all, 774 documents and 4,631 excerpts.

- port `8954`; the Claude Code entry is `xgboost-docs`, address `http://127.0.0.1:8954/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is written with a prefix: `xgboost-3.4`, `xgboost-1.7`;
- not included: LightGBM, scikit-learn, NumPy and the Python language itself;
- example question for the agent: `./df xgboost ask "How do I train a random forest on the GPU with XGBoost?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/xgboost/README.md](instances/xgboost/README.md).

### lightgbm

The documentation of LightGBM, a gradient boosting library that grows trees leaf by leaf on feature histograms and can
build a random forest (`boosting="rf"`). The instance holds the `docs/` folder and the READMEs of the examples at the
last patch of every line 1–4.7, the Python API reference from the site for the lines 3.2–4.7, the GitHub release notes
and the PyPI records. In all, 447 documents and 2,592 excerpts.

- port `8955`; the Claude Code entry is `lightgbm-docs`, address `http://127.0.0.1:8955/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is written with a prefix: `lightgbm-4.7`, `lightgbm-3.3`;
- not included: XGBoost, scikit-learn, NumPy and the Python language itself;
- example question for the agent: `./df lightgbm ask "How do I train a random forest with LightGBM and stop early?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/lightgbm/README.md](instances/lightgbm/README.md).

### numpy

The documentation of NumPy, the library of multidimensional arrays on which pandas, XGBoost, LightGBM and other Python
libraries for computation are built. The instance holds the whole documentation site of every minor line 1.3–2.5: the
user guide, the API reference generated from the code, the C API, F2PY, the release notes and the developer guide, and
also the PyPI records. In all, 31,404 documents and 46,713 excerpts; a new reader, `sphinx-zip`.

- port `8956`; the Claude Code entry is `numpy-docs`, address `http://127.0.0.1:8956/mcp`; the tools are `search_docs`
  and `read_section`;
- the version is written with a prefix: `numpy-2.5`, `numpy-1.26`;
- not included: CuPy, pandas, SciPy and the Python language itself;
- example question for the agent:
  `./df numpy ask "How do I compute a moving window over an array without a Python loop?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/numpy/README.md](instances/numpy/README.md).

### electron

The documentation of Electron — a framework for desktop applications in HTML, CSS and JavaScript — together with
electron-builder, which builds an installer from the application, signs it and publishes updates, and electron-vite,
which builds the code through Vite. The instance holds the `docs/` folder of Electron for every major 0.37–45, the
notes of all stable releases, the electron-builder documentation 1–26 and the electron-vite site with the changelogs
of both tools, and also the npm records of the three packages. In all, 4,711 documents and 19,569 excerpts.

- port `8959`; the Claude Code entry is `electron-docs`, address `http://127.0.0.1:8959/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is written with a prefix: `electron-45`, `electron-builder-26`, `electron-vite-6`;
- not included: Electron Forge, Chromium and Node.js as such;
- example question for the agent:
  `./df electron ask "How do I expose a function from the preload script and call it from the page?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/electron/README.md](instances/electron/README.md).

### pine-script

The reference of the Pine Script language, in which indicators and trading strategies are written on TradingView: an
entry for every built-in function, variable, constant, type and keyword of the versions v6, v5 and v4, with its
syntax, arguments, an example and remarks. The user saved the reference pages with a browser, because the site
assembles them in the browser, and TradingView's terms forbid collecting the content with programs. In all, 2,238
documents and 6,408 excerpts; a new reader, `pine-reference-local`.

- port `8957`; the Claude Code entry is `pine-script-docs`, address `http://127.0.0.1:8957/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is written with a prefix: `pine-v6`, `pine-v4`;
- not included: the user guide (User Manual), MQL5 and the TradingView REST API;
- example question for the agent:
  `./df pine-script ask "What arguments does strategy.exit take for a stop loss and a take profit?"`;
- the corpus, the index and the saved pages are on this machine only; they are not in git;
- more detail in [instances/pine-script/README.md](instances/pine-script/README.md).

### mql5

The documentation of MQL5, the language of the MetaTrader 5 trading terminal for trading robots, indicators and
scripts: the MQL5 reference (the language, event handlers, all groups of functions, ONNX, OpenCL, the standard
library) and two MetaQuotes books, MQL5 Programming for Traders and Neural Networks for Algorithmic Trading with MQL5.
The user downloaded all three PDF files with a browser, because the terms of mql5.com forbid collecting the site with
programs. Since 13 November 2026 the instance also holds the help of the MetaTrader 5 terminal from the file
`mt5terminal.chm`, which the terminal itself puts in place: order types, charts, built-in indicators with their
formulas, the strategy tester. In all, 5,198 documents and 20,933 excerpts; new readers `helpmanual-pdf` and
`chm-local`.

- port `8958`; the Claude Code entry is `mql5-docs`, address `http://127.0.0.1:8958/mcp`; the tools are `search_docs`
  and `read_section`;
- there are no versions: every file is one current edition;
- not included: MQL4 (there is only the page about moving from it; MQL4 has its own instance, `mql4`), the articles,
  the forum and the code base of mql5.com;
- example question for the agent: `./df mql5 ask "How do I read the values of iMA into an array with CopyBuffer?"`;
- the corpus, the index and the PDF files are on this machine only; they are not in git;
- more detail in [instances/mql5/README.md](instances/mql5/README.md).

### mql4

The documentation of MQL4, the language of the MetaTrader 4 trading terminal: the MQL4 reference (the language,
`#property strict`, event handlers, trading functions, indicators, timeseries, error codes) from the file `mql4.chm`,
the help of the MetaTrader 4 terminal from the file `terminal4.chm` (order types, charts, built-in indicators with
their formulas, the strategy tester) and the book MQL4 Tutorial by S. Kovalyov from book.mql4.com. Both CHM files were
put in place by the terminal and MetaEditor themselves when the user pressed F1; the pages of the book were downloaded
by the user, 82 of 83 (only the duplicate of the main page is missing). The terms of mql4.com forbid collecting the
site with programs and distributing the content. In all, 944 documents and 3,242 excerpts; a new reader,
`mql4-book-local`.

- port `8975`; the Claude Code entry is `mql4-docs`, address `http://127.0.0.1:8975/mcp`; the tools are `search_docs`
  and `read_section`;
- there are no versions: every source is one current edition;
- not included: MQL5 (it has its own instance, `mql5`), the articles, the forum and the code base of mql4.com;
- example question for the agent: `./df mql4 ask "Which parameters does OrderSend take in MQL4?"`;
- the corpus, the index, the CHM files and the saved pages are on this machine only; they are not in git;
- more detail in [instances/mql4/README.md](instances/mql4/README.md).

### chrome-extensions

The Chrome extensions documentation: the extensions and webstore sections of the site developer.chrome.com — the
Manifest V3 guides, the reference of the `chrome.*` API and of `manifest.json`, the old Manifest V2 pages, publishing
in the Chrome Web Store with its rules — and the code of the official examples `chrome-extensions-samples`; since
30 November 2026 the instance also holds the `chrome-extensions` skill from Modern Web Guidance (short advice for
coding agents, the tags `v1.0.3` and `v0.0.197`). In all, 967 documents and 9,143 excerpts.

- port `8960`; the Claude Code entry is `chrome-extensions-docs`, address `http://127.0.0.1:8960/mcp`; the tools are
  `search_docs` and `read_section`;
- there are no versions: the site shows the current state, and the page itself states the Chrome version for an API;
- not included: the Chrome blog, the web platform of ordinary pages (it is in `mdn` and `webdev`), Firefox and Safari
  extensions;
- example question for the agent:
  `./df chrome-extensions ask "How does a content script send a message to the service worker?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/chrome-extensions/README.md](instances/chrome-extensions/README.md).

### tree-models

Books and papers on decision trees, random forests and gradient boosting: ten paid books from the user's files
(Greenwell, Zhou, CART, Rokach and Maimon, Genuer and Poggi, Kuhn and Johnson, López de Prado, Jansen in two editions,
Géron), the free Louppe, HOML, Molnar and FES, ESL, ISLP, Murphy's PML, UML and the Criminisi report on decision
forests, the scikit-learn pages on trees and ensembles, fourteen papers from Strobl 2007 to Grinsztajn 2022. In all,
1,868 documents and 15,257 excerpts; new readers `pdf-outline` and `epub-local`.

- port `8961`; the Claude Code entry is `tree-models-docs`, address `http://127.0.0.1:8961/mcp`; the tools are
  `search_docs` and `read_section`;
- there are no versions: every book is one edition;
- not included: the API references of XGBoost, LightGBM and NumPy (they are in their own instances);
- example question for the agent:
  `./df tree-models ask "Which random forest hyperparameters matter most and how should I tune them?"`;
- the corpus, the index and the book files are on this machine only; they are not in git;
- more detail in [instances/tree-models/README.md](instances/tree-models/README.md).

### cupy

CuPy — NumPy arrays on the GPU: the site docs.cupy.dev at the last release of every major 1–14 (13 folders; the site
does not publish version 3), which holds the user guide, the tutorial pages, installation, upgrading between versions
and the reference of `cupy`, `cupyx`, `cupyx.scipy` and `cupy.cuda`; the GitHub release notes 1.0.0–14.2.0; and the
PyPI record. In all, 5,193 documents and 8,561 excerpts.

- port `8962`; the Claude Code entry is `cupy-docs`, address `http://127.0.0.1:8962/mcp`; the tools are `search_docs`
  and `read_section`;
- the version is a major (`cupy-14`, `cupy-13`…);
- not included: NumPy (it is in `numpy`), CUDA C, RAPIDS;
- example question for the agent: `./df cupy ask "How do I free GPU memory held by the CuPy memory pool?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/cupy/README.md](instances/cupy/README.md).

### dukascopy-node

A Node.js library and a command-line program that download the free price history of Dukascopy (ticks and candles from
a second to a month) as an array, JSON or CSV: the site dukascopy-node.app with the guides, the reference of the CLI
and of the Node.js API and a page for each of the 1,506 instruments, the README of each of the 90 npm versions and of
the old package `dukascopy-cli`, the changelog, the releases, the `src/` code and the examples. In all, 1,909
documents and 4,405 excerpts.

- port `8963`; the Claude Code entry is `dukascopy-node-docs`, address `http://127.0.0.1:8963/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is the package number (`1.52.0`); the site describes only the current version;
- not included: the Dukascopy trading platform, other data providers;
- example question for the agent: `./df dukascopy-node ask "How do I download EUR/USD m1 candles for 2024 as CSV?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/dukascopy-node/README.md](instances/dukascopy-node/README.md).

### telegram-bot

The Telegram Bot API documentation — the bots section of the site core.telegram.org as a snapshot of 9 November 2026:
the Bot API reference with a page for every method and type, formatting, the Bot API changelog of all versions, the
guides for bots (BotFather, commands, keyboards, inline mode, privacy mode, webhook), Mini Apps, payments and Telegram
Stars, games, the FAQ, the tutorial, Serverless, and also the README of the self-hosted Bot API server. In all, 606
documents and 1,320 excerpts.

- port `8964`; the Claude Code entry is `telegram-bot-docs`, address `http://127.0.0.1:8964/mcp`; the tools are
  `search_docs` and `read_section`;
- there are no versions: the site describes the current Bot API, and the history is in the Bot API changelog;
- not included: the Telegram API for full-featured clients (MTProto, TDLib), third-party libraries for bots;
- example question for the agent:
  `./df telegram-bot ask "How do I receive updates with getUpdates and avoid getting the same update twice?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/telegram-bot/README.md](instances/telegram-bot/README.md).

### scikit-learn

A machine learning library for Python: the whole site scikit-learn.org of every minor line 0.15–1.9, each at its last
patch, which holds the user guide (probability calibration, cross-validation and `TimeSeriesSplit`, parameter tuning,
metrics), the API reference with a page for every class and function, the gallery of examples and what's new; the
GitHub release notes; and the PyPI records. In all, 14,782 documents and 59,731 excerpts.

- port `8965`; the Claude Code entry is `scikit-learn-docs`, address `http://127.0.0.1:8965/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a minor line (`scikit-learn-1.9`, `scikit-learn-0.24`…);
- not included: the lines 0.9–0.14 (the site does not publish them, there is only PyPI), XGBoost, LightGBM, NumPy,
  pandas;
- example question for the agent:
  `./df scikit-learn ask "How do I calibrate predicted probabilities with CalibratedClassifierCV?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/scikit-learn/README.md](instances/scikit-learn/README.md).

### shap

SHAP is a library that explains the prediction of a machine learning model: for every prediction it computes the
contribution of every feature. The instance holds the site shap.readthedocs.io of the stable version 0.54, with the
introduction, the topical overviews, the example notebooks (XGBoost and LightGBM trees, tabular data, text, images)
and the API reference with a page for every explainer and plot; the GitHub release notes 0.19.1–0.54.1; and the PyPI
records with their READMEs. In all, 219 documents and 1,575 excerpts.

- port `8966`; the Claude Code entry is `shap-docs`, address `http://127.0.0.1:8966/mcp`; the tools are `search_docs`
  and `read_section`;
- the version is a minor line (`shap-0.54`); the site covers version 0.54 only, and the older versions are only in the
  releases and in the PyPI READMEs;
- not included: XGBoost, LightGBM, scikit-learn (they are in their own instances);
- example question for the agent:
  `./df shap ask "How do I explain one XGBoost prediction with TreeExplainer and a waterfall plot?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/shap/README.md](instances/shap/README.md).

### optuna

Optuna, a library that tunes the parameters of a model by itself, together with the integrations package
optuna-integration and the web dashboard optuna-dashboard: the site optuna.readthedocs.io at the last patch of every
minor line 0.19–5.0 (the guide, recipes, the API reference, the FAQ), the optuna-integration site 3.2–5.0 (the pruning
callbacks for XGBoost and LightGBM, `LightGBMTuner`, `OptunaSearchCV`), the optuna-dashboard site 0.21, the GitHub
release notes and the PyPI records of the three packages. In all, 2,497 documents and 6,457 excerpts.

- port `8967`; the Claude Code entry is `optuna-docs`, address `http://127.0.0.1:8967/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a minor line with the package name (`optuna-5.0`, `optuna-integration-4.0`, `optuna-dashboard-0.21`);
- not included: the Optuna lines 0.0–0.18 as a site (there are only PyPI and the releases), XGBoost, LightGBM,
  scikit-learn;
- example question for the agent:
  `./df optuna ask "How do I prune unpromising XGBoost trials with XGBoostPruningCallback?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/optuna/README.md](instances/optuna/README.md).

### algorithms

Algorithms and data structures: fourteen books from the user's files (CLRS 4th ed., Sedgewick and Wayne, Skiena,
Kleinberg and Tardos, Knuth volumes 1–3, Okasaki, Medjedovic, Petrov, Kleppmann and Riccomini 2nd ed., Bhargava 2nd
ed., Bae, Beyond Cracking the Coding Interview, recognised from a scan), the free Erickson with the lecture notes
outside the book, Morin, Mathematics for Computer Science and Laaksonen, the MIT courses 6.006 (2020) and 6.046J
(2015) with lectures, assignments and exams, all the cp-algorithms articles, Algorithms for Modern Hardware, the
explanations and the JavaScript code of the javascript-algorithms repository and eight classic papers (LLRB, the Myers
diff, the skip list, Bloom, consistent hashing, HyperLogLog, the LSM-tree, Raft). In all, 2,518 documents and 25,139
excerpts; a new reader, `ocr-pages`.

- port `8968`; the Claude Code entry is `algorithms-docs`, address `http://127.0.0.1:8968/mcp`; the tools are
  `search_docs` and `read_section`;
- there are no versions: every book is one edition;
- not included: the references of the languages JavaScript, Python and Go (they are in `mdn`, `python`, `go`), the
  Count-Min paper of 2005;
- example question for the agent:
  `./df algorithms ask "How does a red-black tree restore its properties after an insertion?"`;
- the corpus, the index, the book files and the recognised pages are on this machine only; they are not in git;
- more detail in [instances/algorithms/README.md](instances/algorithms/README.md).

### deep-learning-theory

The Oxford course C6.5 Theories of Deep Learning (Jared Tanner): the slides of all lectures over the seven years
2020-21…2026-27, where every slide is a separate section, the course cards, the example mini projects (recognised from
scans), the problem sheets of 2020-21 and a guest lecture on PINN. Next to them are four books: Mathematics for
Machine Learning, Understanding Deep Learning, Dive into Deep Learning, The Principles of Deep Learning Theory, and
the 97 arXiv papers that the slides cite. In all, 1,675 documents and 13,455 excerpts; a new reader, `moodle-course`.

- port `8969`; the Claude Code entry is `deep-learning-theory-docs`, address `http://127.0.0.1:8969/mcp`; the tools
  are `search_docs` and `read_section`;
- the version of the course is the academic year (`2026-27`); the books and the papers have no version;
- not included: the problem sheets after 2020-21 and the solutions (behind a login), the videos, the Goodfellow book,
  the PyTorch documentation (it is in `pytorch`);
- example question for the agent: `./df deep-learning-theory ask "Why does the variance of pre-activations explode or
  vanish with depth at initialisation?"`;
- the corpus, the index and the raw store are on this machine only; they are not in git;
- more detail in [instances/deep-learning-theory/README.md](instances/deep-learning-theory/README.md).

### pytorch

PyTorch and torchvision: the PyTorch 2.15 documentation in full, with a page for every class and function, the
narrative pages at the last patch of every minor line 0.1–2.14, the official tutorials of docs.pytorch.org/tutorials,
torchvision 0.29, the GitHub release notes and the PyPI records of both packages. Next to them are Learn PyTorch for
Deep Learning (Bourke), the UvA Deep Learning Tutorials and four books from the user's files: Godoy, Raschka, Stevens
2nd ed. (MEAP), Julian. In all, 7,801 documents and 39,627 excerpts; a new field `qualify_titles` of the `sphinx-html`
reader.

- port `8970`; the Claude Code entry is `pytorch-docs`, address `http://127.0.0.1:8970/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a minor line of PyTorch (`2.15`, `1.13`) or of torchvision (`torchvision-0.29`); the books and the
  tutorials have no version;
- not included: the pages of individual functions for the versions before 2.15, TensorFlow, Keras, JAX, the theory of
  deep learning (it is in `deep-learning-theory`);
- example question for the agent:
  `./df pytorch ask "What input does torch.nn.CrossEntropyLoss expect, logits or probabilities?"`;
- the corpus, the index, the raw store and the book files are on this machine only; they are not in git;
- more detail in [instances/pytorch/README.md](instances/pytorch/README.md).

### reinforcement-learning

Books, courses and papers on reinforcement learning and bandits: Sutton and Barto 2nd ed., three paid books from the
user's files (Lapan 3rd ed., Graesser and Keng, Morales, Hilpisch "Reinforcement Learning for Finance", Zai and Brown,
Ravichandiran), the slides of the OTUS course in Russian, Bandit Algorithms (Lattimore and Szepesvári), Algorithms for
Reinforcement Learning (Szepesvári), OpenAI Spinning Up, the Hugging Face Deep RL course, the slides of Silver's
course and 19 papers from DQN 2013 to Implicit Q-Learning 2022, among them learning from recorded history and two
papers on trading. In all, 1,690 documents and 8,530 excerpts; a new field `engine` of the `pdf-outline` reader.

- port `8971`; the Claude Code entry is `reinforcement-learning-docs`, address `http://127.0.0.1:8971/mcp`; the tools
  are `search_docs` and `read_section`;
- there are no versions: every book is one edition;
- not included: the API references of Gymnasium, Stable-Baselines3, d3rlpy and PyTorch, the documentation of brokers;
- example question for the agent:
  `./df reinforcement-learning ask "Why does DQN use a target network and experience replay?"`;
- the corpus, the index, the raw store and the book files are on this machine only; they are not in git;
- member of the "Reinforcement learning" family (section "Instance families"): start it together with `gymnasium`,
  `stable-baselines3` and `d3rlpy`;
- more detail in [instances/reinforcement-learning/README.md](instances/reinforcement-learning/README.md).

### gymnasium

Gymnasium — the Farama Foundation library that defines the standard interface between a reinforcement learning agent
and an environment (the former OpenAI Gym): the gymnasium.farama.org site of nine minor lines, 0.26–1.4 (the
introduction, the API reference of `Env`, of the spaces, the wrappers, the vector environments and the registry, a
page for every built-in environment, the tutorials), the ale.farama.org site 0.12.1 with a page for every Atari game,
the GitHub release notes and the PyPI records. In total, 1,084 documents and 5,161 excerpts.

- port `8972`; the Claude Code entry is `gymnasium-docs`, address `http://127.0.0.1:8972/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a minor line (`1.4`, `0.29`);
- not included: older versions of the Atari site, the old OpenAI Gym, theory (it is in `reinforcement-learning`);
- example question for the agent:
  `./df gymnasium ask "What does Env.step return and how do terminated and truncated differ?"`;
- the corpus has been in the archive from the very start;
- member of the "Reinforcement learning" family (section "Instance families"): start it together with
  `reinforcement-learning`, `stable-baselines3` and `d3rlpy`;
- more detail in [instances/gymnasium/README.md](instances/gymnasium/README.md).

### stable-baselines3

Stable-Baselines3 — a library of ready-made reinforcement learning algorithms on PyTorch, together with sb3-contrib, a
package of experimental algorithms, and RL Baselines3 Zoo, a set of scripts: the stable-baselines3.readthedocs.io site
of 17 minor lines, 0.11–2.9 (the guide, a page for every algorithm, the common modules, the changelog), the
sb3-contrib site 1.0–2.9 (`MaskablePPO`, `RecurrentPPO`, `QRDQN`, `TQC`), the RL Zoo site 1.8–2.9, the GitHub release
notes and the PyPI records of the three packages. In total, 686 documents and 3,845 excerpts.

- port `8973`; the Claude Code entry is `stable-baselines3-docs`, address `http://127.0.0.1:8973/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a minor line with the package name (`sb3-2.9`, `sb3-contrib-2.9`, `rl-zoo-2.9`);
- not included: lines that have no folder on Read the Docs (only PyPI and the releases exist for them), Gymnasium (it
  is in `gymnasium`), theory (it is in `reinforcement-learning`);
- example question for the agent:
  `./df stable-baselines3 ask "Which PPO parameters control the size of each policy update?"`;
- the corpus has been in the archive from the very start;
- member of the "Reinforcement learning" family (section "Instance families"): start it together with
  `reinforcement-learning`, `gymnasium` and `d3rlpy`;
- more detail in [instances/stable-baselines3/README.md](instances/stable-baselines3/README.md).

### d3rlpy

d3rlpy — a library for reinforcement learning from recorded history, without a live environment: the
d3rlpy.readthedocs.io site at the last patch of each of the 19 minor lines 0.2–2.8 (the first steps, the tutorials,
the API reference with a page for every algorithm and class — CQL, IQL, TD3+BC, Decision Transformer, `MDPDataset`,
`ReplayBuffer`, `FQE` —, the command line), the GitHub release notes and the PyPI records. In total, 1,036 documents
and 4,317 excerpts.

- port `8974`; the Claude Code entry is `d3rlpy-docs`, address `http://127.0.0.1:8974/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a minor line (`2.8`, `1.1`, `0.9`);
- not included: line 0.1 as a site, the notebooks from the repository, the theory of learning from recorded history
  (it is in `reinforcement-learning`);
- example question for the agent:
  `./df d3rlpy ask "How do I build an MDPDataset from logged data and train CQL on it?"`;
- member of the "Reinforcement learning" family (section "Instance families"): start it together with
  `reinforcement-learning`, `gymnasium` and `stable-baselines3`;
- the corpus has been in the archive from the very start;
- more detail in [instances/d3rlpy/README.md](instances/d3rlpy/README.md).

### ta-indicators

Technical indicator libraries for Python: the ta-lib.org site of TA-Lib 0.8 with a page for every function (the
formula, the unstable start, the parameters), the documentation of the TA-Lib wrapper for Python 0.4–0.8, the
documentation and the indicator code of pandas-ta-classic 0.3–0.9 (a fork of the deleted pandas-ta; the description of
an indicator is written in its function), the code of the ta library 0.1–0.11, the changelogs and the releases. In
total, 1,775 documents and 7,930 excerpts.

- port `8976`; the Claude Code entry is `ta-indicators-docs`, address `http://127.0.0.1:8976/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is written with the library prefix: `ta-lib-0.8`, `talib-python-0.8`, `pandas-ta-classic-0.9`,
  `ta-0.11`;
- not included: the built-in indicators of MetaTrader (they are in `mql5` and `mql4`), pandas, NumPy; the PyPI records
  have not been collected in full yet (from WSL, pypi.org answered only every other time);
- example question for the agent:
  `./df ta-indicators ask "How does TA-Lib smooth the averages in RSI, and how many first values are unstable?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/ta-indicators/README.md](instances/ta-indicators/README.md).

### onnx

The ONNX model format and the tools around it: the onnx.ai/onnx site 1.23 with a page for every operator
(TreeEnsembleClassifier and ZipMap among them), the site and the Python API reference of ONNX Runtime 1.32, the
skl2onnx site 1.20, the examples and the converters of onnxmltools 1.16, the release notes of ONNX and ONNX Runtime,
the changelogs. In total, 617 documents and 9,139 excerpts; the `sphinx-html` reader received the field `name_prefix`.

- port `8977`; the Claude Code entry is `onnx-docs`, address `http://127.0.0.1:8977/mcp`; the tools are `search_docs`
  and `read_section`;
- the version is written with the library prefix: `onnx-1.23`, `onnxruntime-1.32`, `skl2onnx-1.20`,
  `onnxmltools-1.16`; the sites are the current ones only;
- not included: running ONNX in MetaTrader 5 (it is in `mql5`), export from PyTorch (it is in `pytorch`); the PyPI
  records have not been collected in full yet;
- example question for the agent:
  `./df onnx ask "How do I convert an LGBMClassifier to ONNX and get probabilities as an array?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/onnx/README.md](instances/onnx/README.md).

### quant-trading

Books and papers on systematic trading and the Wyckoff method. From the user's files come Tharp 2nd ed. from EPUB,
Carver Leveraged Trading, Aronson, Pardo 2nd ed., Chan Algorithmic Trading and Quantitative Trading 2nd ed., Hilpisch
Python for Algorithmic Trading and AI in Finance, Vishwas and Patel, two books by Sperandeo, a book and two guides on
ICT and Smart Money, Elliott Wave Principle, and, on the Wyckoff method, Villahermosa, Weis, the Wyckoff Analytics
tutorial and Hutson's series of articles in Russian translation. Two books by Wyckoff himself (1910 and 1926) were
taken from Internet Archive, and four papers by Bailey and López de Prado on overfitting to history were taken from
Bailey's site. On 9 December 2026 eight open-access papers were added: on testing many rules at once (Sullivan,
Timmermann and White; Harvey, Liu and Zhu), on technical analysis, intraday volatility and order flow in the foreign
exchange market (Menkhoff and Taylor; Neely, Weller and Ulrich; Andersen and Bollerslev; Evans and Lyons), on
calibrating the probabilities of a model (Niculescu-Mizil and Caruana), and the ESMA analysis of binary options. On
10 December 2026 two more works were added from PDFs downloaded with a browser: López de Prado, Causal Factor
Investing, and Wald, Sequential Tests of Statistical Hypotheses (a 1945 scan, its pages recognised by OCR). On the
same day eight more books, a chapter and a draft were added from the user's files: Carver Systematic Trading, Grinold
and Kahn Active Portfolio Management 2nd ed., Isichenko Quantitative Portfolio Management, the collection by MacLean,
Thorp and Ziemba on the Kelly criterion with the chapter by Ziemba and MacLean, Bouchaud et al. Trades, Quotes and
Prices, Mauboussin The Success Equation, Dacorogna et al. An Introduction to High-Frequency Finance (a scan, its pages
recognised by OCR) and the first pages of the chapters of Harris Trading and Exchanges from the author's 2002 draft;
the 3rd edition of Hyndman and Athanasopoulos Forecasting: Principles and Practice was taken from the otexts.com site.
In total, 1,490 documents and 14,190 excerpts; there is a new reader, `epub-toc`, the `pdf-outline` reader received
the fields `titles` and `page_titles`, and the field `classes` of the `epub-local` reader now also takes `<div>`.

- port `8978`; the Claude Code entry is `quant-trading-docs`, address `http://127.0.0.1:8978/mcp`; the tools are
  `search_docs` and `read_section`;
- there are no versions: every book is one edition;
- not included: the documentation of platforms and libraries, the books by López de Prado and Jansen (they are in
  `tree-models`), the books on RL (they are in `reinforcement-learning`);
- example question for the agent:
  `./df quant-trading ask "What is an R-multiple and how does Tharp compute expectancy?"`;
- the corpus, the index and the book files are on this machine only, they are not in git;
- more detail in [instances/quant-trading/README.md](instances/quant-trading/README.md).

### backtesting

Libraries for Python that test strategies on history: the code and the guide examples of Backtesting.py 0.1–0.6 (the
reference is built from the code), the README, the page about other libraries, the changelog; the code of vectorbt
0.20–1.2, the vectorbt.dev pages and the releases. In total, 518 documents and 4,815 excerpts.

- port `8979`; the Claude Code entry is `backtesting-docs`, address `http://127.0.0.1:8979/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is written with the library prefix: `backtesting-0.6`, `vectorbt-1.2`;
- not included: the MetaTrader tester (it is in `mql5` and `mql4`), indicator formulas (they are in `ta-indicators`);
  the PyPI records have not been collected in full yet;
- example question for the agent:
  `./df backtesting ask "How do I attach a stop-loss and a take-profit to an order in Backtesting.py?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/backtesting/README.md](instances/backtesting/README.md).

### statsmodels

A Python library for statistical models and tests: the whole statsmodels.org site of every minor line, 0.6 and
0.8–0.15, each at its last patch — the user guide (regression, time series: `ARIMA`, `SARIMAX`, exponential smoothing,
`VAR`, regime switching; tests for stationarity and cointegration), the API reference with a page for every class,
method and function, the example notebooks, the release notes —, the GitHub release notes and the PyPI records. In
total, 33,392 documents and 47,620 excerpts.

- port `8980`; the Claude Code entry is `statsmodels-docs`, address `http://127.0.0.1:8980/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a minor line (`statsmodels-0.15`, `statsmodels-0.9`…);
- not included: lines 0.4–0.5 (the site does not publish them, they exist only on PyPI), GARCH models (they are in the
  `arch` package), pandas, NumPy, SciPy;
- example question for the agent: `./df statsmodels ask "How do I set seasonal_order in SARIMAX?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/statsmodels/README.md](instances/statsmodels/README.md).

### matplotlib

The main plotting library of Python: the whole matplotlib.org site of every minor line 1.2–3.11, each at its last
patch — the user guide (Figure and Axes, `subplots`, layout, axes with dates, annotations, animation, backends, saving
to a file), the API reference with a page for every `pyplot` function and every `Axes` method, the examples gallery,
what's new and the API changes —, the GitHub release notes and the PyPI records. In total, 21,977 documents and 61,274
excerpts.

- port `8981`; the Claude Code entry is `matplotlib-docs`, address `http://127.0.0.1:8981/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a minor line (`matplotlib-3.11`, `matplotlib-2.2`…);
- not included: lines 0.x–1.1 (the site does not publish them, they exist only on PyPI), seaborn, mplfinance, plotly,
  pandas plots;
- example question for the agent:
  `./df matplotlib ask "How do I save a figure without a display using the Agg backend?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/matplotlib/README.md](instances/matplotlib/README.md).

### pytest

A testing tool for Python: the docs.pytest.org site of every line that Read the Docs publishes (4.6, 6.2, 7.0–9.2) —
the how-to guides (fixtures, parametrisation, `pytest.raises`, `monkeypatch`, `tmp_path`, markers, configuration), the
API reference, the changelog —, the `doc/en` folder of the repository for lines 2.8–6.1 and 9.1, the GitHub release
notes and the PyPI records. In total, 1,621 documents and 10,145 excerpts.

- port `8985`; the Claude Code entry is `pytest-docs`, address `http://127.0.0.1:8985/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a minor line (`pytest-9.2`, `pytest-7.4`…);
- not included: lines 2.0–2.7 (their documentation is in the `.txt` format), the plugins pytest-asyncio, pytest-mock,
  pytest-cov, `unittest.mock`;
- example question for the agent: `./df pytest ask "How do I check the exception message with pytest.raises?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/pytest/README.md](instances/pytest/README.md).

### pyarrow

A Python library for Apache Arrow — columnar tables in memory and the files around them: the Python section of the
arrow.apache.org site of every major line 1.0–26.0 — the guide (Parquet, Feather, CSV, datasets spread across folders,
exchange with pandas and NumPy, `pyarrow.compute`, timestamps, IPC) and the API reference with a page for every class
and function —, the GitHub release notes and the PyPI records. In total, 6,434 documents and 17,922 excerpts.

- port `8986`; the Claude Code entry is `pyarrow-docs`, address `http://127.0.0.1:8986/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a major line (`pyarrow-26.0`, `pyarrow-18.1`…);
- not included: lines 0.x (the site does not publish them, they exist only on PyPI), Arrow for C++, Java and other
  languages, pandas, Polars, DuckDB;
- example question for the agent:
  `./df pyarrow ask "How do I write a Parquet file with zstd compression in PyArrow?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/pyarrow/README.md](instances/pyarrow/README.md).

### mplfinance

A Python library for financial charts from the matplotlib team: the README, the `markdown/` pages and the example
notebooks of `examples/` (additional series and panels, candle styles and colours, widths, the lines `hlines`,
`vlines`, `alines`, `tlines`, saving to a file, external axes, indicator examples) at the last tag of the lines
0.12.4, 0.12.8, 0.12.9 and 0.12.10, the library code with a description of every parameter of `mpf.plot`, the
changelog, the GitHub release notes, the PyPI records and the wiki pages. In total, 131 documents and 690 excerpts.

- port `8983`; the Claude Code entry is `mplfinance-docs`, address `http://127.0.0.1:8983/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a release number (`0.12.10b0`, `0.12.4a0`…); mplfinance has no stable releases, so all its versions
  are alpha or beta;
- not included: matplotlib itself (a separate instance, `matplotlib`), pandas, indicator formulas, the drafts in
  `examples/scratch_pad`;
- example question for the agent: `./df mplfinance ask "How do I add a MACD panel below candlesticks in mplfinance?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/mplfinance/README.md](instances/mplfinance/README.md).

### plotly

A Python library for interactive charts: the guide of the plotly.com/python site, from the `doc/python` folder of the
repository at the last patch of every minor line 4.4–7.1 (candlestick and OHLC charts, time series with `rangebreaks`
and a range slider, subplots and a second axis, lines and rectangles, tooltips, templates, saving to HTML and to an
image, Plotly Express), the API reference plotly.com/python-api-reference 7.1 with a page for every Plotly Express
function and every graph_objects class, the changelog, the GitHub release notes and the PyPI records. In total, 2,303
documents and 12,428 excerpts.

- port `8984`; the Claude Code entry is `plotly-docs`, address `http://127.0.0.1:8984/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a minor line (`plotly-7.1`, `plotly-5.24`…); the API reference is 7.1 only;
- not included: the guide before 4.4 (there was no `doc/` folder then; the changelog and PyPI exist), Dash, plotly.js,
  Plotly for R and Julia;
- example question for the agent: `./df plotly ask "How do I hide weekends on a candlestick chart in plotly?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/plotly/README.md](instances/plotly/README.md).

### seaborn

A Python library for statistical plots on top of matplotlib: the seaborn.pydata.org site of the current line 0.13 and
of the archived lines 0.9–0.12 — the introduction, the tutorial (distributions, relationships between variables,
categories, regression, grids of plots, palettes, styles, the `seaborn.objects` interface), the API reference with a
page for every function and class, the examples gallery, "What's new" of every version —, the GitHub release notes and
the PyPI records. In total, 837 documents and 1,998 excerpts.

- port `8982`; the Claude Code entry is `seaborn-docs`, address `http://127.0.0.1:8982/mcp`; the tools are
  `search_docs` and `read_section`;
- the version is a minor line (`seaborn-0.13`, `seaborn-0.9`…);
- not included: the site of lines 0.2–0.8 (the site's archive does not have them; "What's new", the releases and PyPI
  exist), matplotlib itself, pandas;
- example question for the agent:
  `./df seaborn ask "How do I draw a correlation heatmap with numbers in the cells in seaborn?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/seaborn/README.md](instances/seaborn/README.md).

### scipy

A Python library for scientific computing: the whole docs.scipy.org site at the last patch of every minor line
0.7–1.18 — the guide (statistics, optimisation, signal processing, interpolation, linear algebra), the API reference
with a page for every function and class, the release notes —, the GitHub release notes and the PyPI records. In
total, 48,946 documents and 71,285 excerpts.

- port `8987`; the Claude Code entry is `scipy-docs`, address `http://127.0.0.1:8987/mcp`; the tools are `search_docs`
  and `read_section`;
- the version is a minor line (`scipy-1.18`, `scipy-0.19`…);
- not included: NumPy (a separate instance, `numpy`), statsmodels, attribute pages shorter than 20 characters;
- example question for the agent:
  `./df scipy ask "How do I test whether returns are normally distributed with scipy?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/scipy/README.md](instances/scipy/README.md).

### arch

A Python library for volatility models and financial econometrics: the bashtage.github.io/arch site 9.0 (the guide,
the notebooks with examples, the API reference, the changes of every version), the code at the last tag of every major
line 4–9, the GitHub release notes and the PyPI records. In total, 1,318 documents and 4,702 excerpts.

- port `8988`; the Claude Code entry is `arch-docs`, address `http://127.0.0.1:8988/mcp`; the tools are `search_docs`
  and `read_section`;
- the version is a minor line (`arch-9.0`, `arch-4.19`…); the site is 9.0 only, the older lines are present as code;
- not included: statsmodels and SciPy (separate instances), the tests and the example data from the code;
- example question for the agent: `./df arch ask "How do I forecast volatility with a GARCH(1,1) model in arch?"`;
- the corpus has been in the archive from the very start;
- more detail in [instances/arch/README.md](instances/arch/README.md).

### konva

The Konva documentation, in English — Konva is a library that draws on the HTML5 canvas with objects (`Stage`,
`Layer`, shapes, events, dragging, `Transformer`, filters, animations) —, and the documentation of react-konva, its
wrapper for React. The konvajs.org site as of 16 November 2026 (Konva 10.9.1): the guide by topic, the React, Vue,
Svelte and Angular sections, 69 sandbox examples with code, the articles and the API reference of every class; the
code of the svelte-konva examples and of four react-konva applications; the README of every stable version and the npm
registry of the packages `konva`, `react-konva` and `react-konva-utils`; the Konva changelog 0.8–10.9, the release
notes of react-konva, the GitHub releases of both. 804 documents, 2,870 excerpts.

- port `8989`; the Claude Code entry is `konva-docs`, address `http://127.0.0.1:8989/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-konva`, embedding model `bge-small`;
- the version is a Konva line (`version: "10"`, `"10.9"`, `"9"`); the whole site carries 10.9.1; react-konva and
  react-konva-utils take a prefix (`"react-konva-19"`, `"react-konva-18"`, `"react-konva-utils-2"`); when no version
  is named, the answer is for Konva 10.9 and react-konva 19.3 (Konva 10 had 64% of the downloads in the week before
  17 November 2026, react-konva 19 had 61%);
- on the guide pages the same example stands under the captions "Vanilla:", "React:" and "Vue:";
- not included: pre-releases, the Chinese translation of the site, the packages `vue-konva`, `svelte-konva` and
  `ng2-konva`, the browser's Canvas API itself (the `mdn` instance), React itself (the `react` instance), other canvas
  libraries;
- example question for the agent:
  `./df konva ask "How do I resize and rotate a shape with Transformer in react-konva?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/konva/README.md](instances/konva/README.md).

### pixijs

The PixiJS documentation, in English — PixiJS is a library for fast two-dimensional graphics in the browser through
WebGL and WebGPU —, and the documentation of Pixi React (`@pixi/react`), PixiJS 3D and eight add-on packages. The
PixiJS 8 guide from the last tag of every minor 8.10–8.23; the API reference of 8.23.0 and of the last version of the
lines 7, 6, 5 and 4; the code of the official PixiJS 8 and 7 examples and of every step of the tutorials; the PixiJS 7
guide; the blog; the PixiJS guidelines for assistants; the react.pixijs.io site for `@pixi/react` 8 and 7; PixiJS 3D
0.1.0; the documentation of `@pixi/layout` and PixiJS Devtools; the README of every stable version and the npm
registry of eleven packages; the GitHub releases. 2,791 documents, 21,908 excerpts.

- port `8990`; the Claude Code entry is `pixijs-docs`, address `http://127.0.0.1:8990/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-pixijs`, embedding model `bge-small`;
- the version is a PixiJS line (`version: "8"`, `"8.23"`, `"7"`, `"6"`, `"5"`, `"4"`); everything else takes a prefix
  (`"react-8"`, `"3d-0.1"`, `"ui-2"`, `"sound-6"`, `"layout-3"`, `"devtools-2"`, `"tilemap-5"`,
  `"particle-emitter-5"`, `"gif-3"`, `"viewport-7"`); when no version is named, the answer is for PixiJS 8.23 and
  `@pixi/react` 8.0 (PixiJS 8 had 76% of the downloads in the week before 18 November 2026, PixiJS 7 had 13%, PixiJS 6
  had 9%);
- inherited class members are not repeated in the API reference: they are described on the page of the ancestor class,
  if the ancestor has a page in the corpus;
- not included: pre-releases, the guide editions 8.0–8.9, the API reference of the lines 1–3, third-party plugins
  (Spine and others), the Canvas API, WebGL and WebGPU themselves (the `mdn` instance), React itself (the `react`
  instance);
- example question for the agent: `./df pixijs ask "How do I load a texture and show a sprite in PixiJS 8?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/pixijs/README.md](instances/pixijs/README.md).

### fabricjs

The Fabric.js documentation, in English — Fabric.js is a library that turns the HTML5 canvas into a drawing surface
with objects that the user selects, drags, scales and rotates —, and the documentation of fabricjs-react, a community
wrapper for React. The fabricjs.com site as a snapshot of 17 November 2026: the guide with the "Old docs" articles,
the code of the examples and demos, the API reference of Fabric.js 7.4.0; the old site fabric5.fabricjs.com with the
API reference and the demos of Fabric.js 5; the READMEs of the repository's packages; the README of the stable
versions and the npm registry of `fabric`, `fabricjs-react`, `fabric-with-gestures`, `fabric-pure-browser` and
`@types/fabric`; the changelog and the GitHub releases. 1,001 documents, 8,171 excerpts.

- port `8991`; the Claude Code entry is `fabricjs-docs`, address `http://127.0.0.1:8991/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-fabricjs`, embedding model `bge-small`;
- the version is a Fabric.js line (`version: "7"`, `"7.4"`, `"6"`, `"5"`); everything else takes a prefix
  (`"fabricjs-react-2"`, `"fabric-with-gestures-4"`, `"fabric-pure-browser-5"`, `"types-fabric-5"`); when no version
  is named, the answer is for Fabric.js 7.4 (Fabric.js 7 had 61% of the downloads in the week before 18 November 2026,
  Fabric.js 6 had 18%, Fabric.js 5 had 14%);
- a class member inherited from an ancestor that has its own page is not repeated in the API reference of 7: it is
  described on the ancestor's page;
- not included: pre-releases, a separate API reference of line 6 and of lines 1–4, 25 demos of the old site that have
  no text, the Canvas API itself (the `mdn` instance), the SVG format itself (the `svg` and `mdn` instances), React
  itself (the `react` instance);
- example question for the agent: `./df fabricjs ask "How do I add a rectangle to a canvas in Fabric.js 7?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/fabricjs/README.md](instances/fabricjs/README.md).

### svgjs

The SVG.js documentation, in English — SVG.js is a lightweight library that creates, changes and animates SVG drawings
from JavaScript —, and the documentation of its official add-ons and of svgdom. The svgjs.dev site in its lines 3.2,
3.1, 3.0 and 2.7 as a snapshot of 20 November 2026; the README of every stable version and the npm registry of the
core packages `@svgdotjs/svg.js` and `svg.js`, of the add-ons draggable, draw, filter, panzoom, select, resize,
pathmorphing, topath, topoly and easing (each core has its own package name for them) and of svgdom; the changelogs of
SVG.js and svgdom; the GitHub releases. 402 documents, 2,083 excerpts.

- port `8992`; the Claude Code entry is `svgjs-docs`, address `http://127.0.0.1:8992/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-svgjs`, embedding model `bge-small`;
- the version is an SVG.js line (`version: "3"`, `"3.2"`, `"2"`); the add-ons and svgdom take a prefix
  (`"draggable-3"`, `"panzoom-2"`, `"select-4"`, `"svgdom-0"`), and the major of an add-on does not coincide with the
  major of the core; when no version is named, the answer is for SVG.js 3.2 and, where the code differs, for 2.7 as
  well (`@svgdotjs/svg.js` and `svg.js` each had about 1.1 million downloads in the week before 18 November 2026);
- the `ghdocs-kirby` reader strips the service fields of the Kirby pages (`Title:`, `Text:`, `----`);
- not included: pre-releases, the site lines 1.x and 2.0–2.6, the READMEs of third-party add-ons, the SVG format
  itself (the `svg` and `mdn` instances) and the browser DOM (the `mdn` instance), React itself (the `react`
  instance);
- example question for the agent: `./df svgjs ask "How do I animate a rectangle along the x axis with SVG.js 3?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/svgjs/README.md](instances/svgjs/README.md).

### paperjs

The Paper.js documentation, in English — Paper.js is a vector graphics library on top of the HTML5 canvas: paths made
of segments and Bézier curves, geometry, layers and groups, boolean operations on paths, mouse tools, animation,
import and export of SVG and JSON, the PaperScript language. The paperjs.org site at its releases 0.12.18, 0.12.20 and
0.13.0–0.17.0 (tutorials, features, FAQ, roadmap, examples); the API reference from the npm package for the last
version of every line 0.10–0.17 and for 0.12.18; the repository examples at 0.17.0 and 0.12.18; the README of every
stable version and the npm registry of `paper`, the registry of `paper-jsdom`, `paper-jsdom-canvas` and
`@types/paper`; the changelog and the GitHub releases. 437 documents, 2,199 excerpts.

- port `8993`; the Claude Code entry is `paperjs-docs`, address `http://127.0.0.1:8993/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-paperjs`, embedding model `bge-small`;
- the version is a line of two numbers, because there is no major version 1 (`version: "0.12"`, `"0.17"`,
  `"0.12.18"`); the other packages take a prefix (`"paper-jsdom-0.12"`, `"types-paper-0.12"`); for "how do I do this"
  questions the line is 0.12 (0.12.18 had 69% of the downloads in the week before 18 November 2026, the whole line
  0.12 had over 80%), for new features it is 0.17;
- inherited class members are not repeated in the API reference: `position` or `fillColor` for `Path` are described on
  the `Item` page, and `unite()` and `simplify()` on the `PathItem` page;
- the `ghdocs-woods` reader converts the site's markup (the tags `<title>`, `<api>`, `<paperscript>`), and the
  `npm-tarball-classdocs` reader takes the reference from the package;
- not included: pre-releases, the API reference of the lines 0.8 and 0.9, nine examples with embedded data of more
  than 40,000 bytes, the sketch.paperjs.org editor, the Canvas API and SVG themselves (the `mdn` instance), the SVG
  specifications (the `svg` instance);
- example question for the agent: `./df paperjs ask "How do I unite two paths in Paper.js 0.12?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/paperjs/README.md](instances/paperjs/README.md).

### snapsvg

The Snap.svg documentation, in English — Snap.svg is a library for working with SVG in modern browsers: drawing,
attributes and transformations, animation, events, filters, masks and work with a ready-made SVG file. The API
reference at every tag 0.1.0–0.5.1, one section per method; the pages of the snapsvg.io site; the code of the demos
and of the step-by-step tutorial "Getting Started"; the README at every tag; the changelog; the README and the npm
registry of `snapsvg-cjs`, the registry of `snapsvg` and `@types/snapsvg`. 54 documents, 347 excerpts.

- port `8994`; the Claude Code entry is `snapsvg-docs`, address `http://127.0.0.1:8994/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-snapsvg`, embedding model `bge-small`;
- the version is a line of two numbers, because there is no major version 1 (`version: "0.5"`, `"0.4"`, `"0.5.1"`);
  the other packages take a prefix (`"snapsvg-cjs-0.0"`, `"types-snapsvg-0.5"`); when no version is named, the answer
  is for Snap.svg 0.5.1 (93% of the downloads in the week before 18 November 2026);
- the last version, 0.5.1, came out in February 2017, and there have been no new releases since;
- the `ghdocs-history-drjs` reader parses the reference page (dr.js): a search excerpt is a whole method;
- not included: third-party plugins, other people's libraries from the demo folders, the SVG format itself (the `svg`
  and `mdn` instances) and the browser DOM (the `mdn` instance);
- example question for the agent: `./df snapsvg ask "How do I load an SVG file and animate one of its paths?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/snapsvg/README.md](instances/snapsvg/README.md).

### svgo

The SVGO documentation, in English — SVGO is a Node.js library and the `svgo` command that shrinks SVG files with a
chain of plugins —, and the documentation of the packages that run it from other tools. The svgo.dev site from the
last tag of every line 3.0–4.1: the introduction, usage in Node.js and in the browser, `preset-default`, a page for
every plugin with its parameters, the plugin API, the migration guides; the "how it works" guide of the lines 1.0–2.8;
the README of every stable version of `svgo` 0.0.1–4.1.0 and the npm registry; the changelog up to 1.3.2; the GitHub
releases; the README of every version and the registry of `svgo-loader`, `postcss-svgo`, `@svgr/plugin-svgo`,
`imagemin-svgo`, `gulp-svgmin` and `vite-plugin-svgo`. 540 documents, 1,129 excerpts.

- port `8995`; the Claude Code entry is `svgo-docs`, address `http://127.0.0.1:8995/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-svgo`, embedding model `bge-small`;
- the version is an SVGO line (`version: "4"`, `"4.1"`, `"3"`, `"2"`, `"1"`); the wrappers take a prefix
  (`"svgo-loader-5"`, `"postcss-svgo-9"`, `"svgr-plugin-svgo-8"`, `"imagemin-svgo-12"`, `"gulp-svgmin-4"`,
  `"vite-plugin-svgo-3"`); when no version is named, the answer is for SVGO 4.1 (line 4 had 42% of the downloads in
  the week before 18 November 2026, line 3 had 31%, line 2 had 17%, line 1 had 9%);
- the parameters of a plugin lie in the YAML header of its page: the `ghdocs-history-svgo` reader moves them into the
  text as a "Parameters" section;
- not included: pre-releases, the plugin pages of the lines 1 and 2 (only the README with the table of plugins
  exists), the code of the plugins, the documentation of webpack, PostCSS, SVGR, gulp and Vite themselves, the SVG
  format itself (the `svg` and `mdn` instances);
- example question for the agent: `./df svgo ask "How do I keep the viewBox when optimizing with SVGO 3?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/svgo/README.md](instances/svgo/README.md).

### svg

The specifications of the SVG format, in English — the primary source for what every element, attribute and property
means. SVG 2 in two editions (the snapshot of the W3C candidate recommendation of 6 October 2026 and the editors'
draft), SVG 1.1 (second edition, a W3C recommendation of 2011), the modules to which SVG 2 moved some of its
chapters — Filter Effects 1, CSS Masking 1, Compositing and Blending 1, CSS Transforms 1, Motion Path 1 (the W3C
publication and the editors' draft) and SVG Animations —, the working group drafts SVG Strokes, Markers, Paths,
Integration, SVG Native and CSS Fill and Stroke 3, the accessibility specifications SVG-AAM 1.0, WAI-ARIA Graphics
Module 1.0 and Graphics-AAM 1.0. 295 documents, 3,333 excerpts.

- port `8996`; the Claude Code entry is `svg-docs`, address `http://127.0.0.1:8996/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-svg`, embedding model `bge-small`;
- the version is a generation of the format: `version: "2"` is the whole SVG 2 generation (the snapshot, the drafts,
  the modules), `"2.draft"` is the editors' drafts only, `"1.1"` is SVG 1.1 only; when no version is named, the search
  shows the most recent edition of a section;
- identical text of the publication and of the draft is one excerpt with both labels, so the list of editions of an
  excerpt shows where the draft has moved away from the publication (1,086 excerpts are shared);
- the `svg-chapters` reader parses the multi-page editions of SVG, and `spec-html-edition` parses the single-page
  specifications; section numbers remain only in the document title, and MathML formulas are written as text;
- not included: browser support data and guides (the `mdn` instance), SVG Tiny 1.2 and SVG 1.0, other CSS modules,
  libraries for SVG (`svgjs`, `snapsvg`, `paperjs`, `d3`), file optimisation (`svgo`);
- example question for the agent: `./df svg ask "How are the flags of the elliptical arc command defined?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/svg/README.md](instances/svg/README.md).

### pdf-js

The documentation of JavaScript libraries for working with PDF, in English — 23 npm packages in one instance, so that
the library that does a task can be found by the task. Reading and display: PDF.js (`pdfjs-dist`), `react-pdf`,
`@react-pdf-viewer/core`. Changing an existing PDF: `pdf-lib`, `@cantoo/pdf-lib`, `@pdf-lib/fontkit`, `pdf-merger-js`.
Creating a PDF from code: jsPDF with `jspdf-autotable`, PDFKit, pdfmake, `@react-pdf/renderer`, pdfme. HTML to PDF:
the Puppeteer pages about `Page.pdf()`, and `html2pdf.js`. Text extraction: `pdf-parse`, `unpdf`, `pdf2json`,
`pdf.js-extract`. Display, annotations and redaction: MuPDF.js (`mupdf`). Pages to images: `pdf-to-img`, `pdf2pic`,
`node-poppler`. Signing: `@signpdf/signpdf`. Guides, API references, examples, the README of the stable versions,
changelogs, releases and the npm registry. 2,251 documents, 10,321 excerpts.

- port `8997`; the Claude Code entry is `pdf-js-docs`, address `http://127.0.0.1:8997/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-pdf-js`, embedding model `bge-small`;
- the version is the line of one package with its prefix (`version: "pdf-lib-1"`, `"pdfjs-dist-6"`, `"jspdf-4"`,
  `"pdfkit-0"`, `"pdfmake-0"`, `"react-pdf-renderer-4"`, `"react-pdf-11"`, `"mupdf-1"`, `"puppeteer-25"`); without a
  version the search goes through all the packages at once — this is how one searches when a task is named and not a
  library;
- the "task → library" map is written in the description of the search tool;
- the reference of the MuPDF JavaScript API is parsed by the reader `ghdocs-history-jsdomain`: every method is a
  separate section;
- not included: pre-releases, the PDF format itself, the rest of the Puppeteer documentation, PyMuPDF and MuPDF in C
  (the instance `mupdf`), the poppler and Ghostscript utilities (the instance `doc-tools`), Playwright (the instance
  `playwright`);
- example question for the agent: `./df pdf-js ask "How do I merge two PDF files in Node.js?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/pdf-js/README.md](instances/pdf-js/README.md).

### mupdf

The MuPDF and PyMuPDF documentation, in English. MuPDF is a C library from Artifex that reads, renders, converts and
changes PDF, XPS, EPUB and other documents, with the command-line utility `mutool`; PyMuPDF is its Python binding.
MuPDF: the documentation of the lines 1.3–1.28 in all three layouts of the site (the guide, the C API reference,
recipes, a page for each `mutool` command), the header files `include/mupdf` of every line 1.3–1.28 with a description
of every function, examples in C, the man pages, the file `CHANGES` and the book Robin Watts, MuPDF Explored, Artifex
Software, 2023. PyMuPDF: the documentation of the lines 1.16–2.1 (a page per class with a section for each method,
recipes, the FAQ, PyMuPDF4LLM, PyMuPDF Pro, PyMuPDF Layout), code examples, changelogs, the GitHub releases and the
PyPI history of five packages. 2,550 documents, 12,315 excerpts.

- port `8998`; the Claude Code entry is `mupdf-docs`, address `http://127.0.0.1:8998/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-mupdf`, embedding model `bge-small`;
- the version is the line of one product with its prefix, because the line numbers of MuPDF and PyMuPDF coincide
  (`version: "mupdf-1.28"`, `"pymupdf-2"`, `"pymupdf-1.27"`, `"pymupdf4llm-2"`, `"pymupdfpro-1"`); the book has no
  version, and a search with `version` does not see it;
- the C header files are split by the reader `ghcode-history-ch`: a section is a group of declarations with its own
  comment, and the title of the section is the names of the functions and types;
- the reference of the PyMuPDF classes is parsed by the reader `ghdocs-history-pydomain`: every method of a class is a
  separate section with a title such as "Page.get_text()";
- not included: pre-releases, the JavaScript API of the MuPDF library (MuPDF.js and `mutool run` scripts — the
  instance `pdf-js`), the PDF format itself, the poppler, Ghostscript and qpdf utilities (the instance `doc-tools`),
  other PDF libraries for Python;
- example question for the agent: `./df mupdf ask "How do I extract the words of a page with PyMuPDF?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/mupdf/README.md](instances/mupdf/README.md).

### sharp

The sharp, libvips and pyvips documentation, in English. sharp is a Node.js module for image processing (resizing,
format conversion, compositing); libvips is the C library that does this work inside sharp, with the utilities `vips`
and `vipsthumbnail`; pyvips is its Python binding. sharp: the documentation of the lines 0.11–0.35 (the API reference,
installation, performance), the changelog since 0.10.0, the TypeScript types of the lines 0.32–0.35, the README of
every stable version, the npm history, the GitHub releases and the sharp-libvips releases with the table of bundled
libraries. libvips: the C API reference of the lines 8.1–8.18 taken from the comments in the code (a section for each
function, type and enumeration), the guide, the man pages, the file `ChangeLog`, the releases, the "What's new in
libvips" posts for 8.5–8.18. pyvips: the documentation of the lines 2.0–3.2, the docstrings of the code, examples, the
changelog and the PyPI history. 2,507 documents, 8,899 excerpts.

- port `8999`; the Claude Code entry is `sharp-docs`, address `http://127.0.0.1:8999/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-sharp`, embedding model `bge-small`;
- the version is the line of one product with its prefix (`version: "sharp-0.35"`, `"sharp-0.34"`, `"libvips-8.18"`,
  `"pyvips-3.2"`, `"sharp-libvips-1.3"`); the "What's new in libvips" posts have no version, and a search with
  `version` does not see them;
- the reference of the libvips functions is put together by the reader `ghcode-history-gtkdoc`: every gtk-doc comment
  above a function in the C code is a separate section with a title such as "vips_resize()", the declaration, the
  parameters and the description;
- the libvips guide is read by `ghdocs-history-gidocgen`, and the sharp changelog, where the version is only in the
  file name, is read by `ghdocs-filever`;
- not included: pre-releases, the other libvips bindings (ruby-vips, php-vips, NetVips, the C++ API), the SVG format
  (the instance `svg`), SVG optimisation (the instance `svgo`), other image tools;
- example question for the agent: `./df sharp ask "How do I resize an image to 300 pixels wide and save it as WebP?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/sharp/README.md](instances/sharp/README.md).

### pandoc

The documentation of pandoc and of the tools around it, in English. pandoc is a command-line program that converts
documents between markup formats: Markdown, Word, HTML, LaTeX, EPUB, PDF through an engine, and dozens of others. The
user's guide of every line 0.10–3.14 with a section for each command-line option and each template variable; the
folder `doc` of the lines 2.0–3.14 with the Lua filters reference, JSON filters, custom readers and writers, and
pandoc-server; the changelog, the GitHub releases, the default templates of every output format, the code of the
WebAssembly build. For Node.js and JavaScript — the README and the npm history of nine packages: `pandoc-wasm`,
`node-pandoc`, `pandoc-filter`, `mermaid-filter`, `pandiff`, `pandoc`, `node-pandoc-promise`, `simple-pandoc`,
`pandoc-bin`. Also pandoc-crossref, the Docker images `pandoc/*`, and for Python — pypandoc, panflute and
pandocfilters. 1,241 documents, 7,763 excerpts.

- port `9000`; the Claude Code entry is `pandoc-docs`, address `http://127.0.0.1:9000/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-pandoc`, embedding model `bge-small`;
- the version is the line of one product with its prefix (`version: "pandoc-3.14"`, `"pandoc-2.19"`,
  `"pandoc-wasm-1"`, `"pandoc-crossref-0.3"`, `"pypandoc-1.17"`, `"panflute-3"`); the pages of the Docker images have
  no version, and a search with `version` does not see them;
- the guide is read by `ghdocs-history-deflist`: an option written in the guide as an item of a definition list
  becomes a separate section with a title such as "--toc-depth", and a function of the Lua reference gets its full
  name, such as "pandoc.utils.stringify", in the heading;
- not included: pre-releases, the reference of the pandoc library in Haskell, Quarto, the specifications of the
  formats, the Lua language itself; LibreOffice is in the instance `libreoffice`, and the poppler, Ghostscript and
  qpdf utilities are in the instance `doc-tools`;
- example question for the agent: `./df pandoc ask "How do I convert Markdown to PDF with a table of contents?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/pandoc/README.md](instances/pandoc/README.md).

### pdf-python

The documentation of Python libraries for working with PDF files, in English: 24 packages in one instance, so that the
search can start from the task. Reading and changing an existing file: pypdf (the site of the lines 3–7 and the code
of the lines 1–7), its old name PyPDF2, pikepdf, pdfrw, the command-line program pdfly. Extracting text and tables:
pdfplumber, pdfminer.six, Camelot, tabula-py, pdftotext. Creating a PDF from code: ReportLab (the user guide, the code
of the lines 3.5–5.1), fpdf2, borb, svglib. Converting HTML to PDF: WeasyPrint (the site of the versions 52–70),
xhtml2pdf, pdfkit. Converting pages to images: pypdfium2, pdf2image. Forms — PyPDFForm, digital signature — pyHanko,
PDF to Word — pdf2docx, images to PDF — img2pdf. For every library the corpus holds the documentation site, the PyPI
record and the code of the package at the tags of the lines, and also the changelog or the GitHub releases.
7,981 documents, 54,116 excerpts.

- port `9001`; the Claude Code entry is `pdf-python-docs`, address `http://127.0.0.1:9001/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-pdf-python`, embedding model `bge-small`;
- the version is the line of one library with its prefix (`version: "pypdf-7.1"`, `"pypdf2-3.0"`, `"reportlab-5.1"`,
  `"pdfminer-20260107"`, `"weasyprint-70"`, `"fpdf2-2.9"`); the pages of the site docs.reportlab.com and the borb
  guide with examples have no version, and a search with `version` does not see them;
- the code of a package is stored as one section per class and per function: it is used to check the signature and the
  default value of a parameter in the line that is needed;
- the same page from the site and from the repository is merged into one section (`slug_rewrite` and `families` in
  `config.json`);
- not included: pre-releases, PyMuPDF (the instance `mupdf`), OCRmyPDF (the instance `tesseract`), JavaScript
  libraries (the instance `pdf-js`), the poppler, Ghostscript and qpdf utilities (the instance `doc-tools`), the PDF
  specification, document parsers based on machine learning;
- example question for the agent: `./df pdf-python ask "How do I merge two PDF files and add a password?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/pdf-python/README.md](instances/pdf-python/README.md).

### vercel

The Vercel documentation, in English: the whole documentation of vercel.com/docs — deployments, projects and
environments, environment variables, domains, Vercel Functions and Fluid compute, Routing Middleware, the CDN and the
cache, ISR, Blob, Global Config (formerly Edge Config), Cron Jobs, Queues, Sandbox, Firewall, Deployment Protection,
Observability, `vercel.json` and `vercel.ts`, every CLI command, the REST API reference, error codes, plans and
limits —, the help at vercel.com/kb, the changelog, the blog and the Vercel Academy courses as a current snapshot (the
site has no versions); the README of the last patch of every stable minor line of the CLI `vercel` and of 18 packages
`@vercel/*` and `flags`; the changelogs of nine packages and the releases of three. 7,016 documents, 55,760 excerpts;
the vectors are computed on the GPU.

- port `9002`; the Claude Code entry is `vercel-docs`, address `http://127.0.0.1:9002/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-vercel`, embedding model `bge-small`;
- only the packages have a version, each with its own prefix: the CLI is `"cli-66"`, the rest go by their short name
  (`"functions-3"`, `"blob-2"`, `"sdk-1"`, `"flags-4"`); the pages of the site carry no version;
- not included: the model catalog of AI Gateway (the documentation of AI Gateway itself is included), marketing pages,
  the listing pages of the changelog, the blog and the help, pre-releases of the packages, the AI SDK (there is
  `vercel-ai-sdk` for it);
- example question for the agent: `./df vercel ask "How do I set maxDuration for a Vercel Function?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/vercel/README.md](instances/vercel/README.md).

### netlify

The Netlify documentation, in English: the whole documentation of docs.netlify.com — builds and `netlify.toml`,
deployments, Deploy Previews, environment variables, Netlify Functions, Edge Functions, Blobs, Netlify Database, the
cache, Image CDN, `_redirects`, headers, domains, Forms, Identity, access protection, frameworks, extensions, plans
and limits —, the guides of developers.netlify.com, the changelog, the blog and the knowledge base of www.netlify.com
as a current snapshot (the sites have no versions); the Netlify API reference from OpenAPI; the Netlify CLI command
reference at the last tag of every minor line 3.0–27.20; the README of the last patch of every stable minor line of
`netlify-cli` and of 19 packages `@netlify/*`; the changelogs. 5,099 documents, 20,991 excerpts; the vectors are
computed on the GPU.

- port `9003`; the Claude Code entry is `netlify-docs`, address `http://127.0.0.1:9003/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-netlify`, embedding model `bge-small`; `max_per_doc: 1`;
- only the packages have a version, each with its own prefix: the CLI is `"cli-27"` (the command reference, the
  README, the changelog), the rest go by their short name (`"functions-6"`, `"blobs-11"`, `"nextjs-5"`); the pages of
  the sites carry no version;
- not included: the catalog of integrations and marketing pages, the listing pages of the changelog and the blog, nine
  prompt templates without markdown, the CLI command reference 0.x–2.x, pre-releases, internal build packages;
- example question for the agent: `./df netlify ask "How do I write a scheduled function on Netlify?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/netlify/README.md](instances/netlify/README.md).

### remark42

The documentation of Remark42, in English — a comment engine by Umputun that is installed on one's own server: a
backend in Go and a widget in JavaScript. The pages of the site remark42.com (installation, all the server parameters,
login providers, email and Telegram, notifications, pre-moderation, the settings of the widget and `remark_config`,
styles, SPA, backups, import from Disqus, WordPress and Commento, migrating addresses, the guides for nginx, reproxy,
Kubernetes, Astro and Gatsby, the API) from the last tag of every minor 1.9–1.19 and from the branch `master`, that
is, the live site; the README and the folder `docs/` of the versions 1.0–1.8, where all the documentation lived before
the site appeared; the README of the backend, of the frontend and of the store example; the code of the TypeScript API
client `@remark42/api` from the tags 1.11–1.16 and its record in the npm registry; the GitHub releases v1.0.0–v1.19.0;
the tags of the Docker image `umputun/remark42`. 338 documents, 1,129 excerpts.

- port `9004`; the Claude Code entry is `remark42-docs`, address `http://127.0.0.1:9004/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-remark42`, embedding model `bge-small`; `max_per_doc: 2`;
- the version is the number of the tag (`"1.19"`, `"1.19.0"`); the branch `master` carries the label `"1.20-dev"`, so
  that the search treats it as the newest; the npm record of the package `@remark42/api` is `"api-0.6"`;
- not included: the tarball of `@remark42/api` from npm (the last alpha is empty, the code was taken from the
  repository), pkg.go.dev, the source code of the backend and of the widget, the developers' internal notes
  `docs/backlog` and `docs/plans`;
- example question for the agent: `./df remark42 ask "How do I enable anonymous comments in Remark42?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/remark42/README.md](instances/remark42/README.md).

### qdrant

The documentation of Qdrant, in English — a vector database in Rust, on which the meaning search of the factory itself
stands —, and of FastEmbed, the Python library that computes the vectors for it. The site qdrant.tech as a snapshot
of 16 December 2026: the documentation, technical articles, the blog and the courses; the REST API specification
(OpenAPI) of the server for the last edition of every minor 0.4–1.20; the configuration files of the server
(`config.yaml`, `production.yaml`, `development.yaml`) from the last tag of every minor 0.2–1.20; the GitHub releases
of the server, `qdrant-client`, `qdrant-js` and FastEmbed; the PyPI records (`qdrant-client`, `fastembed`,
`fastembed-gpu`) and the npm records (`@qdrant/js-client-rest`, `@qdrant/js-client-grpc`) with the README of every
stable version; the tags of the Docker image `qdrant/qdrant`; the FastEmbed documentation and the code of the package
`fastembed` 0.10.0. 1,436 documents, 10,730 excerpts.

- port `9005`; the Claude Code entry is `qdrant-docs`, address `http://127.0.0.1:9005/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-qdrant`, embedding model `bge-small`; the family `openapi` collapses 29 editions of the API
  into one position in the results;
- the version of the server is the number of a line or of a release (`"1.20"`, `"1.19.2"`); the clients and FastEmbed
  have their own prefix (`"client-1.20"`, `"js-1.20"`, `"fastembed-0.10"`, `"fastembed-gpu-0.10"`); the pages of the
  site carry no version;
- new in the readers: `sitemap-md-h1` (markdown twins, with the title taken from `<h1>` or `<title>` when the twin has
  none) and `outline: ["yaml"]` in `ghcode-history` (YAML is split into sections by the keys of the first and second
  level);
- not included: code examples in languages other than HTTP (the `snippets` pages of the site), the Rust code of the
  server, the documentation of the integration frameworks;
- example question for the agent: `./df qdrant ask "What is the difference between /readyz and /healthz?"`;
- the corpus and the index are outside git (the repository of the site has no licence); the texts and the raw store
  are in the archive;
- more detail in [instances/qdrant/README.md](instances/qdrant/README.md).

### kotlin

The documentation of the Kotlin language, in English: the site kotlinlang.org for version 2.5.0 together with Kotlin
Multiplatform; the same site at the end of every minor line 1.0–2.4; the API reference of the standard library, of the
Gradle plugin and of the libraries `kotlinx.coroutines`, `kotlinx.serialization`, `kotlinx-datetime` and
`kotlinx.collections.immutable`; the language specification; the KEEP change proposals; the guides of these four
libraries from the last tag of every minor; the changelogs and the GitHub releases; the versions of the packages in
Maven Central and npm. 11,234 documents, 43,174 excerpts.

- port `9006`; the Claude Code entry is `kotlin-docs`, address `http://127.0.0.1:9006/mcp`; the tools are
  `search_docs` and `read_section`;
- Qdrant collection `docs-kotlin`, embedding model `bge-small`;
- the Kotlin version is the number of a line or of a release (`"1.9"`, `"2.4.21"`); the libraries have their own
  prefix (`"coroutines-1.11"`, `"serialization-1.13"`, `"datetime-0.9"`, `"immutable-0.5"`); the specification is
  `"spec"`, the proposals are `"keep"`;
- new readers: `writerside-llms` and `ghdocs-history-writerside` (a site built with Writerside), `dokka-html` (the
  Dokka reference), `html-pages-katex` (pages with KaTeX formulas), `changelog-heading-lists` and `ghreleases-lists`
  (long lists of changes);
- not included: the code of the compiler and of the libraries, old editions of the API reference, Android, Ktor,
  Spring and Gradle as separate projects;
- example question for the agent: `./df kotlin ask "How do I group a list by key in Kotlin?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/kotlin/README.md](instances/kotlin/README.md).

### swift

The documentation of the Swift language, in English: the book The Swift Programming Language in the edition of every
minor version 1.0–6.4; the standard library reference 2.2–6.4 together with `Regex`; the explanations of the compiler
messages; all the Swift Evolution proposals; the guides and the blog of swift.org; the guide for migrating to Swift 6;
Swift Package Manager and Swift Testing of every minor; the guides of the Apple packages Collections, Algorithms,
Async Algorithms and Argument Parser; the changelogs and the GitHub releases. 4,312 documents, 36,944 excerpts.

- port `9007`; the Claude Code entry is `swift-docs`, address `http://127.0.0.1:9007/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-swift`, embedding model `bge-small`;
- the Swift version is the number of a line or of a release (`"5.9"`, `"6.4.4"`); the packages have their own prefix
  (`"swiftpm-6.4"`, `"testing-6.4"`, `"collections-1.7"`, `"argument-parser-1.8"`); the proposals are `"evolution"`,
  the site is `"swift.org"`;
- new readers: `ghdocs-history-docc` (the DocC markup and the old editions of the book), `ghdocs-history-swiftorg`
  (the site swift.org), `ghcode-history-swift` (the API reference from the comments in the code), `changelog-swift`
  and `ghreleases-swift` (the Swift versions in the changelogs and the tags);
- not included: SwiftUI, UIKit, Foundation and the rest of developer.apple.com, the code of the compiler, the API
  reference of the Apple packages;
- example question for the agent: `./df swift ask "How do I group an array by key in Swift?"`;
- the corpus and the raw store have been in the archive from the very start;
- more detail in [instances/swift/README.md](instances/swift/README.md).

### cuda

The NVIDIA CUDA documentation, in English: the full set of guides and references of the CUDA Toolkit of every minor
line 8.0–13.5 (the Programming Guide, `nvcc`, NVRTC, PTX, the Runtime, Driver and Math APIs, installation, release
notes) together with the libraries cuBLAS, cuFFT, cuRAND, cuSOLVER, cuSPARSE, NPP and nvJPEG; Nsight Compute, Systems
and Visual Studio Edition; CUPTI, Compute Sanitizer, NVML, `nvidia-smi` with the full list of the `--query-gpu`
fields, `nvidia-ml-py`; MPS, MIG, GPUDirect Storage; the `cuda-samples` examples and CCCL (Thrust, CUB, libcu++).
43,411 documents, 159,672 excerpts.

- port `9008`; the Claude Code entry is `cuda-docs`, address `http://127.0.0.1:9008/mcp`; the tools are `search_docs`
  and `read_section`;
- Qdrant collection `docs-cuda`, embedding model `bge-small`; the family `toolkit` collapses the editions of one page;
- the version of the CUDA Toolkit is the number of a line or of a release (`"12.6"`, `"13.5.1"`); the rest have their
  own prefix (`"nsight-compute-2026.4"`, `"cupti-13.5.0"`, `"nvml-620"`, `"cuda-samples-13.5"`, `"cccl-3.6.1"`);
- new readers: `cuda-docs` (a documentation set as a zip file or by crawling the site; DITA, Sphinx and Doxygen) and
  `smi-help` (the help that the program `nvidia-smi` prints itself);
- not included: CUDA before 8.0, Nsight Visual Studio Edition of the year 2019 and 2024.4, cuDNN, TensorRT, OpenCL;
- example question for the agent: `./df cuda ask "How do I read the GPU temperature with nvidia-smi?"`;
- the corpus and the index are outside git (NVIDIA allows its texts to be reproduced only with written permission);
  the texts and the raw store are in the archive;
- more detail in [instances/cuda/README.md](instances/cuda/README.md).

## Protection

- The server-side output sanitiser is a tripwire for the obvious wordings of embedded instructions, not a classifier:
  an excerpt that trips it is removed from the answer whole, and the hit is written to the log; it does not recognise
  an instruction said in other words.
- A narrow list of tools — the server exposes only two: search, and reading an excerpt by an id from the search
  results.
- The whitelist of sources — the updater fetches only what is declared (see above).
- The project's own agent (Mode A) — all four client-side layers; it connects to the port of its instance. When the
  client is Claude Code, these four layers are already on its side, and the first three items remain on the server.

## Readers

A reader is a handler for one source format: it takes the response and returns the clean text of a document. The
ECMAScript domain brings six: `toc` (a multi-page edition, chapters dynamically), `page` (one ecmarkup page), `rfc`,
`report` (Unicode reports with section numbers), `ldml` (the parts of UTS #35), `pdf`. The React domain brings ten,
and they are tied not to React but to the way a site serves a page: `llms` (the llms.txt list and the markdown of the
pages), `mdblog` (a blog where a post is served as markdown), `nextdata` (a site on Next.js), `gatsby` and
`gatsby-blog` (a site on Gatsby with `page-data.json`), `ghdocs` (markdown documentation at a tag of a GitHub
repository), `changelog` (CHANGELOG.md, split into versions), `ghreleases` (GitHub release notes), `mdpage` (one
markdown page), `ghcommit` (one GitHub commit).

A new domain adds its readers as a separate module in `engine/readers/` and puts its own `sources.json` in place; the
engine is not touched — the modules of the readers folder are imported by themselves, and they do not have to be
registered anywhere.

The `sections` field in `config.json` says how to split a document into excerpts: `numbered` — by the section numbers
of the specification, `markdown` — by the "## Title" headings that the site readers put in.

## Status and roadmap

Eleven instances are alive — `ecmascript` (moved from `final/`), `react`, `nestjs`, `astro`, `supabase`,
`react-router`, `clerk`, `tanstack-query`, `react-hook-form`, `zod` and `zustand` — and all of them hold only the data
of the domain: the corpus, `sources.json`, `config.json`, `prompts/`, `checks.json`, `.env`, `.mcp.json`. All the code
is shared — `engine/` (how to build a corpus), `server/` (the MCP server, the four layers, the project's own agent),
`common/` (search by words and by meaning, the domain profile). Search goes both by words (BM25) and by meaning
(fastembed + Qdrant); the server answers both on stdio and on HTTP. Only the scaffold for new domains is left.

Done:

1. The skeleton of the factory: `engine/` and `instances/ecmascript/` (the content of `final/` moved there). The
   structure is new, the behaviour is the same.
2. `sources.json` + a generic updater with a whitelist: `./df <domain> refresh` fetches into `corpus/` (instead of the
   two former downloaders in `final/challenges/`). Plus the passport `corpus/index.json` and `./df <domain> check` —
   what has changed upstream or what new has been added.
3. The HTTP server: the `--serve` mode, the port, collection and model from `config.json`, the step `./df <domain>
   serve`, the URL entry in `.mcp.json`.
4. The shared `server/`: the code of the server, the agent and the four layers moved from `instances/ecmascript/base/`
   to `docfactory/server/`, and the shared search moved to `docfactory/common/`. An instance is now a pure data
   folder; `df` tells the code which domain to work with through the variable `DF_INSTANCE_DIR`, and the location of
   the code itself no longer decides it.
5. The first framework instance — `react`. With it, nothing of ECMAScript was left in the shared code: the tool
   descriptions, the server name, the agent prompt, the refusal, the allowed domains and the corpus checks moved into
   the instance profile (`config.json`, `prompts/`, `checks.json`), the splitting into excerpts handles markdown
   headings, documents carry a version, and readers are discovered by themselves — a new module in `engine/readers/`
   is not registered anywhere. This did not change the behaviour of ecmascript: the excerpts, the descriptions and the
   tool schemas were compared byte by byte before and after.

6. The third domain — `nestjs`, the first one built by a ready instruction and not from scratch. It showed the limit
   of the existing readers: the current `llms` and `ghdocs` rejected pages without a YAML header, where the first
   heading carries the title. Instead of editing them, a separate module `engine/readers/mdheading.py` was added, with
   the copies `llms-heading` and `ghdocs-heading` — working instances must not shift because of a new domain, and the
   corpora of ecmascript and react are byte for byte the same after this. The same goes for documentation older than
   markdown: `engine/readers/ngpages.py` reads pages from the Angular times — the template and the component class as
   a pair — and lines 5 and 4 stopped being release notes alone.

Left to do:

7. The factory `./df new <domain>` — a scaffold of an empty instance (a config with a profile, an empty
   `sources.json`, stubs of `prompts/` and `checks.json`, a `.mcp.json` on a free port). It is now known what exactly
   the skeleton needs: everything that had to be created by hand for `react` and `nestjs`, and what of it repeated.
8. Later: snapshot editions of the corpus and a passport of the collection (versioning).
