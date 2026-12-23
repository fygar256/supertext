# Supertext Screen Editor

[日本語](README_screeneditor.md)

`screeneditor.py` is a screen layout editor for [Supertext](README.md). You edit a 40x25-character screen with the mouse and keyboard, then export it as a Python module that Supertext can display. Use it to make title screens and stages for games.

- Place any of the 256 characters, each with its own text and background color
- 10 tools, including a pen, lines, boxes, ruled frames and flood fill
- Copy, cut and paste areas, with up to 500 levels of undo
- Save layouts as JSON and export them as Python code

## Requirements

- Python 3
- pygame and numpy
- A Japanese font such as IPA Gothic or Noto Sans CJK JP (the editor's interface is in Japanese)
- `supertext.py` and `chars.txt` in the same directory

```
$ pip install pygame numpy
```

## Starting the editor

```
$ ./screeneditor.py [layout.json] [chars.txt]
```

| Argument | Default | Description |
|---|---|---|
| layout.json | `screen.json` | The file to edit. It is loaded if it exists; otherwise you start with an empty screen. You can omit the `.json` extension |
| chars.txt | `path_to_chars` in `supertext.py` | Character patterns. You can edit them with `charactereditor.py` |

## Basic workflow

1. Start the editor with `./screeneditor.py title.json`.
2. Choose a character and colors from the character table and color palette on the right.
3. Choose a tool with F1 to F10 and draw on the screen.
4. Press Ctrl+S to save to `title.json`.
5. Press Ctrl+E to export `title.py`.

## Tools

| Key | Tool | Label in the editor | Action |
|---|---|---|---|
| F1 | Text | 文字入力 | Type text from the position you click |
| F2 | Pen | ペン | Drag to place the selected character |
| F3 | Eraser | 消しゴム | Empty cells |
| F4 | Paint colors | 色だけ塗る | Change the colors and keep the characters |
| F5 | Select | 範囲選択 | Drag to select an area |
| F6 | Line | 直線 | Draw a line from the start to the end of the drag |
| F7 | Box | 枠 | Draw a rectangular outline with the selected character |
| F8 | Ruled frame | 罫線枠 | Draw a frame with the line-drawing characters (0x82, 0x83, 0x85 to 0x88) |
| F9 | Filled box | 四角塗り | Fill a rectangle with the selected character |
| F10 | Flood fill | 塗りつぶし | Replace a connected area of the same character and colors |

With any tool except F1, pressing a character key makes that character the drawing character.

## Mouse

| Operation | Action |
|---|---|
| Left-click or drag on the screen | Draw with the selected tool |
| Right-click on the screen | Pick up the character and colors at that position |
| Click the character table | Choose the drawing character |
| Left-click the color palette | Choose the text color |
| Right-click the color palette | Choose the background color |

The palette has 16 colors. To use any other color, click `文字色RGB` (text color) or `背景色RGB` (background color) and enter six hexadecimal digits, such as `FF8000`.

## Keys

| Key | Action |
|---|---|
| Arrows, Home, End | Move the cursor |
| Enter | Move to the next line, at the column where you started typing |
| BackSpace, Del | Delete a character (when entering text) |
| Ctrl+Z | Undo |
| Ctrl+Y, Ctrl+Shift+Z | Redo |
| Ctrl+C, Ctrl+X | Copy or cut the selected area |
| Ctrl+V | Paste at the red cursor |
| Ctrl+A | Select all |
| Del | Clear the selected area |
| Ctrl+N | New |
| Ctrl+O | Open |
| Ctrl+S | Save |
| Ctrl+Shift+S | Save as |
| Ctrl+E | Export to Python |
| Ctrl+G | Show or hide the grid |
| Esc | Cancel drawing, selection or input |
| Ctrl+Q | Quit |

If you have unsaved changes, repeat the New, Open or Quit operation to discard them and continue.

### Buttons

| Label | Meaning |
|---|---|
| 新規 | New |
| 開く | Open |
| 保存 | Save |
| 別名保存 | Save as |
| Python出力 | Export to Python |
| 元に戻す | Undo |
| やり直し | Redo |
| グリッド | Grid |

## Using a screen in your program

Put the exported `title.py` in the same directory as `supertext.py`, and call `draw()` after `setscreen()`.

```python
import supertext as st
import title

st.setscreen("My Game")
title.draw()

while not st.getkey('q'):
    st.sleep(0.02)
st.quitsupertext()
```

`draw()` clears the screen before drawing. When it finishes, it sets the text color to white and the background color to black, and returns the cursor to (0,0).

To preview the screen on its own, run `python3 title.py`. Press q or Esc to quit.

### Exported file names

The exported file goes in the same directory as the layout. To make the name importable, characters other than letters, digits and `_` are replaced with `_`, and names that start with a digit get the prefix `screen_`.

Examples: `title.json` → `title.py`, `1-my.json` → `screen_1_my.py`

Exporting again overwrites a file that this editor exported earlier. If a file you wrote yourself has the same name, the editor leaves it as it is. Make your changes in the editor, because the next export replaces any edits made directly to an exported file.

## Layout file format

Layouts are UTF-8 JSON files.

```
{
 "format": "supertext-layout", "version": 1,
 "width": 40, "height": 25,
 "colors": [[255, 255, 255], [0, 0, 0]],
 "rows": [
  {"chars": "0053434f5245...", "fg": [0, 0, ...], "bg": [1, 1, ...]},
  ...
 ]
}
```

| Item | Description |
|---|---|
| `colors` | List of the colors used, as `[R, G, B]` with values from 0 to 255 |
| `rows` | 25 rows, from top to bottom |
| `chars` | Character codes for the 40 characters in a row, with two hexadecimal digits per character |
| `fg`, `bg` | Text and background colors of each character: 40 indexes into `colors`, starting from 0 |

## Notes

- You cannot place 0x0A, because it is the newline code in Supertext.
- You can type characters 0x20 to 0x7E directly from the keyboard. Choose the others from the character table.
- Python export treats both empty cells (0x00) and spaces (0x20) as spaces.

## Sample

`screen.json` is a sample layout of a game screen, and `screen.py` is the module exported from it.

```
$ ./screeneditor.py screen.json    # edit
$ python3 screen.py                # display
```

## Related files

- [README.md](README.md): description of Supertext itself
- `charactereditor.py`: character editor
- `screeneditor.doc`: short description of this editor (in Japanese)
