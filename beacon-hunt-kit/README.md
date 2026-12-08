# Beacon Hunt and Mixed-File Evidence Kit

A local, read-only framework for recursively parsing directories containing JSON, JSONL, TXT, logs, JS, `.env`, PDF, RTF, YAML, XML, CSV, EXE/DLL/BIN, and other files. It hashes files, extracts bounded printable strings and indicators, summarizes JSON structure, redacts common secret values in text excerpts, and writes compact analyst-friendly outputs.

## One-click GUI

- Windows: double-click `run_windows.bat` or run `run_windows.ps1`.
- WSL: install `python3-tk` once, then run `./run_wsl.sh`.
- Windows can browse WSL files using `\\wsl$\\Ubuntu\\...`; WSL can browse Windows files using `/mnt/c/...`.
- Full setup and path examples are in [GUI_SETUP.md](GUI_SETUP.md).

## Safety model

- Never imports, evaluates, launches, or executes input files.
- `.js`, `.env`, and executable files are treated as data only.
- Does not make network connections.
- Reads at most 50 MiB per file by default.
- Does not modify input files.
- Output excerpts are redacted for common secret-bearing keys, but do not treat this as a complete secrets scrubber. Protect the output directory.
- PDF text extraction is limited to printable strings unless you add an approved offline extractor.

## Run

```bash
python3 parse_evidence.py /path/to/evidence \
  --out ./parsed-output
```

The same workflow is available from `gui_parser.py` when a folder picker and progress window are preferred.

## Syntax and placeholder review

Use the GUI's **Syntax / placeholders** button to import a script or folder. It checks Python 3, JavaScript/TypeScript, CSS/SCSS/LESS, JSON, HTML/XML, YAML, shell, SQL, and text files. It reports syntax errors, unbalanced delimiters, TODO/FIXME and other placeholders, and unfilled secret-like settings. The safe fixer only normalizes line endings, removes trailing whitespace, and adds final newlines; it writes copies to a separate folder and never changes originals. See [CODE_REVIEW.md](CODE_REVIEW.md).

To include all regular files rather than the default known extensions:

```bash
python3 parse_evidence.py /path/to/evidence --all --max-file-mb 100 --out ./parsed-output
```

Outputs:

- `files.jsonl`: one structured record per file, suitable for jq, Python, SIEM ingestion, and data lakes.
- `files.csv`: compact spreadsheet-friendly index.
- `tokens.jsonl`: separate candidate-token/PII inventory. It contains type, file, line, SHA-256, raw value, masked preview, and safe JWT metadata.
- `tokens.csv`: spreadsheet-friendly token inventory.
- `summary.json`: counts and indicator-bearing-file summary.

Token categories include JWTs, Bearer tokens, common provider-token prefixes, assigned API/access/refresh/session/auth/cookie/secret values, email addresses, and phone-like PII. JWT headers and claim names are summarized without emitting claim values. The token SHA-256 values support deduplication and cross-file correlation while the masked preview supports human triage.

Raw values are included automatically in `tokens.jsonl` and `tokens.csv` to keep personal-file recovery simple. They are not printed in the normal summary. Keep the output folder private and delete it securely after recovery.

## Quick review

```bash
jq 'select((.beacon_terms|length)>0 or (.urls|length)>0 or (.ipv4|length)>0) | {path,sha256,beacon_terms,urls,ipv4,domains}' parsed-output/files.jsonl
```

```bash
sha256sum /path/to/suspicious/file
```

## Beacon hunting

See `rules/beacon_hunting_queries.md` for SPL, KQL, ES|QL, SQL, and normalized hunting logic. See `rules/beacon_signatures.yml` for Sigma-style process/network signatures and passive Suricata examples.

The periodicity heuristic is intentionally conservative: five or more outbound connections, inter-arrival times near 240–360 seconds, low variance, and destination outside an approved egress inventory. It is a lead, not a conclusion; scheduled jobs and legitimate agents can look similar.

## Recommended normalized fields

`event_time`, `host_id`, `user`, `process_name`, `process_path`, `parent_process`, `process_hash`, `destination_ip`, `destination_hostname`, `destination_port`, `protocol`, `bytes_out`, `bytes_in`, `dns_query`, `tls_sni`, `user_agent`, `action`, `approved_egress`, `change_ticket`.

## Test

```bash
python3 -m unittest discover -s tests -v
```
