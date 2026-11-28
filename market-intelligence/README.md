# Roblox Market Intelligence

A static market dashboard for Roblox's public discovery charts. It provides three views: Top Playing Now, Most Popular, and Top Trending, with Worldwide and selected country markets.

## Data collection

A GitHub Actions workflow runs hourly and stores a static JSON snapshot in `data/market-intelligence.json`. The dashboard reads that file; it does not call Roblox from the visitor's browser.

The collector uses Roblox's public, unauthenticated Explore endpoints:
- `https://apis.roblox.com/explore-api/v1/get-sorts`
- `https://apis.roblox.com/explore-api/v1/get-sort-content`
- `https://games.roblox.com/v1/games`
- `https://thumbnails.roblox.com/v1/games/icons`

Roblox's Explore endpoints are undocumented and may change without notice. Each chart/country is tracked independently. If a refresh fails, the previous successful snapshot is retained and marked stale; failures are not silently replaced with guessed data.

## Charts and country coverage

- Top Playing Now is fetched worldwide. Roblox describes it as a global CCU chart, so the same list is shown for every selected country.
- Most Popular and Top Trending are collected worldwide and for the configured country list in `scripts/update_market_intelligence.py`.
- The current country list is a practical subset, not every country supported by Roblox. Extend `COUNTRIES` after verifying Roblox's available markets and endpoint behavior.

## Rank movement

Rank change compares each game's current position with its position in the previous successful hourly snapshot for the same chart and market. A missing previous rank is shown as a dash.

## Publish

GitHub Pages should serve the repository root. The dashboard is available at:

https://plesin23.github.io/roblox-devex-calculator/market-intelligence/

The existing DevEx Calculator remains at the root URL.
