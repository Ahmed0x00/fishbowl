# Fishbowl Project

A single consolidated project directory for the Fishbowl API work: data, docs, runner, tests, temp extracts, and run outputs.

## What it does
- loads auth/session data from `data/credentials.json`
- loads resources from `data/resources.json` if present, otherwise `data/resources_data.json`
- supports dry-run mode by default
- can run a first MVP set of Fishbowl scenarios and save JSONL output

## Implemented MVP scenario IDs
- `JOIN-001`
- `JOIN-002`
- `JOIN-003`
- `JOIN-004`
- `MOD-001`
- `MOD-002`
- `SEARCH-001`
- `SEARCH-002`
- `SHARE-001`
- `SHARE-002`
- `LINK-001`
- `ROOM-001`
- `ROOM-002`
- `USER-001`
- `USER-002`

Some are fully wired to live request scaffolding, and some are intentionally scaffolded until corresponding resource IDs exist, such as room IDs, report IDs, or join codes.

## Usage

Dry run all scenarios:

```bash
cd fishbowl-project/runner && python -m fishbowl_runner
```

Dry run selected scenarios:

```bash
cd fishbowl-project/runner && python -m fishbowl_runner --scenario JOIN-001 --scenario SEARCH-001
```

Live run selected scenarios:

```bash
cd fishbowl-project/runner && python -m fishbowl_runner --live --scenario JOIN-001 --scenario SHARE-001
```

Custom output directory:

```bash
cd fishbowl-project/runner && python -m fishbowl_runner --out-dir ../runs
```

## Output
Each run writes a JSONL file under `runner/runs/` by default unless you pass `--out-dir ../runs`.
Each line contains:
- scenario id
- title/category
- actor names
- per-step results
- bug signal flag
- needs review flag
- notes

## Notes
- Dry-run is the default so you can inspect generated requests safely first.
- The client uses the `session-key` header model from `data/credentials.json`.
- The current resources file in this project is `data/resources_data.json`, which the runner auto-detects.
- A few scenario families are scaffold-only right now because the workspace data does not yet expose `roomId`, `reportId`, or a join code.

## Next sensible improvements
- add response diffing across duplicate routes
- add state-verification follow-up reads
- add multipart/form-data proper support
- add richer resource mapping for bowls, rooms, reports, and join links
- add markdown summary output in addition to JSONL
