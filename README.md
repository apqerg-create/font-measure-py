# font-measure-py

Reads letter widths directly from TrueType font files to measure, fit, and wrap text.

## Requirements

- Python 3.9 or later; standard library only
- TrueType (`.ttf`) fonts with a format 4 Unicode `cmap` subtable

## Usage

Create a `fonts` folder next to `fontfile.py` and put your fonts there, for example `fonts/Montserrat-Bold.ttf`. Fonts are not included.

```python
from fontfile import width, fit, wrap, ass_size

width("Hello, world", 48)          # text width in pixels
fit("Hello, world", 300, 48)       # largest size up to 48 that fits in 300 px (minimum 20 by default)
wrap("Hello, world", 300, 48)      # list of lines that fit in 300 px
ass_size(48)                       # equivalent font size for ASS subtitles
```

Each function accepts a font `name` (the file name without `.ttf`), which defaults to `Montserrat-Bold`:

```python
width("Hello, world", 48, name="Inter-Regular")
```

Measurements use advance widths only; kerning is not applied.

## License

[MIT](LICENSE)
