# Automated Artifacts Continued

[![Download Automated Artifacts Continued v1.2.5 for Windows (ZIP)](.github/download-windows.svg)](https://github.com/ItsJustAGameG/AutomatedArtifactsContinued/releases/download/v1.2.5/AutoArtifactsContd-1.2.5-Windows.zip)

[Manual installation instructions](#manual-windows-installation) · Requires SML 3.12.1 or a compatible later 3.x release.

Build a late-game production line for **Mercer Spheres** and **Somersloops**. This independent Windows continuation of [Mastrmyrtr9's Automated Artifacts](https://ficsit.app/mod/AutomatedArtifacts) keeps the original recipes and progression. Mod reference `AutoArtifactsContd`.

## Production at 100% clock speed

| Machine | Inputs per cycle | Output | Time |
| --- | --- | --- | --- |
| Manufacturer | 10 Modular Frames, 50 SAM Fluctuators, 10 Motors, 5 Crystal Oscillators | 1 Mercer Sphere | 150 s |
| Converter | 20 Alien Power Matrices | 10 m³ of Liquified Alien Power Matrices | 60 s |
| Quantum Encoder | 20 Ballistic Warp Drives, 20 AI Expansion Servers, 20 Ficsonium Fuel Rods, 50 m³ of Liquified Alien Power Matrices | 1 Somersloop | 300 s |

One Converter completes five cycles in the time it takes one Quantum Encoder to make a Somersloop. Together those five cycles consume 100 Alien Power Matrices. The intermediate uses the game's gas form despite its name. Allow for the original high variable power draw of the Quantum Encoder. None of the three recipes has a byproduct.

## Unlocks

- **Tier 6 · Automated Mercer Spheres** requires Mercer Sphere Analysis in the MAM. Complete the milestone to unlock the Manufacturer recipe.
- **Tier 9 · Automated Somersloops** requires completing all research in the Alien Technology tree. The milestone unlocks both the Converter and Quantum Encoder recipes.

Both milestones stay hidden until their dependencies are met. Each retains its original five-second completion time.

## Compatibility

Version 1.2.5 was tested in single-player on the Windows Steam client, Satisfactory 1.2.6 (CL 588266), with [Satisfactory Mod Loader](https://github.com/satisfactorymodding/SatisfactoryModLoader) 3.12.1. The descriptor declares `GameVersion >=588266` and SML `^3.12.1`. Future builds and multiplayer are unverified. This release has no dedicated server packages. ContentLib is not required.

**Before switching from Automated Artifacts**, back up the save and test a separate copy. Enable only one version of the mod. This fork has its own identifier. SML may report the previous mod as missing. Seven package redirects cover the original paths. In a controlled test with legacy references the three machine selections and two milestone purchases survived loading. That does not guarantee migration of every existing world. Check your machines, inventories and unlocks before saving. Keep your original profile and backup available for rollback.

## Installation

### Satisfactory Mod Manager

In [Satisfactory Mod Manager](https://smm.ficsit.app/), choose your Windows installation and a separate test profile. Disable the original Automated Artifacts. Install **Automated Artifacts Continued** (`AutoArtifactsContd`) with its required SML dependency. Apply the profile, launch the game and confirm version 1.2.5 in the Mods list.

### Manual Windows installation

1. Install a compatible SML version. Close the game and the mod manager. Move any previous copy of either mod out of the Mods directory.
2. From [GitHub Releases](https://github.com/ItsJustAGameG/AutomatedArtifactsContinued/releases/tag/v1.2.5), extract **AutoArtifactsContd-1.2.5-Windows.zip** into `Satisfactory/FactoryGame/Mods/`.
3. Check that `FactoryGame/Mods/AutoArtifactsContd/AutoArtifactsContd.uplugin` exists. Launch the game and start a new test session. Applying another manager profile may replace manual files.

To remove the mod, close the game and disable it in your profile or move the manually installed folder out of Mods. Restore the matching profile before loading dependent saves.

## Verification and development

The three machines completed powered cycles in an isolated world using preloaded inputs and empty output inventories. The test used unlocked tiers. Progression conditions were checked against the original data, without playing through every MAM step. End-to-end pipe logistics, multiplayer and dedicated servers remain untested.

See [BUILDING.md](BUILDING.md) for reproduction steps, required build inputs, validation and future updates. The release transforms the pinned upstream Windows cook. It does not require an editor installation for this port. See [CHANGELOG.md](CHANGELOG.md) for the release history.

## A note from the maintainer

I love Automated Artifacts. For nearly six months, I kept hoping Mastrmyrtr9 would release an update for newer versions of Satisfactory. Eventually, I decided to take on the update myself with the help of OpenAI Codex.

**AI disclosure** — I used Codex for 100% of this update, from diagnosing the compatibility issue to testing all three recipes and packaging the release. The mod itself uses no AI during gameplay.

Codex generated the package conversion scripts, configuration and verification tools. It also helped with debugging, documentation, the Ficsit.app listing and release notes. This update adds no AI-generated artwork, audio or translations and makes no external network connections.

## Credits and license

All credit for the original mod, its Blueprints, recipes and icon goes to [Mastrmyrtr9](https://github.com/Mastrmyrtr9/AutomatedArtifacts). Credit for the technical work of porting the mod to Satisfactory 1.2.6 goes to OpenAI Codex.

[ItsJustAGameG](https://github.com/ItsJustAGameG/AutomatedArtifactsContinued) maintains this independent Windows fork.

The mod and distribution tools are licensed under the [GNU General Public License v3.0](LICENSE). See [NOTICE.txt](NOTICE.txt). Satisfactory belongs to Coffee Stain Studios. This community mod is unaffiliated with the game developer.
