# Build plan

Planned 2026-12-26. No game code yet.

## Goal

One storm night that takes about ten minutes to play, on one street, and looks good enough that people share a clip of the lights coming back.

## Features

| Feature | Decision | Milestone |
|---|---|---|
| Dark, rainy street with lights that come back in sequence | First version | M1 |
| Power that follows the line from substation to house | First version | M2 |
| Walking, flashlight and hand tools | First version | M3 |
| Bucket truck | First version | M4 |
| One complete storm night | First version | M5 |
| More streets and storms | Later | |
| Co-op | Later | |
| Dry-in, restoration and rescue crews | Later | |
| Company management | No | |

## Milestones

Each milestone is one GitHub issue and one PR.

| | Deliverable | Depends on | Done when |
|---|---|---|---|
| M0 | Repo, checks and a project that opens | – | `scripts/accept.sh` passes, and the project opens in Unreal 5.9 on the Studio with no errors |
| M1 | **The switch.** One wet street at night, one switch, lights returning house by house with sound | M0 | Keith walks up, throws it and wants to do it again |
| M2 | **The grid.** Main line, side line, transformer and houses, with faults that cut power below them | M1 | Tests cover each fault, repairs in the wrong order and generator backfeed |
| M3 | **On foot.** Walk, flashlight, open a switch, test, ground, cut a limb, change a fuse | M2 | One fault can be found, made safe, fixed and switched on without help |
| M4 | **The truck.** Drive, park and raise the bucket | M3 | A repair at the top of a pole works from the bucket |
| M5 | **One storm night.** Several faults, a second storm band, danger and an ending | M4 | Three people finish it and at least one starts it again |

**M1 decides whether this game gets built.** If throwing the switch is not satisfying, change the idea before starting M2.

## Checks

`scripts/accept.sh` checks the project file, settings, file storage and doc links. It cannot tell whether the game runs. With the project open in Unreal, `python3 tools/unreal/play.py` plays the street and checks the switch. Run it, and look at the level yourself, before every merge that touches `Content/` or `Config/`.

## Open questions

- **Windows players.** Most people play on Windows, and there is no Windows machine set up for this. Find out before M5 how to build and test there.
- **Blueprints or C++.** M1 should need no C++. Decide at M2, when the grid rules need tests.
- **Unreal 6.** Check what Epic says about moving 5.9 projects before M2.
- **Licence and public release.** The repo is private until Keith chooses.

## Research behind this

- Close games manage a power grid from above, such as [GridController](https://store.steampowered.com/app/3463440/) and [Power Network Tycoon](https://store.steampowered.com/app/2429930/). Smaller ones do put you on the line, such as [LineMan](https://ptsdpatient.itch.io/lineman).
- [PowerWash Simulator](https://store.steampowered.com/app/1290000/) shows how satisfying visible before-and-after progress can be.
- Whether the lights coming back stays fun is a guess until M1.
