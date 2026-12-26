# Set up a machine

Build on the Studio (M2 Max, 64 GB). The Air has 24 GB. Epic lists 16 GB as the minimum and recommends 32 GB or more.

## Install

1. Install the [Epic Games Launcher](https://store.epicgames.com/en-US/download) and sign in. Keith does this step because it needs his Epic account.
2. In the launcher, open **Unreal Engine**, then **Library**, and install **5.9**.
3. Clone the repo with Git LFS installed, then open `StormCrew.uproject`.

## Xcode

Neither Mac is ready to compile C++ for Unreal 5.9. Checked 2026-12-26:

| Machine | Xcode |
|---|---|
| Studio | Not installed, command line tools only |
| Air | 27.3 |

Epic's [Mac requirements](https://dev.epicgames.com/documentation/unreal-engine/macos-development-requirements-for-unreal-engine) recommend Xcode 26.1.1 and say 26.4 does not work. They do not mention 27. They also do not say whether a project without C++ needs Xcode, so try opening this one first. If Unreal asks for it, install 26.1.1 on the Studio.

## Connect an agent

The Unreal MCP server is [experimental](https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor). Epic does not say whether it works on a Mac.

1. In Unreal, open **Edit > Plugins** and check that **Unreal MCP** and **All Toolsets** are on. Restart if asked.
2. Open **Edit > Editor Preferences > Agentic Workflows > Model Context Protocol** and click **Generate Client Config**.
3. Start `claude` from the repo folder on the same machine.

The generated `.mcp.json` is ignored by Git.

## Mac graphics

Epic lists Lumen's software mode as working on M1 and later. Nanite and virtual shadow maps are beta on M2. Hardware ray tracing and MegaLights are experimental. Build M1 on software Lumen.
