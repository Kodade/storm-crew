# Set up a machine

Build on the Studio (M2 Max, 64 GB). The Air has 24 GB. Epic lists 16 GB as the minimum and recommends 32 GB or more.

## Install

1. Install the [Epic Games Launcher](https://store.epicgames.com/en-US/download) and sign in. Keith does this step because it needs his Epic account.
2. In the launcher, open **Unreal Engine**, then **Library**, and install **5.9**.
3. Clone the repo with Git LFS installed, then open `StormCrew.uproject`.

## Xcode

Unreal needs Xcode on a Mac. The editor quits at startup until Apple's license is accepted. Checked on the Studio 2026-12-26 with Xcode 27.3 from the App Store:

```bash
sudo xcodebuild -license                         # read and accept Apple's license
sudo xcodebuild -runFirstLaunch
xcodebuild -downloadComponent MetalToolchain     # Apple's graphics compiler, about 840 MB
```

Epic's [Mac requirements](https://dev.epicgames.com/documentation/unreal-engine/macos-development-requirements-for-unreal-engine) recommend 26.1.1 and say 26.4 does not work. They do not mention 27, but Unreal's own version file (`Engine/Config/Apple/Apple_SDK.json`) allows up to 27.9. Opening the project and compiling its C++ both work on 27.3.

The first open took about four minutes while macOS checked the new files. After that it took about 20 seconds.

## Compile the C++

Do this once after cloning, and again whenever a file in `Source/` changes. Quit Unreal first. It takes about 20 seconds on the Studio.

```bash
"/Users/Shared/Epic Games/UE_5.9/Engine/Build/BatchFiles/Mac/Build.sh" StormCrewEditor Mac Development -project="$PWD/StormCrew.uproject" -waitmutex
```

## Connect an agent

Unreal MCP lets an agent such as Claude work in the open editor. It is [experimental](https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor), and it works on the Studio. On 5.9.0 it started with the editor at `http://127.0.0.1:8000/mcp`, reachable only from the same machine, with no settings changed. If you quit Unreal and reopen it straight away, port 8000 can still be busy and the connection does not start. Wait half a minute.

**Before using it, turn off model training in the agent's account.** Unreal's license (section 6(e)) covers the data this connection sends, and makes you responsible for keeping it out of AI training. For Claude, that is [Privacy settings](https://claude.ai/settings/data-privacy-controls).

1. Open the project in Unreal.
2. In **Edit > Editor Preferences > Agentic Workflows > Model Context Protocol**, click **Generate Client Config**.
3. Start `claude` from the repo folder on the same machine.

The generated `.mcp.json` is ignored by Git.

## Mac graphics

Epic lists Lumen's software mode as working on M1 and later. Nanite and virtual shadow maps are beta on M2. Hardware ray tracing and MegaLights are experimental. Build M1 on software Lumen.

## Build the Mac app

```bash
"/Users/Shared/Epic Games/UE_5.9/Engine/Build/BatchFiles/RunUAT.sh" BuildCookRun -project="$PWD/StormCrew.uproject" -platform=Mac -clientconfig=Shipping -build -cook -stage -pak -iostore -package -archive -archivedirectory="$HOME/storm-crew-builds/Shipping" -nop4 -utf8output -unattended
```

On the Studio the first build took under three minutes, and later ones take about one. The app is signed to run on our own machines only. Delete the old app from the archive folder first: Unreal copies over the top of it, and that breaks the signature. `Config/DefaultGameUserSettings.ini` sets its picture quality.
