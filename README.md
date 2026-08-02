# Testgame Checkers

A small graphical checkers game for Linux. Its start menu offers a one-player
game against a simple minimax computer opponent or a two-player game on the
same computer. It supports mandatory captures, multiple jumps, kings, win
detection, and instant restart. The interface uses Python's native Tk toolkit,
so there are no Python packages to download from PyPI.

## Install the Debian package

Download `dist/testgame-checkers_1.1.0_all.deb`, then run:

```bash
sudo apt install ./testgame-checkers_1.1.0_all.deb
```

Launch **Testgame Checkers** from the desktop application menu, or run:

```bash
testgame-checkers
```

The package targets Debian, Ubuntu, Linux Mint, Zorin OS, and other Debian-based
distributions. It declares `python3` and `python3-tk` as dependencies.

## Play from source

```bash
python3 checkers.py
```

Choose **1 Player** to play Red against the Black computer opponent, or choose
**2 Players** for a local game. Red moves first. Select a piece, then select a
highlighted destination. Captures are mandatory. If another capture is
available after a jump, the same piece remains selected until the sequence is
complete.

## Test and build

```bash
python3 -m unittest discover -s tests -v
./scripts/build-deb.sh
dpkg-deb --info dist/testgame-checkers_1.1.0_all.deb
```

## Uninstall

```bash
sudo apt remove testgame-checkers
```

## License

MIT
