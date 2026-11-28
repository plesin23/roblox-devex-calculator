# Roblox DevEx Calculator

A responsive, single-page calculator for estimating the Robux volume needed to reach a target DevEx payout. No framework, build step, dependencies, database, or saved input.

## Run locally
Open `index.html` in a browser.

## Calculation model
- Standard DevEx rate: **$0.0038 per Earned Robux**.
- Developer share assumption: **70%** of eligible Robux spent by players in the experience.
- Earned Robux = ceil(Target USD / 0.0038).
- Gross Robux = ceil(Earned Robux / 0.70).
- Estimated DevEx USD = Earned Robux × 0.0038.

The 70% share is a simplified model assumption for eligible in-experience purchases, not a universal share for every Roblox monetization method.

## Rate verification
On each page load, the app attempts to fetch the official Roblox Creator Hub DevEx documentation without cache and looks for the standard rate. Browser CORS restrictions may prevent this. If blocked or unrecognized, the UI explicitly says live verification is unavailable and uses the last confirmed standard rate ($0.0038); it does not claim the rate was checked.

Official source: https://create.roblox.com/docs/production/monetization/developer-exchange

## Limitations
- Does not model historical Earned Robux at $0.0035.
- Does not apply the conditional $0.0054 rate to all Robux; that rate is relevant only to qualifying transactions.
- Excludes taxes, operating costs, and Creator Rewards.
- Actual eligibility and payout are determined by Roblox.

## Publish with GitHub Pages
Repository Settings → Pages → Deploy from a branch → branch `main` → folder `/(root)` → Save.

Expected URL: https://plesin23.github.io/roblox-devex-calculator/
