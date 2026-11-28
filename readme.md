# Beehive

A tower-defense game built with Pygame. Place and upgrade towers to
protect the hive as enemies follow a fixed route on the shipped Tiled map.

## Run

With Python 3.10–3.12, set up an isolated environment from the repository root:

```sh
python -m venv .venv
```

Activate it with `.venv\Scripts\Activate.ps1` in PowerShell or
`source .venv/bin/activate` on macOS/Linux, then run:

```sh
python -m pip install -r requirements.txt
python main.py
```

Select **Iniciar Jogo** and click the pillbox icon. The tile outline and
message tell you whether a tower can be placed. Select a placed tower to
upgrade it if you have enough coins. Start the next wave with the wave
button; the side panel tracks the current wave and enemies resolved.
Hold fast-forward when needed and press Escape to return to the menu.

The original classroom assignment explored graph algorithms; this playable
version uses a fixed route and does not expose an algorithm selector.

## Verification before sharing

```sh
python -m pip check
python main.py --check
python -m unittest discover -s tests -v
```

The smoke command uses SDL dummy drivers and checks that the included
map, waypoints and opening screen load and render with the pinned runtime
dependencies. Run these commands in a clean checkout. For a visual
release check, launch normally and verify placement previews, one wave,
the restart button after a win/loss, and Escape back to the menu.
