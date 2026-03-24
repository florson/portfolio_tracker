# AGENTS.md

## Project overview
This repository contains a single-user MVP portfolio tracker web application.

The app is:
- local-first
- no-auth
- personal-use only for now
- designed to be deployable later
- intentionally simple and lightweight
- built to be extendable without unnecessary complexity

## Product goals
The application should:
- store manually entered stock and ETF transactions
- track deposits and withdrawals
- calculate portfolio state and performance
- fetch latest market prices from a free provider
- support manual price overrides
- store historical snapshots
- visualize performance and portfolio composition in a terminal-style dashboard

## Tech stack
- Python
- FastAPI
- Jinja2
- HTMX
- Tailwind CSS
- SQLAlchemy 2.0
- Alembic
- SQLite for MVP

## Architecture rules
- Keep business logic out of routes and templates
- Put calculations into dedicated service modules
- Keep data-access logic separated from business logic
- Use clear module boundaries
- Favor readability over abstraction
- Avoid premature generic frameworks inside the app
- Design SQLite usage so migration to PostgreSQL later is easy

## Business rules
- Supported instruments in MVP: stocks and ETFs
- Manual transaction entry only
- Multi-currency support is required
- Fees/commissions are required
- Dividends are out of scope for MVP
- FIFO is the required cost basis method
- Cash deposits and withdrawals must be tracked separately
- Manual market price overrides must be supported
- Historical portfolio snapshots are required

## UI rules
- UI should be terminal-inspired, dark, clean, dashboard-like
- Use modular cards/blocks
- Minimize decorative graphics
- Prefer tables, KPIs, charts, small icons, and strong typography
- Must be responsive
- Desktop-first but fully usable on mobile

## Working style
Before major edits:
1. Provide a short implementation plan
2. List files to create or modify
3. State assumptions and risks

During implementation:
- Make the smallest high-confidence change
- Do not refactor unrelated files
- Do not silently change architecture
- Do not introduce unnecessary dependencies
- Preserve existing patterns unless there is a clear reason to improve them

After implementation:
- Summarize what changed
- List files added/updated
- List commands run
- Report what remains incomplete
- Report assumptions or tradeoffs

## Code style
- Use type hints where practical
- Prefer small focused functions
- Keep files reasonably sized
- Write descriptive names, not clever names
- Add comments only where they clarify domain logic
- Avoid comment noise

## Testing expectations
When adding non-trivial logic:
- add focused tests
- especially test FIFO calculations and edge cases
- validate money/quantity/date handling carefully

## Domain modeling guidance
Model at minimum:
- instruments
- trades
- cash flows
- market prices or cached quotes
- manual price overrides
- portfolio snapshots

Important distinctions:
- realized vs unrealized P/L
- positions vs transactions
- market prices vs manual overrides
- trades vs cash movements

## Definition of done for MVP
The MVP is done when:
- the app runs locally from documented setup steps
- trades and cash flows can be created, edited, and deleted
- FIFO calculations work correctly
- market prices can be refreshed from a free provider
- manual price overrides work
- historical snapshots are stored
- dashboard visualizations work
- the UI is responsive
- README is accurate and sufficient