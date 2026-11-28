# Roblox Intelligence

A focused Roblox market-research workspace.

## Live app

https://plesin23.github.io/roblox-devex-calculator/intelligence/

## Modules

- **Overview** — summary of researched games and recent database records.
- **Market Intelligence** — embeds the existing market dashboard at `/market-intelligence/`.
- **Game Research** — competitor library with genre, creator, audience metrics, core loop and research notes.
- **Monetization Research** — observed Game Passes, Developer Products, prices and benefits.
- **DevEx & Finance** — embeds the existing DevEx calculator and provides an optional income/expense ledger.

The own-game idea planning, development pipeline, task management and own-game analytics sections are intentionally excluded. This app is focused on researching the Roblox market and recording observations about existing games.

## Storage and privacy

Version 1 stores user-entered records in the current browser's Local Storage. Data is not synchronized across devices or browsers. Use **Export data** to download a JSON backup. Clearing browser data may erase the local records. No account or cloud database is configured.

## Data quality

- Market Intelligence reads its separate scheduled JSON snapshot.
- The DevEx Calculator continues to use its existing rate-verification workflow.
- Research and monetization observations are manually entered; public competitor pages do not reveal actual sales.
- A later version can move records to hosted PostgreSQL to support synchronization and server-side integrations.

## Architecture

Static frontend on GitHub Pages. Existing Market Intelligence and DevEx tools are embedded rather than rewritten. Workspace records are stored locally in the browser.
