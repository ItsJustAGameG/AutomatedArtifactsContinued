# Changelog

## 1.2.5 · 2026-12-23

First Windows release prepared for Automated Artifacts Continued.

- Adopted the independent mod reference `AutoArtifactsContd`. Updated all seven Blueprint package paths, serialized names, internal imports, container identifiers, registry entries and plugin metadata.
- Added explicit redirects from the seven original packages to help existing saves. Do not run the original and this fork together.
- Adapted the versioned Zen headers and rebuilt the Windows IoStore and Pak containers for Satisfactory 1.2.6, CL 588266. Declared SML `^3.12.1`.
- Retained all three recipes, their production times, power parameters, ingredient counts, products, intermediate resource, machines and two original milestone dependencies.
- Added separate SMR and manual packages, deterministic build scripts, source checks, installation instructions and licensing notices.

## 1.2.4 · Local compatibility test

A private Windows build retained the original plugin reference. Testing isolated a loading failure in the old cooked package layout and established the header adjustment used by this fork. This version was not a public release of Automated Artifacts Continued.

## 1.2.3 · Upstream baseline

[Original version by Mastrmyrtr9](https://github.com/Mastrmyrtr9/AutomatedArtifacts/tree/495ed2f1d12d41d67c360031ac01dc95a6ce6ab2). Earlier history is preserved in Git.
