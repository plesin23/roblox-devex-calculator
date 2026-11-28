# Roblox Intelligence

A unified personal workspace for Roblox market research and game-business operations.

## Live app

https://plesin23.github.io/roblox-devex-calculator/intelligence/

## Modules

- **Overview** — summary counts, recent records and shortcuts.
- **Market Intelligence** — embeds the existing market dashboard at `/market-intelligence/`.
- **Game Research** — competitor library with genre, creator, audience metrics, core loop and research notes.
- **Game Ideas** — idea backlog with demand, competition, retention, monetization and difficulty scoring.
- **Monetization Research** — observed Game Passes, Developer Products, prices and benefits.
- **Development Pipeline** — project stages and task list.
- **Game Analytics** — manual snapshots for the user's own published games.
- **DevEx & Finance** — embeds the existing DevEx calculator and provides an income/expense ledger.

## Storage and privacy

Version 1 stores user-entered records in the current browser's Local Storage. Data is not synchronized across devices or browsers. Use **Export data** to download a JSON backup. Clearing browser data may erase the local records. No account or cloud database is configured.

## Data quality

- Market Intelligence continues to read its separate scheduled JSON snapshot.
- The DevEx Calculator continues to use its existing rate-verification workflow.
- Research and monetization observations are manually entered; public competitor pages do not reveal actual sales.
- Own-game analytics are manual in this version. A future server-side integration can use Roblox Analytics APIs. Never put Roblox API keys in client-side code.

## Architecture

Static frontend on GitHub Pages. Existing market and DevEx tools are embedded rather than rewritten. Workspace records are stored locally in the browser. A later version can move the record model to a hosted PostgreSQL database (for example Supabase) to support synchronization and server-side integrations.
