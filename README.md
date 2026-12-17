# Distributed Fault Tolerance Studio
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
