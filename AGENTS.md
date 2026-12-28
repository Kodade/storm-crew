# Storm Crew

A free first-person game in Unreal Engine 5.9. The player is on a line crew restoring power to a Florida town after a hurricane. Keith is building it to learn Unreal, and looks matter more than features. Read [the game](docs/GAME.md), then [the plan](docs/PLAN.md).

## Status

M3 is built, 2026-12-27: `L_FirstStreet` has six storm problems, and the player tests, grounds and repairs each one with tools in hand. Next is M4, the truck. The scripts that made the art are in `tools/unreal/`; read the README there before running one, because they overwrite hand edits.

## Commands

```bash
scripts/accept.sh                    # repo checks and power rule tests, no Unreal needed
git lfs lock Content/StormCrew/...   # before editing a .uasset or .umap, or Unreal cannot save it
python3 tools/unreal/play.py         # play the street in the open editor, mistakes included
```

Open `StormCrew.uproject` in Unreal 5.9 on the Studio. See [setup](docs/SETUP.md).

## Layout

- `Source/StormCrew/PowerGridRules.h` is the only place the power rules live. It has no Unreal in it, and `tests/power_grid_test.cpp` tests it.
- `Source/StormCrew/` holds the rest of the C++. C++ decides what happens. Blueprints decide what it looks and sounds like. The one exception is `PoseTool`, which does the arithmetic that points a tool at its target.
- `Content/StormCrew/` holds everything we make.
- `Content/Fab/` holds downloaded packs. It is ignored by Git. Never edit a pack in place. Copy what you change into `Content/StormCrew/`.
- `Config/` holds project settings as text.

## Rules

- `.uasset` and `.umap` files cannot be merged. One worker per level or asset at a time, with a lock.
- Explain Unreal terms when they first come up. Leave Keith able to find and change what was built.
- Judge visuals in a running scene at the player's eye height, and save a screenshot with the PR.
- Report the machine, resolution and frame rate with any performance claim.
- Unreal 6 will reportedly drop Blueprints and Actors. Keep Blueprint logic small, and keep Unreal out of `PowerGridRules.h`.
- Change a power rule by writing its test first.

## Out of scope for now

- Other crews. Dry-in, restoration and rescue may come later. Do not build shared systems for them yet.
- Multiplayer, company management and an open world.
