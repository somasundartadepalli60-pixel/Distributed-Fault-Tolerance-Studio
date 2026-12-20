# Distributed Fault Tolerance Studio

> **Standalone refactored edition:** The shared test helper is included in this project. Original test scenarios now live in tests/consolidated_cases.json and are executed by tests/test_consolidated.py; no large repeated generated Python files remain. The updated LOC_REPORT.json and TEST_REPORT.txt supersede earlier counts.
Local Python/FastAPI, SQLite, HTML/CSS/JS simulation laboratory.

## Run
`python -m pip install -r requirements.txt`

`python app.py` then open http://127.0.0.1:8000.

## Tests
`python -m unittest discover -s tests`

The engine models independent node failures, recovery and per-node reachability with a deterministic random seed. Quorum availability is measured over ticks. This is not a real network, consensus implementation or production deployment. The browser session isolates saved runs; it is not account authentication. Use locally only. Request size checks, input validation, parameterized SQL, origin checks and browser security headers are included; no independent penetration test was performed.

The benchmark suite explicitly expands a parameter matrix into 1,500 executable regression cases. These are generated tests, not 50,000 lines of unique application logic. The scenario catalog records the inputs. No artificial comment padding is included.

## Dashboard update
Includes timeline playback, CSV export, baseline comparison, outage metrics and additional presets. Open through the local server, not directly as an HTML file. Browser rendering has not been verified.

## Development checkpoint — advanced topology laboratory

This expanded version preserves the original simulator and adds an independent
advanced topology page at http://127.0.0.1:8000/topology. Use the example
configuration to inspect a three-location gateway/orders/ledger dependency chain.
Scheduled link failures isolate the east location, and recovery reconnects it.

The new modules implement finite per-round capacity, nearest/least-load/round-robin
routing, recursive dependency calls, per-service quorum checks for writes,
scheduled and probabilistic faults, retry and latency models, and incident
windows. Saved scenario revisions and completed runs use SQLite with owner-scoped
queries. Run comparison, JSON export, minimal remote location cuts and multi-seed
routing studies use the existing simulation engine. Results are deterministic
for a fixed configuration and seed. The topology model is not a production
distributed network simulator; quorum checks are abstract acknowledgements,
not durable writes or consensus. A bounded call budget prevents excessive
dependency expansion. Browser rendering was not independently verified.


## Expanded laboratories

- **Event simulation** — /eventlab: discrete-event requests, bounded priority/FIFO
  queues, worker slots, individual attempt timeouts, retry backoff, circuit
  breakers, network failures, replica autoscaling, run comparison and persisted
  experiments. Timing and availability are simulated measurements, not live telemetry.
- **Reliability** — /reliability: coherent system gates, shared failure causes,
  minimal cut sets, exact/Monte Carlo availability, component importance, rate
  sweeps and continuous-time repairable missions with planned maintenance.
  The no-failure component survival mode describes the probability that the
  graph formed by components that survive uninterrupted is operational; it is
  not the exact probability of uninterrupted system service for redundant systems.
- **Incident response** — /incidents: session-owned incident records, status
  transitions, version checks, event-run evidence, timelines, corrective actions,
  recovery metrics and postmortem review. Time measurements use local wall-clock
  time for the response workflow, not the simulation clock.
- **Capacity planning** — /planner: compare candidate worker, replica, queue
  and retry policies across load levels and seeds. Estimate resource allocation
  and hourly costs, check constraints, rank candidates and inspect service pressure.
  The cost and pressure calculations approximate resource utilization at sampled
  intervals; they are not a cloud billing quote or live production measurement.

All four laboratories use the existing local server and the event planner reuses
the event simulator rather than forking the implementation. The app is a
local educational simulator, not a production service. SQLite evidence and
run ownership use the original session-cookie design. No authentication account
system or multi-user deployment security is claimed.

## Measurement and verification

The source count is the physical line count of Python, HTML, CSS and JavaScript
application files, including ordinary indentation, spacing and useful comments.
Tests, scenario catalogs, documentation and generated data are excluded.
LOC_REPORT.json also reports a normalized nonblank/non-comment-prefix count and
the method for exact six-line duplication checks. This check is not semantic
clone detection. No source files were enlarged with generated filler.

The original 1,513 tests and 16 new tests pass (1,529 total). Python compilation
and JavaScript syntax checks pass. HTTP tests verify additional routes, resource
isolation, lifecycle validation and simulation API execution. Visual browser
rendering, load testing and an external security audit remain unverified.
