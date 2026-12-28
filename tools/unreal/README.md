# Building the art from scripts

The houses, palms, flamingo, materials, Blueprints and first street were made by these scripts. The files in `Content/StormCrew/` are the real thing, and you can edit them by hand in Unreal. Use the scripts to rebuild something from scratch.

**Running a script replaces what it makes.** `street.py` clears `L_FirstStreet` and lays the whole street out again, so any hand edits to that level are lost.

**Lock files first.** Git keeps `.uasset` and `.umap` files read-only until you run `git lfs lock` on them. Unreal cannot save over a read-only file.

## Run one

Open the project in Unreal first. The editor listens on this machine only, and `py.py` hands it the script.

```bash
cd tools/unreal
python3 py.py street.py
```

| Script | Makes |
|---|---|
| `fetch_ph.py`, `prep_gltf.py`, `imp_tex.py`, `imp_mesh.py` | Downloads the Poly Haven files to `~/storm-crew-src` and imports them |
| `mats.py`, `art2.py` | Materials, rain, storm sky, flamingo |
| `houses.py`, `props.py` | Houses, palms, mailbox, fence, switch |
| `gridprops.py` | Fuses, trampoline, sparks, and the sounds from `make_sounds_grid.py` |
| `handtools.py` | Gloves, tools and grounds, and the sounds from `make_sounds_tools.py`. Run it before `bp5.py` |
| `make_sounds.py`, `make_sounds_grid.py`, `make_sounds_tools.py` | Sounds |
| `bp1.py` to `bp6.py` | Blueprints, in this order: things that light up, houses and lamps, the switch and storm, controls, the lineman, faults and repairs |
| `street.py` | The level `L_FirstStreet`, including what feeds what and what is broken |
| `pon.py`, `poff.py` | Light or darken the street in the editor, for looking only |
| `shot.py` | A picture from any spot, saved to `Saved/Shots` |
| `play.py` | Plays the whole street, makes the mistakes a player would, and checks what happened. Give it a folder to save pictures |

`ue.py`, `bplib.py` and `scmesh.py` are shared helpers.
