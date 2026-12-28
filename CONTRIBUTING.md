# Contributing to Emerald Canopy

Thank you for helping improve **Emerald Canopy** and fix bugs!

This repository is owned and maintained by **@Kurosagiiii**, who reviews and merges all changes into `main`.

## How to Submit a Fix

1. **Fork** this repository to your own GitHub account.
2. **Create a branch** for your fix:
   ```bash
   git checkout -b fix/short-description
   ```
3. **Make and test your change** locally:
   ```bash
   python -m http.server 8765 --bind 127.0.0.1 --directory demo
   ```
   Verify in the browser with **0 console errors**, testing Desktop (`1280×720`) and, for UI/control changes, Mobile Portrait (`390×844`) and Landscape (`844×390`).
4. **Commit** with a clear message and **push** your branch to your fork.
5. **Open a Pull Request** against `Kurosagiiii/emerald-canopy` `main`, explaining what bug you fixed or feature you changed and how you verified it.

## Guidelines

- Keep `demo/index.html` dependency-free (vanilla HTML/CSS/Canvas JS).
- Do not commit secrets, API keys, `.env` files, or files larger than 50 MB.
- Test all three evolved classes (**Sword**, **Archer**, **Magic**) after any change to input, aiming, or rendering code.
