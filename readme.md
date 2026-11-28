# Beehive

A classroom tower-defense game built with Pygame. The playable map sends
enemies along Tiled waypoints. The project began as a graph-algorithm
comparison; the current game uses a fixed route and does not expose an
algorithm selector.

## Run

Install Python 3, then run:

```sh
python -m pip install -r requirements.txt
python main.py
```

Select **Iniciar Jogo**. Click the pillbox icon, then click a buildable
tile to place a tower. Select a placed tower to upgrade it if you have
enough coins. Use the wave button to start a wave, hold fast-forward when
needed, and press Escape to return to the menu.

## Tests

```sh
python -m unittest discover -s tests -v
```

The tests set SDL's dummy display and audio drivers; they do not open
a window or require a graphical session.
