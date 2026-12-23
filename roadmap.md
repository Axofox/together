# Together: roadmap

The plan. Finished work moves to `done.md`, Tina's ideas live in `ideas.md`. Rules are in `rules.md`, props in `props.md`.

## Now (3 at most)
1. [ ] Split `site/main.js` into modules (camera, walking, world, network, UI); the smoke tests must stay green
2. [ ] Kit test in grey clay: 3 beams, 3 stones, 3 shingles, a recessed window, a board door, a curved roof section (`style/WORKFLOW.md` step 1)

## Waiting on Tina
- [ ] GitHub setting: Settings, General, turn on "Automatically delete head branches"
- [ ] Delete the old `claude/*` branches (list in the chat of 2026-12-19)
- [ ] Approve the kit parts (after the kit test)
- [ ] Draw the real roads and mountains (placeholders now)
- [ ] Castle gate: try the preview (`?demo=castle`, the dragon's arrival `?demo=castle&stage=4&fly`, the end `?demo=castle&stage=6&fly`), then say if it goes live (merge and the migration `20261224090000_castle.sql`)
- [ ] Go through the Proposals in `rules.md`
- [ ] Decide how to keep your villager across devices and browser resets (email login code or a personal island key)

## Next
- [ ] Castle, second part (wall, great hall or tower), and market day at the gate (both only ideas in `rules.md`)
- [ ] Movable HUD buttons: players put their buttons where they like (Tina, 2026-12-22; the parts already sit on their own and panels follow their button, see `site/hud.js`)
- [ ] Village projects (balance review, 2026-12-22)
- [ ] Tavern inside: walk in, sit by the hearth (the outside and the open bar are done)
- [ ] Painted textures with a bit of dirt
- [ ] **Jobs:** first three jobs with shift timers (woodcutter, tavern server, builder)
- [ ] **Your own home:** go inside, sleep, decorate; a list of who owns which home

## Later
- [ ] Storybook pass 2: beach area with beach buildings, fixed building plots, more hidden places to discover
- [ ] UX: labels on tappable things, sound
- [ ] Help a friend build, decorate your hut, friendship meter, village goal (ideas in `rules.md`)
- [ ] More art: clothes, interior kit

## How work lands
One task per `claude/` branch and pull request. The GitHub checks (smoke tests, build check) must be green, Tina checks the Netlify preview, then it's merged. Tick the item, move it to `done.md`.
