# FreeUnit TODO Inventory

Aggregated from a codebase sweep across `src/`, `auto/`, `test/`, `tools/`, `.github/`, `fuzzing/`, `docs/` — matching `TODO`, `FIXME`, `XXX`, `HACK`, `BUG` (word-bounded), plus `todo!()` / `unimplemented!()` in Rust.

**Re-swept 2026-12-15** against `freeunitorg/freeunit` master `944a356` (2026-12-13), same patterns. Line numbers below are from the earlier sweep; markers that are gone are struck through with the release that removed them. Summary:

- **Gone (29):** the router `get_mmap_handler`/app-response BUG markers, the `nxt_port_socket.c` buffer-alloc and error-handler TODOs, the SIGTERM/SIGQUIT stubs in `nxt_main_process.c`, `nxt_event_engine.c` timer free, `nxt_lib.c` stop-engines, `nxt_unit.c` alert-level TODO (graceful-shutdown P1–P4 and the D′ contract, 1.36.0); all GnuTLS/CyaSSL/PolarSSL markers (files removed, 1.37.0); all PHP TrueAsync test markers (TrueAsync removed, 1.37.0); the WebSocket RPC-error TODO (now closes the WebSocket, 1.37.0); the negative-`amt` WASM TODO; `unitctl` `instances.rs`.
- **Still present (line numbers shifted):** router (5), `nxt_h1proto.c`, `nxt_http_request.c` (2), `nxt_http_parse.c`, `nxt_port.c` (2), `nxt_main_process.c` "check b size", `nxt_port_memory.c` (2), `nxt_conn.c`, `nxt_conn_write.c` (#1125 sendfile workaround — see #924 below), `nxt_kqueue_engine.c`, `nxt_listen_socket.c` (2), `nxt_conf.h`, `nxt_openssl.c` verify callback/depth, `nxt_main.h`, `nxt_runtime.c`, `nxt_spinlock.c`, `nxt_work_queue.h`, Node.js (3), Java (9, incl. the `WsRemoteEndpointImplBase` "BUG" string), WASM component (5), Ruby multiarch libdir, `unitctl` OpenAPI template.
- **New:** `src/nxt_port.c:359` — **SECURITY** — `TODO(audit-V5-medium)`: sender-type ACL for privileged port messages (the one deferred audit vector, see `unit-roadmap.md`).
- **Related open work, 2026-12-15:** `nxt_conn_write.c` sendfile workaround → **#924** (write-limit fix in 1.37.4, `SSL_sendfile` with kTLS in 1.38); `nxt_router.c` "cancel message and return if cancelled" → request cancellation **#995/#996** (1.39); `nxt_router.c` engine/port cleanups → router split `nxt_router_{conf,app,ipc}.c` (**#1059** track 4 phase 2, 1.39).

**Previous sweep:** against upstream master `7c9c5d96` (includes issue #28 CLOSE-WAIT fix, Go 1.26 / Node 24 docker variants, WASMTIME 43.0.1 bump). No new source-level TODOs introduced between `142560e0..7c9c5d96`; only line-number shifts in `nxt_h1proto.c`. `nxt_conn_accept.c` is clean after the #28 fix.

**Issue #28 follow-up (PR #54, `freeunitorg/freeunit#54`).** The accept-side CLOSE-WAIT fix landed upstream; the *write-side* counterpart — TLS `SSL_write` busy-loop on peer-initiated half-close — is fixed in `nxt_openssl_conn_test_error()` by treating `SSL_ERROR_SYSCALL`/`SSL_ERROR_ZERO_RETURN` on the write path as fatal write errors instead of graceful EOF. This is the model contract for the broader graceful-shutdown work (Pattern D) and a hard prerequisite for the drain phase of X3 (graceful reload).

Format: `path:line — <classification> — <comment, summarized>`

Classifications: **BUG** (known defect), **PERF** (perf issue), **FEATURE** (missing functionality), **CLEANUP** (refactor/tech debt), **PORTABILITY** (OS/arch), **VERSION** (version-guard compat), **SECURITY**, **CI**, **UNKNOWN** (unclear intent).

Counts at a glance: ~60 source TODOs in core daemon, ~5 in PHP tests, 0 in Python source, ~10 across Java/Node, ~7 in WASM component, 1 big one in Ruby build. Core daemon and Java are the heaviest debt carriers.

---

## Core daemon

### Router / HTTP

- `src/nxt_router.c:748` — FEATURE — find-and-add missing for port waiters in port_hash
- `src/nxt_router.c:1396` — CLEANUP — new engines and threads initialization
- `src/nxt_router.c:4072` — CLEANUP — remove `engine->port` field
- `src/nxt_router.c:4109` — FEATURE — notify all apps when engine changes
- `src/nxt_router.c:4496` — FEATURE — cancel message and return if cancelled
- ~~`src/nxt_router.c:5898` — **BUG** — `get_mmap_handler`: app == NULL reply-port handling incomplete~~ — ✅ gone on master (removing release unverified)
- ~~`src/nxt_router.c:5914` — **BUG** — app response handling incomplete~~ — ✅ gone on master (removing release unverified)
- `src/nxt_h1proto.c:2298` — CLEANUP — queues should go via client proto interface
- `src/nxt_http_request.c:650` — FEATURE — need application flag to get local address (`SERVER_ADDR`)
- `src/nxt_http_request.c:701` — CLEANUP — `Server` / `Date` / `Content-Length` processing should move to filter
- `src/nxt_http_parse.c:505` — UNKNOWN — absolute path or `*` parsing incomplete
- ~~`src/nxt_http_websocket.c:106` — CLEANUP — handle websocket RPC error~~ — ✅ resolved in 1.37.0: the WebSocket is closed when a frame cannot reach the app

### Process / IPC

- `src/nxt_port.c:201` — CLEANUP — join with `process_ready`, move to `nxt_main_process.c`
- ~~`src/nxt_port.c:270` — CLEANUP — check buffer size and simplify~~ — ✅ gone from `nxt_port.c` (the same comment remains in `nxt_main_process.c`)
- `src/nxt_port.c:308` — CLEANUP — move to `nxt_main_process.c`
- ~~`src/nxt_port_socket.c:749` — PERF — disable event for some time on buffer alloc failure~~ — ✅ gone on master (likely #96 in 1.36.0, unverified)
- ~~`src/nxt_port_socket.c:892` — PERF — disable event for some time on buffer alloc failure~~ — ✅ gone on master (likely #96 in 1.36.0, unverified)
- ~~`src/nxt_port_socket.c:1345` — UNKNOWN — port error handler incomplete~~ — ✅ replaced by an explanatory comment
- ~~`src/nxt_main_process.c:841` — CLEANUP — fast exit optimization needed~~ — ✅ gone (graceful-shutdown P1, 1.36.0)
- ~~`src/nxt_main_process.c:855` — CLEANUP — graceful exit implementation needed~~ — ✅ gone (graceful-shutdown P1, 1.36.0)
- `src/nxt_main_process.c:1137` — CLEANUP — check buffer size and simplify
- `src/nxt_port_memory.c:503` — FEATURE — introduce `port_mmap` limit and release wait
- `src/nxt_port_memory.c:744` — CLEANUP — clear buffer / error path incomplete

### Event engine / I/O

- `src/nxt_conn.c:180` — CLEANUP — adjust non-freeable block end in conn mem_pool
- `src/nxt_conn_write.c:176` — **BUG** — temporary fix for issue #1125 (HTTP sendfile)
- ~~`src/nxt_event_engine.c:459` — CLEANUP — free timers on engine shutdown~~ — ✅ gone (graceful-shutdown P4, 1.36.0)
- `src/nxt_kqueue_engine.c:439` — UNKNOWN — pending event handling in kqueue `close_file`
- `src/nxt_listen_socket.c:75` — UNKNOWN — why is `IPV6_V6ONLY` error ignored
- `src/nxt_listen_socket.c:84` — UNKNOWN — why is `SO_SNDBUF` error ignored (disabled code)

### Controller / Config

- `src/nxt_conf.h:131` — CLEANUP — reimplement and reorder functions

### libunit / App interface

- ~~`src/nxt_unit.c:6015` — **BUG** — should be `alert` level after router graceful shutdown is implemented~~ — ✅ gone on master

### TLS

- `src/nxt_openssl.c:393` — CLEANUP — verify callback implementation needed
- `src/nxt_openssl.c:396` — CLEANUP — verify depth implementation needed
- `src/nxt_openssl.c` — **CONTRACT** (PR #54, issue #28) — `nxt_openssl_conn_test_error()` write path: `SSL_ERROR_SYSCALL` (errno==0, lib_err==0) and `SSL_ERROR_ZERO_RETURN` are fatal write errors, not graceful EOF. Mirror this contract in any new write paths added by D2 (HTTP/2) and D3 (body streaming) so a peer-initiated half-close cannot pin a router worker at 100% CPU.
- ~~`src/nxt_gnutls.c:98` — CLEANUP — `gnutls_global_deinit` missing~~ — ✅ file removed in 1.37.0
- ~~`src/nxt_gnutls.c:155` — CLEANUP — mem_pool cleanup for credentials and priorities~~ — ✅ file removed in 1.37.0
- ~~`src/nxt_cyassl.c:86` — CLEANUP — `CyaSSL_Cleanup()` missing~~ — ✅ file removed in 1.37.0
- ~~`src/nxt_cyassl.c:159` — CLEANUP — CA certificate handling incomplete~~ — ✅ file removed in 1.37.0
- ~~`src/nxt_polarssl.c:43` — CLEANUP — mem_pool allocation needed~~ — ✅ file removed in 1.37.0
- ~~`src/nxt_polarssl.c:81` — CLEANUP — ciphers configuration missing~~ — ✅ file removed in 1.37.0
- ~~`src/nxt_polarssl.c:83` — CLEANUP — CA certificate handling missing~~ — ✅ file removed in 1.37.0

### Misc core

- ~~`src/nxt_lib.c:149` — CLEANUP — stop engines on shutdown~~ — ✅ gone (graceful-shutdown P4, 1.36.0)
- `src/nxt_main.h:77` — CLEANUP — remove unused forward declarations
- `src/nxt_runtime.c:288` — CLEANUP — add logging for engine service lookup failure
- `src/nxt_spinlock.c:53` — PERF — spinlock count should be 10 on virtualized systems
- `src/nxt_work_queue.h:19` — FEATURE — exception_handler, prev/next task, subtasks support

---

## PHP module

### Source / Tests

_2026-12-15: all eight markers below are gone — the TrueAsync code path, its
fixtures and `test/test_php_trueasync.py` were removed in 1.37.0._

- `test/php/async_slow/entrypoint.php:17` — FEATURE — Replace `\Async\sleep()` with correct TrueAsync API once stable
- `test/php/async_mirror/entrypoint.php:10` — FEATURE — Adjust `\Unit\Request` API surface once `nxt_php_extension.c` is implemented
- `test/php/async_shutdown/entrypoint.php:13` — FEATURE — Replace `\Unit\Server::setHandler()` with actual API once `nxt_php_extension.c` is implemented
- `test/test_php_trueasync.py:13` — FEATURE — TDD tests written; items #1, #2 in `TODO.md` pending
- `test/test_php_trueasync.py:94` — FEATURE — `async`/`entrypoint` fields missing from `nxt_php_app_conf_t` (TODO.md #1)
- `test/test_php_trueasync.py:136` — FEATURE — PHP async config fields missing from `nxt_php_app_conf_t` (TODO.md #1)
- `test/test_php_trueasync.py:480` — FEATURE — TrueAsync scheduler may cancel vs complete coroutines (TODO.md #4)
- `test/test_php_trueasync.py:547` — FEATURE — `ZEND_ASYNC_SHUTDOWN()` may cancel in-flight coroutines (TODO.md #4)

### Version-guard hotspots (PHP)

Removable once minimum PHP version is bumped to the listed threshold:

- `src/nxt_php_sapi.c:77` — `< 70200` — `zif_handler` typedef shim
- `src/nxt_php_sapi.c:106` — `< 80500` — `nxt_php_disable()` unnecessary on 8.5+
- `src/nxt_php_sapi.c:129` — `< 70400` — `nxt_zend_stream_init_fp()` wrapper
- `src/nxt_php_sapi.c:173` — `< 70200` — `ZEND_BEGIN_ARG_WITH_RETURN_TYPE_INFO_EX` signature change
- `src/nxt_php_sapi.c:401` — `< 70400 && ZTS` — `tsrm_ls` static TSRM variable
- `src/nxt_php_sapi.c:1125` — `< 80500` — `disable_functions` handling
- `src/nxt_php_sapi.c:1234` — `< 80500` — `disable_classes` handling
- `src/nxt_php_sapi.c:1553` — `< 70400` — `nxt_zend_stream_init_fp()` call
- `src/nxt_php_sapi.c:1572,1663,1676` — `< 50600` — `read_post` SAPI field save/restore dance
- `src/nxt_php_sapi.c:1695` — `< 80200` — `php_module_startup()` signature
- `auto/modules/php:152` — `< 80200` — `php_module_startup()` pre-PHP-8.2 arg

**Quick win:** dropping support for PHP < 7.4 (already EOL) eliminates ~9 of these branches.

---

## Python module

No `TODO/FIXME/XXX/HACK/BUG` comments found in `src/python/**`, its build script, or tests. The Python module is remarkably clean.

### Version-guard hotspots (Python)

- `src/python/nxt_python.c:74` — `≥ 3.8` — `PyConfig` API
- `src/python/nxt_python.c:129` — Py3 fallback for init config
- `src/python/nxt_python.c:235` — `< 3.7` — `PyEval_InitThreads()` (removed in 3.7+)
- `src/python/nxt_python_asgi.c:247` — `< 3.7` — `get_event_loop` vs `get_running_loop`
- `src/python/nxt_python_asgi.c:289` — `< 3.7` — asyncio event loop fallback
- `src/python/nxt_python_asgi_lifespan.c:59` — `≥ 3.7` — `PyMemberDef` initializer syntax
- `src/python/nxt_python_wsgi.c:824` — Py3 — `PyUnicode` vs `PyString`
- `src/python/nxt_python.h:17` — Py3 only
- `src/python/nxt_python.h:36` — `≥ 3.5` — ASGI gate

**Quick win:** dropping Python 3.6 support (EOL 2021) removes most of these guards.

### ASGI/WSGI protocol gaps

- `src/python/nxt_python_asgi.c:1571` — build-stub returns `"ASGI not implemented"` when `NXT_HAVE_ASGI` is undefined.

---

## Ruby module

### Build

- `auto/modules/ruby:75–79` — **PORTABILITY / BUG** — Debian/Ubuntu multiarch: `RbConfig["libdir"]` returns `/usr/lib` but the actual `libruby-X.Y.so` lives in `/usr/lib/<triplet>/`. The two-pass check misses it. Proper fix: probe `dpkg-architecture -q DEB_HOST_MULTIARCH`. *(Also referenced from `.github/workflows/clang-ast.yaml:40`.)*

Source files are free of TODO markers.

---

## Node.js module

- `src/nodejs/unit-http/websocket_request.js:251` — FEATURE — handle extensions
- `src/nodejs/unit-http/websocket_request.js:417` — FEATURE — handle negotiated extensions
- `src/nodejs/unit-http/unit.cpp:964` — UNKNOWN — will work only for utf8 content-type

---

## Java module

- `src/java/nxt_jni_Request.c:374` — UNKNOWN — throw `NumberFormatException.forInputString(value)`
- `src/java/nginx/unit/Request.java:402` — UNKNOWN — bare `TODO`
- `src/java/nginx/unit/Response.java:703` — UNKNOWN — `TODO throw`
- `src/java/nginx/unit/Response.java:712` — UNKNOWN — `TODO throw`
- `src/java/nginx/unit/Context.java:2221` — UNKNOWN — process other cases, throw `IllegalArgumentException`
- `src/java/nginx/unit/Context.java:2307` — UNKNOWN — process other cases, throw `IllegalArgumentException`
- `src/java/nginx/unit/websocket/WsRemoteEndpointImplBase.java:1184` — **BUG** — code should never be called
- `src/java/nginx/unit/websocket/pojo/PojoMessageHandlerBase.java:53` — FEATURE — method should already be accessible here
- `src/java/nginx/unit/websocket/WsFrameBase.java:972` — PERF — masking should move to this method

---

## WebAssembly (wasm-wasi-component)

- `src/wasm-wasi-component/src/lib.rs:65` — UNKNOWN — should this get used?
- `src/wasm-wasi-component/src/lib.rs:382` — FEATURE — convert body into a Stream to become async
- `src/wasm-wasi-component/src/lib.rs:389` — FEATURE — can this perform a partial read?
- `src/wasm-wasi-component/src/lib.rs:390` — FEATURE — how to make this async at the nxt level?
- `src/wasm-wasi-component/src/lib.rs:439` — UNKNOWN — what to do with trailers?
- `src/wasm-wasi-component/src/lib.rs:450` — UNKNOWN — is this actually safe?
- ~~`src/wasm-wasi-component/src/lib.rs:523` — UNKNOWN — handle failure when `amt` is negative~~ — ✅ gone: a negative read count is now checked

---

## Tools (unitctl — Rust)

- ~~`tools/unitctl/unitctl/src/cmd/instances.rs:114` — UNKNOWN — abstract socket case ruled out previously~~ — ✅ gone on master
- `tools/unitctl/unit-openapi/openapi-templates/request.rs:55` — FEATURE — multiple body params possible technically, not supported

---

## CI / Build

- `.github/workflows/clang-ast.yaml:40` (now `analysis-clang-ast.yml:61`, still open) — PORTABILITY — reminder to fix `auto/modules/ruby` multiarch libdir probe

---

## Empty zones

These areas have **zero TODO markers** — either mature, or (more likely) under-annotated:

- Perl module (`src/perl/`)
- Go module (`go/`, `src/nxt_go*`)
- OpenTelemetry (`src/otel/`, `src/nxt_otel*`)
- Test infrastructure (`test/conftest.py`, `test/unit/**`)
- Packaging (`pkg/**`)
- Docs (`docs/**`)
- Fuzzing (`fuzzing/**`)

Absence of TODOs ≠ absence of debt; Perl/Go/OTel modules deserve a separate audit pass.

---

## Patterns worth acting on as groups

### Pattern A — TLS backends rotting — ✅ DONE in 1.37.0 (Option 1: backends deleted)
`nxt_gnutls.c`, `nxt_cyassl.c`, `nxt_polarssl.c` each have multiple `CLEANUP` TODOs for missing deinit, credential cleanup, CA handling. Reality: OpenSSL is the only backend anyone uses. Two options:

- **Option 1 (recommended):** delete the alternative TLS backends entirely — reduces surface area, kills 9 TODOs in one PR.
- **Option 2:** mark them `EXPERIMENTAL` in docs and refuse to build by default.

### Pattern B — "move to filter" deferrals
`nxt_http_request.c:701` and `nxt_h1proto.c:2294` both defer work to an unimplemented filter layer. This is a ghost of an abandoned refactor. Decide: finish the filter or remove the TODOs.

### Pattern C — Version-guard debt
PHP has ~12 version guards; Python has ~9. Both modules support officially-EOL language versions (PHP < 7.4 from 2019, Python 3.6 from 2021). A single "raise minimum supported version" PR per language would remove 15+ branches and simplify ongoing maintenance materially.

### Pattern D — Graceful shutdown — mostly done (P1–P4 in 1.36.0; P5 drain open)
`nxt_lib.c:149`, `nxt_main_process.c:841,855`, `nxt_event_engine.c:459`, `nxt_unit.c:6015` all reference an unimplemented graceful-shutdown path. This blocks `unit-roadmap.md` X3 (graceful reload) from being done correctly. Landing router graceful shutdown first removes 5 TODOs and unblocks the reload work.

**Reference contract (already merged):** PR #54 / issue #28 hardened the TLS write path so that a peer-initiated half-close (`SSL_ERROR_SYSCALL` with errno==0, or `SSL_ERROR_ZERO_RETURN` while writing) returns `NXT_ERROR` instead of falling through to "graceful EOF". Use this as the canonical shape for the rest of Pattern D — every server-initiated drain decision needs the same "is this connection writable?" answer the TLS code now returns.

**Implementation plan:** see [plan-graceful-shutdown.md](plan-graceful-shutdown.md). Phases P1 (signal split), P2 (listener drain), P4 (engine teardown), and P5 (connection drain with timeout escalation) close every TODO listed above; P6 (the X3 reload endpoint) consumes them.

### Pattern D′ — Silent fall-through on write paths — ✅ DONE in 1.36.0 (#96, #97)
Adjacent to Pattern D: `src/nxt_router.c:5898,5914` (`get_mmap_handler` and app response handler return success on incomplete state), `src/nxt_port_socket.c:749,892` (PERF — should disable event on buffer alloc failure rather than re-arming), `src/nxt_port_socket.c:1345` (port error handler incomplete). Same family of bug as the original issue #28 spin: a non-success condition is reported as success and the event loop re-arms forever. PR #54's fix in `nxt_openssl.c` is the simplest example of the correct pattern; these sites should be audited together.

**Implementation plan:** see [plan-graceful-shutdown.md](plan-graceful-shutdown.md) phase P3 — generalises the PR #54 contract to all five sites above, mirrored against `nxt_openssl_conn_test_error()` at `src/nxt_openssl.c:1592-1616`.

### Pattern E — Java WebSocket TODOs
Cluster of UNKNOWN/FEATURE/PERF in `src/java/**/websocket/` suggests the Java WebSocket implementation was ported from an external source (Tomcat-flavored WsRemoteEndpointImplBase names are telling) and not fully adapted. Needs an owner review.

### Pattern F — WASM component async gaps
`src/wasm-wasi-component/src/lib.rs` has 3 TODOs explicitly asking "how to make this async at the nxt level?" — all stem from the libunit body-streaming API being sync. Fixing this is effectively `unit-roadmap.md` D3 (body streaming) for the WASM component.

---

## Integration with `unit-roadmap.md`

| Pattern | Roadmap item |
|---|---|
| A. TLS backend cleanup | D4 (TLS modernization) |
| B. HTTP filter chain | D3 (body streaming) + D2 (HTTP/2 requires filter design) |
| C. Version-guard debt | G1 (support matrix publishing forces a decision) |
| D. Graceful shutdown | X3 (graceful reload) — **prerequisite**; TLS write contract from PR #54 is the reference shape |
| D′. Silent fall-through on writes | D2 (HTTP/2), D3 (body streaming) — apply the PR #54 contract to all new write paths |
| E. Java WebSocket | Not in roadmap; needs owner — file as separate tracking issue |
| F. WASM async | D3 (body streaming) — rev the libunit body API once, both benefit |

_2026-12-15:_ (2) and most of (3) are done; (1) is still open — the PHP and Python version guards are all still in the tree.

**First three merges to drain this list fast:** (1) drop EOL PHP/Python minors, (2) remove dead TLS backends, (3) land graceful shutdown in core (modelled on the TLS write-path contract from PR #54). Each is self-contained and each deletes debt in multiple places.

---

## Dropped / superseded

_Moved here on 2026-12-15 instead of being deleted._

- **PHP TrueAsync test markers** (`test/php/async_*`, `test/test_php_trueasync.py`)
  — the feature and its tests were removed in 1.37.0.
- **Alternative TLS backend markers** (`nxt_gnutls.c`, `nxt_cyassl.c`,
  `nxt_polarssl.c`) and Pattern A Option 2 ("mark EXPERIMENTAL") — the backends
  were removed in 1.37.0.
- **PR #54 as the only write-path reference** — the D′ contract is now
  generalised on `master` (1.36.0); `nxt_openssl.c` line references in this file
  are from the old sweep.

