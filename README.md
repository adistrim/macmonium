# Macmonium

**MacBook into a harmonium!**

## Requirements
- macOS with lid angle sensor
- Accessibility permissions (for keyboard input)

A harmonium simulator where:
- **Lid = Bellows** — Pump the lid up & down to push air through the reeds
- **Keyboard = Musical keys** — Three rows = three octaves

## Installation

```bash
uv sync
```

## Usage

```bash
# Run via script
uv run macmonium

# Or as module
uv run python -m macmonium
```

## How to Play

### Bellows (Lid)
Move the MacBook lid continuously up and down to pump air. Like a real harmonium:
- **Keep pumping** → continuous sound
- **Stop pumping** → sound fades out
- **Pump faster** → louder sound

### Keys
```
Q W E R T Y U I O P [ ]   ← Upper octave (C5-G6)
A S D F G H J K L ; '     ← Middle octave (C4-F5)  
Z X C V B N M , . /       ← Lower octave (C3-E4)
```

Press **ESC** to quit.

## Project Structure

```
macmonium/
├── src/macmonium/
│   ├── __init__.py          # Package exports
│   ├── __main__.py          # CLI entry point
│   ├── app.py               # Main application
│   ├── synthesis.py         # Audio engine (additive synthesis)
│   ├── bellows.py           # Lid → air pressure controller
│   └── keyboard_controller.py  # Key → note mapping
├── pyproject.toml
└── README.md
```

## License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
