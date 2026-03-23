# Initial Scaffold

## Assumptions

- `AGENTS.md` and `README.md` are authoritative but currently empty, so the scaffold avoids changing either file.
- SQLite is the default local database for the MVP, but the data access layer uses SQLAlchemy 2.0 patterns so a later PostgreSQL switch stays mostly configuration and migration work.
- The frontend stays server-rendered with Jinja2, HTMX, Tailwind via CDN, and Chart.js via CDN to keep the first step lightweight.

## Proposed Architecture

- `app/main.py`: FastAPI entrypoint and top-level wiring.
- `app/core`: configuration and future shared concerns.
- `app/db`: SQLAlchemy base and session management.
- `app/models`: persistence layer models only.
- `app/services`: business logic boundaries, including portfolio calculations and market data integration.
- `app/web`: server-rendered routes and HTML responses.
- `app/templates` and `app/static`: UI layer.
- `alembic`: migration setup.
- `docs`: implementation notes until `README.md` is intentionally expanded.

## Proposed Folder Structure

```text
app/
  core/
  db/
  models/
  services/
  static/
    css/
    js/
  templates/
  web/
alembic/
  versions/
docs/
```

## Initial Data Model

### `instruments`

- `id`
- `symbol`
- `name` nullable
- `asset_type` enum: `STOCK`, `ETF`
- `default_currency`
- `note` nullable
- timestamps

### `trades`

- `id`
- `instrument_id`
- `trade_date`
- `operation` enum: `BUY`, `SELL`
- `quantity`
- `unit_price`
- `fee`
- `trade_currency`
- `note` nullable
- timestamps

### `cash_flows`

- `id`
- `flow_date`
- `flow_type` enum: `DEPOSIT`, `WITHDRAWAL`
- `amount`
- `currency`
- `note` nullable
- timestamps

### `price_snapshots`

- `id`
- `instrument_id`
- `price_date`
- `price`
- `currency`
- `source` enum: `MARKET`, `MANUAL`
- `provider` nullable
- `captured_at`
- timestamps

### `portfolio_snapshots`

- `id`
- `snapshot_at`
- `base_currency`
- `total_market_value`
- `total_cash`
- `total_equity`
- `realized_pl`
- `unrealized_pl`

### `snapshot_positions`

- `id`
- `snapshot_id`
- `instrument_id`
- `quantity`
- `market_value`
- `allocation_pct`
- `unrealized_pl`

## MVP Implementation Phases

1. Bootstrap
   - App scaffold, config, database wiring, migrations, shell UI skeleton.
2. Trade and cash entry
   - CRUD flows, form validation, instrument management, invalid sell prevention.
3. Portfolio engine
   - FIFO lot accounting, realized/unrealized P/L, cash balances, dashboard KPIs.
4. Market data and overrides
   - Provider abstraction, quote refresh flow, manual price entry fallback.
5. Snapshots and charts
   - Snapshot generation service, history chart, allocation chart, activity timeline.
6. Hardening
   - Tests for portfolio calculations, migration polish, deployment notes, README expansion.

## Market Data Direction

- Start with a swappable `MarketDataProvider` interface.
- Practical MVP candidates to evaluate in the next slice: Stooq, Alpha Vantage free tier, or Yahoo-backed wrappers.
- The first real provider should prioritize broad stock and ETF coverage, simple daily prices, and low operational friction over real-time features.
