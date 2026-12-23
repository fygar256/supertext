# Supertext Character Editor

`charactereditor.py` is a character editor for [Supertext](README.md). You use the mouse and keyboard to edit `chars.txt`, the pattern file that holds 256 characters of 8x8 dots each. Use it to make original characters for games.

- Choose any of the 256 characters from a table and edit it right away
- Flip, rotate, invert, and shift by one dot
- Copy, cut and paste between characters, with up to 1000 levels of undo
- See the character tiled 3x3 to check how its edges join

## Requirements

- Python 3
- pygame 2 and numpy
- A Japanese font such as IPA Gothic or Noto Sans CJK JP (the editor's interface is in Japanese)

```
$ pip install pygame numpy
```

## Starting the editor

```
$ ./charactereditor.py [chars.txt]
```

If you omit the file name, it edits `chars.txt` in the current directory. If the file does not exist, you start with blank characters, and the file is created when you save.

## Basic workflow

1. Start the editor with `./charactereditor.py`.
2. Click a character in the table to choose it.
3. Drag in the grid on the left to draw. Changes go straight into the chosen character.
4. Press `w` or Ctrl+S to save the file.
5. Restart your Supertext program to see the new characters.

To make a variation and keep the original, press `s` to copy the pattern to another character before you edit it.

## Window

| Area | Description |
|---|---|
| Grid on the left | Enlarged view of the chosen character, where you draw. The red frame is the dot cursor |
| Table in the middle | All 256 characters. The row is the first hexadecimal digit of the code and the column is the second. A yellow frame marks the chosen character, and an orange mark shows a character with unsaved changes |
| 並べた表示 (tiled view) | The chosen character tiled 3x3 |
| 実寸 (actual size) | Small view of the chosen character |
| コピー中 (copied) | The copied pattern, shown once you copy one |
| Buttons | Run the same functions as the keys |
| Bottom lines | File name and messages. A `*` after the file name means there are unsaved changes |

## Mouse

| Operation | Action |
|---|---|
| Left-drag in the grid | Draw dots. Starting on a lit dot erases instead |
| Right-drag in the grid | Erase dots |
| Click in the table | Choose a character |
| Wheel | Previous or next character |

## Keys

| Key | Action |
|---|---|
| Arrows | Move the dot cursor |
| Space | Toggle the dot at the cursor |
| Shift+arrows | Shift the pattern by one dot, wrapping around |
| PageUp, PageDown | Previous or next character |
| `h`, `v` | Flip horizontally, vertically |
| `r` | Rotate 90 degrees clockwise |
| `i` | Invert |
| `c` | Clear |
| `u` | Return the character to its last saved pattern |
| Ctrl+C, Ctrl+X, Ctrl+V | Copy, cut, paste the pattern |
| Ctrl+Z | Undo |
| Ctrl+Y, Ctrl+Shift+Z | Redo |
| `l` | Choose a character by typing it |
| `s` | Copy the pattern to another character and move there |
| `w`, Ctrl+S | Save the file |
| `q`, Ctrl+Q | Quit |
| Esc | Cancel the current drag, input or quit |

### Specifying a character

After you press `l` or `s`, type the character at the bottom of the window and press Enter.

| Input | Character |
|---|---|
| One character | That character: `A` means 0x41, and `4` means the digit 4 (0x34) |
| Two hexadecimal digits | The character with that code: `41` or `0x41` means 0x41 |

### Quitting with unsaved changes

If there are unsaved changes, press `y` to save and quit, `n` to quit without saving, or Esc to keep editing.

### Buttons

| Label | Meaning |
|---|---|
| 左右反転 | Flip horizontally |
| 上下反転 | Flip vertically |
| 右回転 | Rotate clockwise |
| 白黒反転 | Invert |
| クリア | Clear |
| 保存時に戻す | Return to the last saved pattern |
| ← → ↑ ↓ ずらす | Shift by one dot |
| コピー | Copy |
| 貼り付け | Paste |
| 元に戻す | Undo |
| やり直し | Redo |
| 文字を選ぶ | Choose a character by typing it |
| 別の文字へ | Copy the pattern to another character |
| ファイル保存 | Save the file |
| 終了 | Quit |

## File format

`chars.txt` is a text file.

- One line per character: 256 lines, from 0x00 to 0xFF
- 64 numbers per line, separated by spaces, running left to right from the top row of dots to the bottom row
- `1` is a lit dot and `0` is an unlit dot

If the file has a different number of lines or columns, the editor shows a message and exits.

## Notes

- Supertext loads the file set by `path_to_chars` in `supertext.py`. The initial setting is `chars.txt` in the current directory.
- We recommend leaving 0x00 and the space (0x20) blank. In Supertext, 0x00 represents an empty position on the screen.
- 0x0A is the newline code in Supertext, so `putchar()` and `putstr()` do not display a pattern drawn there.

## Related files

- [README.md](README.md): description of Supertext itself
- [README_screeneditor_en.md](README_screeneditor_en.md): description of the screen layout editor
- `charactereditor.doc`: short description of this editor (in Japanese)
