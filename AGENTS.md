# Storm Crew

A free first-person game in Unreal Engine 5.9. The player is on a line crew restoring power to a Florida town after a hurricane. Keith is building it to learn Unreal, and looks matter more than features. Read [the game](docs/GAME.md), then [the plan](docs/PLAN.md).

## Status

M1 is built, 2026-12-26: `L_FirstStreet` is one dark, wet street with one switch that brings the lights back house by house. **Keith decides whether it is worth going on to M2.** The scripts that made the art are in `tools/unreal/`; read the README there before running one, because they overwrite hand edits.

## Commands

```bash
scripts/accept.sh                    # repo checks, no Unreal needed
git lfs lock Content/StormCrew/...   # before editing a .uasset or .umap
```

Open `StormCrew.uproject` in Unreal 5.9 on the Studio. See [setup](docs/SETUP.md).

## Layout

- `Content/StormCrew/` holds everything we make.
- `Content/Fab/` holds downloaded packs. It is ignored by Git. Never edit a pack in place. Copy what you change into `Content/StormCrew/`.
- `Config/` holds project settings as text.

## Rules

- `.uasset` and `.umap` files cannot be merged. One worker per level or asset at a time, with a lock.
- Explain Unreal terms when they first come up. Leave Keith able to find and change what was built.
- Judge visuals in a running scene at the player's eye height, and save a screenshot with the PR.
- Report the machine, resolution and frame rate with any performance claim.
- Unreal 6 will reportedly drop Blueprints. Keep Blueprint logic small and the power-grid rules in one place.

## Out of scope for now

- Other crews. Dry-in, restoration and rescue may come later. Do not build shared systems for them yet.
- Multiplayer, company management and an open world.
