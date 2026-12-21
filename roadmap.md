# Together: roadmap

The plan. Finished work moves to `done.md`, Tina's ideas live in `ideas.md`. Rules are in `rules.md`, props in `props.md`.

## Now (3 at most)
1. [ ] Split `site/main.js` into modules (camera, walking, world, network, UI); the smoke tests must stay green
2. [ ] Kit test in grey clay: 3 beams, 3 stones, 3 shingles, a recessed window, a board door, a curved roof section (`style/WORKFLOW.md` step 1)

## Waiting on Tina
- [ ] GitHub setting: Settings, General, turn on "Automatically delete head branches"
- [ ] Delete the old `claude/*` branches (list in the chat of 2026-12-19)
- [ ] Approve the kit parts (after the kit test)
- [ ] Look at the texture test corner (`?demo=textures`) and pick the aging strength
- [ ] Draw the real roads and mountains (placeholders now)
- [ ] Go through the Proposals in `rules.md`
- [ ] Decide how to keep your villager across devices and browser resets (email login code or a personal island key)

## Next
- [ ] Rebuild the tavern from the kit, then the hut, workshop and storehouse
- [ ] Painted textures with a bit of dirt: test corner built, next the island (ground, rocks, trees, water), then buildings
- [ ] **Jobs:** first three jobs with shift timers (woodcutter, tavern server, builder)
- [ ] **Your own hut:** go inside, sleep, decorate; a list of who owns which hut

## Later
- [ ] Storybook pass 2: beach area with beach buildings, fixed building plots, more hidden places to discover
- [ ] UX: labels on tappable things, sound
- [ ] Help a friend build, decorate your hut, friendship meter, village goal (ideas in `rules.md`)
- [ ] More art: house levels 2 to 5, clothes, interior kit, more trees to chop (pines vs leafy)

## How work lands
One task per `claude/` branch and pull request. The GitHub checks (smoke tests, build check) must be green, Tina checks the Netlify preview, then it's merged. Tick the item, move it to `done.md`.
