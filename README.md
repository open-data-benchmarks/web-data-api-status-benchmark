# Web Data API Status & Terms Telemetry Benchmark (81 Vendors)

Open snapshot CSV and a zero-auth, zero-dependency Python 3 verification CLI tracking public status pages, HTTP health, endpoint response latency, active incidents, and public `/terms` entity disclosures across 81 web scraping, proxy, search, and social-data APIs.

## Snapshot Summary (2026-12-20 05:46 UTC)

- **Vendors probed**: 81
- **Non-operational at snapshot**: 7 (`{"operational": 74, "outage": 2, "degraded": 4, "unreachable": 1}`)
- **Active incident entries**: 14
- **Terms/Compliance sample (23 audited)**: 17 returned `HTTP 200`, 6 returned `404` on `/terms`; 13/23 disclosed a public legal entity.

## Quick Verification (No API Key or Signup)

Requires Python 3.9+ (stdlib only):

```bash
python3 probe_vendor_status_csv.py --csv vendor_benchmark_81.csv --limit 20
python3 probe_vendor_status_csv.py --csv vendor_benchmark_81.csv --limit 10 --check-terms --json
```

## CSV Schema (`vendor_benchmark_81.csv`)

Columns: `vendor_key, vendor_name, domain, category, state, http_status, latency_ms, feed_type, incidents_logged, active_incident_count, latest_incident_title, latest_incident_created_at, tracked_price_points, community_error_signals_7d, terms_http_status, public_entity_disclosed, status_url`

## Methodology & Known Limitations

- **Status feeds vary**: vendors expose JSON APIs (Statuspage, BetterStack, Instatus) or plain HTML network status pages (`feed_type` column). A vendor returning `HTTP 200` on its status page may still have active partial outages or billing bugs inside `recent_incidents`.
- **`/terms` path probe**: `--check-terms` checks `https://<domain>/terms` directly; several vendors host legal terms under `/terms-of-service` or `/legal/terms`, which is why the CSV separates `terms_http_status` from full entity audits.
- **No black-box scoring**: raw telemetry rows are preserved unedited so teams can run their own SLA thresholds and verify endpoints locally.
