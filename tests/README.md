# Smoke tests

Open the game in a real browser, run the test modes (`?demo=...`) and check what they log. Supabase is blocked, so the game runs in solo mode and nothing is written to the real database.

| Test | Checks |
|---|---|
| walking | the villager walks more than 5 m on load |
| inside | the villager walks through the door to a spot inside the tavern |
| play loop | chop (stump, carrying wood), deliver (coins up), drink (coins down), build on a plot, remove your hut (coins back) |
| friends | three simulated friends show up |
| water | picking flowers never steps into a stream |
| bridge | crossing the bridge keeps you up on the deck |
| long walk | a path to the hidden cave exists |
| ground | buildings, props, trees and rocks touch the ground, nothing floats |
| workshop | buying the axe and hammer takes coins and gives the tools |

The last five cover things that broke before (see the Fix lines in `roadmap.md`).

Every test also fails on any page error or console error.

## Run
```
cd tests && npm ci && npx playwright install chromium && npm test
```
With an installed Chrome instead of Playwright's browser: `npm run test:chrome`.

Without a GPU each test takes about 1 minute (the play loop about 4), so about 12 minutes for all. On failure, screenshots and traces are in `test-results/`.

## On GitHub
`.github/workflows/checks.yml` runs these tests and `scenes/build_check.py` on every pull request and push to main. Merge only when both are green.

## Adding a test
Add a `?demo=<name>` mode in `site/main.js` that logs one line starting with a fixed word, then add a test in `smoke.spec.js` that waits for that word with `openGame(page, '<name>', 'WORD')` and checks the line.
