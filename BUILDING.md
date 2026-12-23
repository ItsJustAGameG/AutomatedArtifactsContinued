# Reproducing the Windows port

This build is specific to the seven versioned packages in [Automated Artifacts 1.2.3](https://ficsit.app/mod/AutomatedArtifacts). Its input is the original Windows cook plus the tracked files in this tree. The script does not invoke Unreal's cooker or compile changed Blueprints. It rejects any change to the source asset set or its recorded hashes.

## Requirements for maintainers

Use a clean checkout of tag `v1.2.5`, 64-bit Python 3.12, the two packages pinned in `tools/requirements.txt` and a trusted, legally available local 64-bit Oodle decoder exposing `OodleLZ_Decompress`. The decoder is loaded as native code. It is neither bundled nor needed by players. Do not download arbitrary DLLs. Git history is needed for the optional upstream comparison. An installed Windows game is needed only for the game reference audit and runtime tests.

## Build from a clean checkout

Run these commands in PowerShell from the repository root. Set `OODLE_DLL` to the absolute path of your decoder. Set `SATISFACTORY_DIR` to the installation directory containing FactoryGame and CommunityResources if you want the optional index check. Start with a new output directory.

```powershell
py -3.12 -m venv .venv
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install -r tools/requirements.txt
Invoke-WebRequest -Uri https://api.ficsit.app/v1/version/8N2jQmvVc3EHo/Windows/download -OutFile upstream-1.2.3.zip
& $python tools/provenance.py
& $python tools/build.py upstream-1.2.3.zip --oodle "$env:OODLE_DLL" --out dist
& $python tools/verify.py dist
& $python tools/verify.py dist --game "$env:SATISFACTORY_DIR"
Get-FileHash dist/*.zip -Algorithm SHA256
```

The expected upstream ZIP SHA-256 is `92d364104cf50ce26f5b4d714b71e83fc454c43c843a5dd1aaeedc63d52953b8`. Stop on any error. A GitHub source archive lacks Git history, so skip only the provenance command when working from that archive.

| File | SHA-256 |
| --- | --- |
| AutoArtifactsContd.zip | `63333efa15c0579e8de21865a4a3918b8fe74e0fafcb6936a6e7ec52c13d13e3` |
| AutoArtifactsContd-1.2.5-Windows.zip | `42f0f7ae65f1a559138d30485ec16d5371085e09b7294bc0790e287fc2765456` |

The first archive uses the SMR target directory `Windows/`. The second uses `AutoArtifactsContd/` for direct extraction into Mods. Each contains the same eight files. Neither includes the upstream ZIP, decoder, game assets, SML or build environment.

## What the checks prove

- `provenance.py` replays the namespace replacement and FName checksums on [the original Git blobs](https://github.com/Mastrmyrtr9/AutomatedArtifacts/tree/495ed2f1d12d41d67c360031ac01dc95a6ce6ab2). It compares all seven source assets byte for byte and checks the license and icon.
- `build.py` checks the input archive and chunks, remaps package IDs, names, imports, the registry and container metadata, and inserts the missing eight-byte field before the empty bulk data map. It verifies unchanged serialized export bodies. Each ZIP uses a fixed file order, timestamps and uncompressed records.
- `verify.py` checks both file lists, CRCs, exact payload equality, plugin metadata, loose files and embedded configuration. It compares selected recipe, machine, power, schematic and unlock properties between source and cooked data. The game check resolves all 23 game package paths and checks ingredient, product and machine classes against the installed documentation. These parsers are specific to the pinned formats.
- The original cook is a pinned input. These checks do not establish that a new Unreal cook would have identical bytes.

## Updating for a new game version

1. Check the new game changelist, SML releases and [modding migration notes](https://docs.ficsit.app/satisfactory-modding/latest/Development/UpdatingFromSml311.html). Retain the mod reference and legacy redirects. Verify the game index format before trusting the reader.
2. Compare both milestones on a fresh test world with and without prerequisites. Run each recipe at 100% in its actual machine with power, exact input stacks and empty outputs. Check production progress and inventory after each cycle, then reload a separate copy mid-cycle. Compare logs with an SML-only control. Use backups for any legacy testing.
3. If assets, serialization or class paths change, use the matching official editor and [Alpakit release workflow](https://docs.ficsit.app/satisfactory-modding/latest/Development/BeginnersGuide/ReleaseMod.html) for a fresh cook. Do not bypass the locks or apply this conversion twice. Review staged files, including the redirects, license and notice.
4. Update the version fields, supported builds, tests, expected hashes, documentation and disclosures together. Keep the integer Version aligned with the major version of SemVersion. Rebuild and compare both packages from a clean tag. Follow the [SMR upload guide](https://docs.ficsit.app/satisfactory-modding/latest/UploadToSMR.html) and [content policy](https://ficsit.app/content-policy).
