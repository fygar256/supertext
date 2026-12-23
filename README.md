# Supertext.py: a console module for the Linux desktop in Python 3

[日本語](README_ja.md)

`supertext.py` is a console module for porting character-based games from old personal computers with 40x25 displays. It can show your own 8x8-dot characters on the screen.

curses cannot reproduce the graphic characters of those machines, so I made this module together with a character editor.

## Requirements

- Python 3
- pygame and numpy

```
$ pip install pygame numpy
```

Supertext opens its own 640x400 window through pygame, so it needs a graphical desktop.

## Getting started

```
$ ./supertext.py
```

This shows a table of all available characters. Press `q` to quit. There are 256 characters, from 0x00 to 0xFF, and you can edit them with `charactereditor.py`.

To use Supertext in your own program, put `supertext.py` and `chars.txt` in the same directory as the program, and run it from there:

```python
import supertext as st

st.setscreen("My Game")
st.color((0, 255, 0))
st.locate(10, 12)
st.putstr("HELLO, SUPERTEXT!")
st.refresh()

while not st.getkey('q'):
    st.sleep(0.02)
st.quitsupertext()
```

### Character pattern file

Supertext reads its character patterns from `chars.txt` in the current directory. To use a file somewhere else, change the variable `path_to_chars` in `supertext.py`, or set it before calling `setscreen()`:

```python
st.path_to_chars = "/path/to/chars.txt"
```

## Functions

Coordinates start at (0,0) in the top left corner. `x` ranges from 0 to 39 and `y` from 0 to 24. Colors are `(r,g,b)` tuples with values from 0 to 255.

### Screen

| Function | Description |
|---|---|
| `setscreen(title)` | Initializes Supertext and opens the window with the given title. Also loads the character patterns from the file. |
| `refresh()` | Updates the display. Changes to the screen are not visible until you call this. |
| `clearscreen()` | Clears the screen and the virtual VRAM. |
| `quitsupertext()` | Shuts down Supertext. |

### Output

| Function | Description |
|---|---|
| `locate(x,y)` | Moves the cursor to (x,y). |
| `color((r,g,b))` | Sets the character color. |
| `bgcolor((r,g,b))` | Sets the background color. |
| `putstr(str)` | Prints the string `str` at the cursor. |
| `putchar(char)` | Prints the character `char` at the cursor. |
| `scrollup(x,y,w,h)` | Scrolls up the area of width `w` and height `h` whose top left corner is (x,y). |
| `scrolldown(x,y,w,h)` | Scrolls down the area of width `w` and height `h` whose top left corner is (x,y). |

The two scroll functions also move the cursor and refresh the display.

### Virtual VRAM

| Function | Description |
|---|---|
| `peek(x,y)` | Returns the character at (x,y) in the virtual VRAM. The result is a one-character string; use `ord()` to get its code. |
| `poke(x,y,c)` | Writes the character `c` to (x,y) in the virtual VRAM and draws it at the same place on the screen. The cursor does not move. |

### Keyboard and timing

| Function | Description |
|---|---|
| `getkey(k)` | Returns 1 if the key `k` is being held down, and 0 if not. |
| `getkeys()` | Returns the keyboard state as a dictionary. For example, `{'k':1,'e':0,'y':0}` means that `k` is held down and `e` and `y` are not. |
| `sleep(t)` | Pauses the program while still processing key input, which prevents missed key events and key repeat problems. `t` is a float, usually between 0 and 3. |

`getkey()` differs from an ordinary getkey function: it tells you whether one particular key is down, and it does not wait for input. For example, `while not getkey('q'): ...` loops until `q` is pressed.

Key names are those of pygame. Besides single characters, `'space'`, `'escape'` and `'return'` are available from the start. Other keys, such as `'left'`, are added to the dictionary when they are first pressed, so read them with `getkeys().get('left', 0)`.

The argument of `sleep()` is a relative value, not exact seconds. Adjust it to suit your game.

## How the virtual VRAM works

- Clearing the screen fills the virtual VRAM with `chr(0)`.
- Printing a character stores it at the cursor position.
- Printing a space (`' '`) stores `chr(0)`, so you can test for an empty cell with `peek(x,y) == chr(0)`.
- `'\n'` is a special code. It only moves the cursor to the start of the next line and stores nothing.

## Character editor

`charactereditor.py` edits the character pattern file. Each character is 8x8 dots. See [README_charactereditor_en.md](README_charactereditor_en.md) for details.

```
$ ./charactereditor.py [chars.txt]
```

If you omit the file name, it edits `chars.txt` in the current directory. If the file does not exist, you start with blank characters.

Choose a character in the table on the right, then draw in the grid on the left. Changes go straight into that character. An orange mark in the table shows a character with unsaved changes.

| Mouse | Action |
|---|---|
| Left drag | Draw dots. Starting on a lit dot erases instead |
| Right drag | Erase dots |
| Click in the table | Choose a character |
| Wheel | Previous or next character |

| Key | Action |
|---|---|
| Arrow keys, Space | Move the dot cursor, toggle the dot |
| Shift+arrow keys | Shift the pattern by one dot, wrapping around |
| PageUp, PageDown | Previous or next character |
| `h`, `v` | Flip horizontally, vertically |
| `r` | Rotate 90 degrees clockwise |
| `i` | Invert |
| `c` | Clear |
| `u` | Return the character to its last saved pattern |
| Ctrl+C, Ctrl+X, Ctrl+V | Copy, cut, paste the pattern |
| Ctrl+Z, Ctrl+Y | Undo, redo |
| `l` | Choose a character by typing it |
| `s` | Copy the pattern to another character and move there |
| `w`, Ctrl+S | Write to the file |
| `q` | Quit. It asks first if there are unsaved changes |

After you press `l` or `s`, type the character, or its code as two hexadecimal digits, in the window and press Enter.

## Screen editor

`screeneditor.py` is a layout editor for 40x25 screens, controlled with the mouse and keyboard. It exports screens as Python modules that you can display with Supertext. See [README_screeneditor_en.md](README_screeneditor_en.md) for details.
