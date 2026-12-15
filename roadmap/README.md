# FreeUnit Roadmap

Technical roadmap documents for the FreeUnit fork. Start with [**unit-roadmap.md**](unit-roadmap.md) — it's the hub document that consolidates cross-cutting work and links everything else.

**Status as of 2026-12-15.** Latest release **1.37.3** (2026-11-27); `master` is `944a356` (2026-12-13) with an open 1.38.0 changelog section. Next: **1.37.4** (due 2026-12-31), **1.38** (hard date 2027-01-29), **1.39** — scope in [unit-roadmap.md](unit-roadmap.md) → _Status as of 2026-12-15_. Every file below now has a dated status section and a _Dropped / superseded_ list at the end; points not checked against the tree are marked "(unverified)".

## Documents

| File | Purpose | Status as of 2026-12-15 |
|---|---|---|
| [unit-roadmap.md](unit-roadmap.md) | **Start here.** Cross-cutting platform work, core daemon items, governance, 12-month timeline. | Releases 1.36.1–1.37.3 recorded; 1.37.4 / 1.38 / 1.39 plan and working method added; D5 done (1.36.1); the month-by-month timeline is no longer a schedule. |
| [unit-php.md](unit-php.md) | PHP module state and roadmap — ZTS worker pool, persistent worker, version support. | TrueAsync removed (1.37.0); PHP 8.7 build (1.37.2), PHP 8.6 NTS/ZTS images (1.37.3), two PHP features on `master` for 1.38; P1–P11 not started. |
| [unit-python.md](unit-python.md) | Python module — free-threaded builds, subinterpreters (PEP 684/734), ASGI/WSGI, venv, preload. | 1.37.x fixes and Python 3.15 images; support range 3.12–3.15; P1–P13 not started. |
| [unit-ruby.md](unit-ruby.md) | Ruby module — Ractors, Fiber scheduler, YJIT, Bundler, Rack 3. | P1 (threads) dropped — `threads` already exists; Ruby 3.3/3.4/4.0 supported; multiarch probe still open. |
| [unit-cron.md](unit-cron.md) | Scheduler/cron primitive for drush, Celery, Sidekiq, rake, artisan, manage.py. | Not started; not in the 1.37.4–1.39 plan. |
| [unit-arm32.md](unit-arm32.md) | 32-bit ARM (armv7/armhf) SIGBUS / alignment investigation and fix plan. | 32-bit fixes in 1.36.1/1.37.1, `-m32` and pahole layout CI jobs; armv7 SIGBUS fix (unverified). |
| [unit-maintainer.md](unit-maintainer.md) | Maintainer-facing synthesis of the roadmap — priorities, sequencing rules, near-term backlog, and governance guidance. | First-wave items dated (D5 done, graceful P1–P4 done, TLS backends removed); priorities now follow the release plan. |
| [maintainer-from-telegram.md](maintainer-from-telegram.md) | Ideas confirmed from the maintainer's Telegram voice transcripts (product direction, async PHP, WASM). | Historical record kept as is; dated note added (TrueAsync removed, WASM PRs #937/#1049). |
| [unit-todos.md](unit-todos.md) | Inventory of `TODO`/`FIXME`/`XXX`/`HACK`/`BUG` markers across the codebase, grouped by subsystem. | Re-swept against `944a356`: 29 markers gone, 1 new (audit V5); patterns A and D′ done. |
| [unit-wasm.md](unit-wasm.md) | WASM-бэкенды (Wasmtime core SAPI + WASI 0.2 component model), async body streaming, multi-runtime abstraction (Wasmer/WasmEdge), wasi-nn, WASI P3, language presets (PHP-wasm/CPython-WASI/ruby.wasm), OCI distribution. | W1 done (wasmtime 48 LTS, 48.0.10); guest outbound HTTP removed in 1.36.1; WASI 0.3 prototype #937 and outbound HTTP(S) #1049 in flight. |
| [plan-run.md](plan-run.md) | `/run` endpoint & scheduler implementation plan — control API extension, cron engine, WASM task execution, overlap policies, OTel integration, mermaid diagrams. | Not started; Gantt dates (from 2026-05) marked stale. |
| [plan-graceful-shutdown.md](plan-graceful-shutdown.md) | Graceful shutdown / graceful reload implementation plan — phased delivery of X3 (`POST /reload`), Pattern D (graceful shutdown), and Pattern D′ (write-path contract); mermaid diagrams. | P1–P4 shipped in 1.36.0; P5–P7 not on `master` and not in the 1.37.4–1.39 plan; the PHP quit hook left with TrueAsync. |
| [../TODO.md](../TODO.md) | Branch-level TODO list (PHP TrueAsync, OpenSSL 3.6, PHP 8.5). | TrueAsync items dropped; OpenSSL 3.6 checklist superseded by the 3.5.9 CI ceiling and the TLS plan; PHP 8.5 `disable_classes` partly done. |

## Scope

These are **planning documents**, not commitments. They capture the design space and a prioritization that matches the fork's stated mission (LTS maintenance, PHP 8.4/8.5, Python 3.13+, Ruby 3.x). Items move between timelines as contributors pick them up.

The hub doc includes a 12-month consolidated timeline with parallel streams for Core / Cross-cutting / PHP / Python / Ruby / Governance work. Revisit quarterly; mark items DONE / DROPPED / RESCHEDULED with dated notes.
