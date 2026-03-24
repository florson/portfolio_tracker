# Portfolio Tracker MVP

A local-first, single-user portfolio tracking web app for manually entered stock and ETF transactions.

## Goals
This application is meant to help the user:
- record buy and sell transactions
- track deposits and withdrawals
- compute portfolio state and performance
- visualize portfolio history and allocation
- preserve historical data safely
- run locally today and remain deployable later

## MVP scope
Included in MVP:
- manual trade entry
- manual cash flow entry
- stock and ETF support
- multi-currency support
- fees/commissions
- FIFO cost basis
- realized and unrealized P/L
- market data refresh from a free provider
- manual price override
- historical portfolio snapshots
- terminal-style dashboard
- responsive UI

Explicitly out of scope for MVP:
- authentication
- multiple users
- dividends
- tax reporting
- broker integrations
- live real-time market feeds
- advanced analytics beyond core portfolio tracking

## Planned stack
- FastAPI
- Jinja2
- HTMX
- Tailwind CSS
- SQLAlchemy 2.0
- Alembic
- SQLite

## High-level architecture
The app should be organized into:
- web layer for routes, templates, forms
- domain/services layer for calculations and portfolio logic
- persistence layer for models and database access
- integrations layer for market data providers
- scheduled/manual snapshot generation logic

## Core domain concepts
### Trades
Manual buy/sell transactions with:
- trade date
- instrument symbol
- optional instrument name
- BUY/SELL operation
- quantity
- unit price
- commission
- currency
- optional note

### Cash flows
Manual deposits and withdrawals with:
- date
- type
- amount
- currency
- optional note

### Instruments
Track stocks and ETFs across global markets.

### Prices
Latest market prices should come from a free provider.
Manual overrides should be possible when market data is unavailable or inaccurate.

### Portfolio snapshots
Store historical portfolio state over time for charting and trend analysis.

## Performance model
The app should compute:
- current positions
- FIFO cost basis
- realized P/L
- unrealized P/L
- cash balance
- market value
- total equity

## UI direction
The interface should feel like a terminal-inspired dashboard:
- dark theme
- dashboard blocks/cards
- tables first
- charts where useful
- minimal decorative graphics
- mobile-friendly layout

## Suggested project phases
1. Initial scaffold
2. Database models and migrations
3. Trade and cash flow CRUD
4. FIFO calculation engine
5. Market data integration
6. Price override logic
7. Snapshot generation
8. Dashboard views and charts
9. Responsive polish
10. Tests and cleanup

## Local development
To be filled in once scaffold is generated.

Expected final local workflow should include:
- environment setup
- dependency installation
- database migration
- app start
- test command

## Future enhancements
Potential future features:
- dividend tracking
- CSV import/export
- multiple portfolios
- broker-specific importers
- benchmark comparison
- PostgreSQL deployment
- background jobs
- user authentication if ever needed