#!/usr/bin/env python3
"""Supertext Character Editor : supertext用 キャラクタエディタ

使い方: ./charactereditor.py [chars.txt]
"""
import os
import re
import sys

import numpy as np
import pygame
from pygame.locals import *

SIZE = 8                            # 1文字は8x8ドット
BLANK = (0,) * (SIZE * SIZE)
WHITE, BLACK = (255, 255, 255), (0, 0, 0)
GRAY, YELLOW = (130, 130, 140), (255, 200, 0)

# 画面部品の配置
DOT = 40
CANVAS = pygame.Rect(8, 46, DOT * SIZE, DOT * SIZE)
PCELL = 20
TABLE = pygame.Rect(CANVAS.right + 36, 46, PCELL * 16, PCELL * 16)
PREVIEW = pygame.Rect(TABLE.right + 16, 46, 96, 96)
BUTTONS_Y = CANVAS.bottom + 12
WINDOW = (PREVIEW.right + 8, BUTTONS_Y + 3 * 28 + 48)


# ---------------------------------------------------------------- データ処理

def load_chars(path):
    """キャラクタファイルを読む。形式が違うときはValueError"""
    data = np.loadtxt(path, ndmin=2)
    if data.shape != (256, SIZE * SIZE):
        raise ValueError("256行x64列のファイルを指定してください")
    return [tuple(int(v != 0) for v in row) for row in data]


def dump_chars(chars):
    return "".join(" ".join(map(str, p)) + "\n" for p in chars)


def parse_code(s):
    """1文字、または2桁の16進数を文字コードにする。読めないときはNone"""
    if len(s) == 1:
        return ord(s) if ord(s) < 256 else None
    m = re.fullmatch(r"(?:0[xX])?([0-9a-fA-F]{2})", s.strip())
    return int(m.group(1), 16) if m else None


def remap(p, src):
    """(x,y)のドットをsrc(x,y)の位置から取った新しいパターンを作る"""
    out = []
    for y in range(SIZE):
        for x in range(SIZE):
            sx, sy = src(x, y)
            out.append(p[sy % SIZE * SIZE + sx % SIZE])
    return tuple(out)


def flip_h(p):
    return remap(p, lambda x, y: (SIZE - 1 - x, y))


def flip_v(p):
    return remap(p, lambda x, y: (x, SIZE - 1 - y))


def rotate(p):
    """右に90度回す"""
    return remap(p, lambda x, y: (y, SIZE - 1 - x))


def invert(p):
    return tuple(1 - v for v in p)


def shift(p, dx, dy):
    """1ドットずらす。はみ出した分は反対側に出る"""
    return remap(p, lambda x, y: (x - dx, y - dy))


def line_dots(a, b):
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
    return [(round(a[0] + (b[0] - a[0]) * i / n),
             round(a[1] + (b[1] - a[1]) * i / n)) for i in range(n + 1)]


# ---------------------------------------------------------------- エディタ

class Editor:
    def __init__(self, path):
        self.path = path
        exists = os.path.exists(path)
        self.chars = load_chars(path) if exists else [BLANK] * 256
        self.saved = self.chars[:]
        self.code = 0x41
        self.cur = (0, 0)
        self.undo, self.redo = [], []   # (文字コード, 変更前, 変更後)
        self.clip = None
        self.drag = None            # ドラッグ中: [ボタン, 塗る値, 直前のドット, 開始時]
        self.prompt = None          # [見出し, 入力文字列, 実行する関数]
        self.asking_quit = False
        self.held = set()
        self.running = True
        self.message = ("右の表で文字を選び、左の枠にドラッグで描きます。" if exists
                        else "%s を新しく作ります。" % path)

        self.screen = pygame.display.set_mode(WINDOW)
        pygame.key.set_repeat(350, 50)
        self.font = pygame.font.SysFont(
            "ipagothic,ipaexgothic,ipa,ipaex,notosanscjkjp,takaogothic,"
            "vlgothic,hiraginosans,msgothic,yugothic,meiryo", 14)
        self.make_buttons()

    def make_buttons(self):
        items = [
            ("左右反転 H", lambda: self.apply(flip_h)),
            ("上下反転 V", lambda: self.apply(flip_v)),
            ("右回転 R", lambda: self.apply(rotate)),
            ("白黒反転 I", lambda: self.apply(invert)),
            ("クリア C", self.clear),
            ("保存時に戻す U", self.revert),
            ("← ずらす", lambda: self.move_pattern(-1, 0)),
            ("→ ずらす", lambda: self.move_pattern(1, 0)),
            ("↑ ずらす", lambda: self.move_pattern(0, -1)),
            ("↓ ずらす", lambda: self.move_pattern(0, 1)),
            ("コピー ^C", self.copy),
            ("貼り付け ^V", self.paste),
            ("元に戻す ^Z", self.do_undo),
            ("やり直し ^Y", self.do_redo),
            ("文字を選ぶ L", self.ask_load),
            ("別の文字へ S", self.ask_store),
            ("ファイル保存 W", self.save),
            ("終了 Q", self.quit)]
        w = (WINDOW[0] - 16) // 6
        self.buttons = [
            (pygame.Rect(8 + i % 6 * w, BUTTONS_Y + i // 6 * 28, w - 4, 24),
             label, func) for i, (label, func) in enumerate(items)]

    # ---- 編集

    @property
    def pattern(self):
        return self.chars[self.code]

    def commit(self, code, before):
        """beforeからの変更を1回の「元に戻す」にする"""
        after = self.chars[code]
        if after != before:
            self.undo.append((code, before, after))
            del self.undo[:-1000]
            self.redo.clear()

    def replace(self, code, pattern):
        before = self.chars[code]
        self.chars[code] = pattern
        self.commit(code, before)

    def apply(self, func):
        self.replace(self.code, func(self.pattern))

    def move_pattern(self, dx, dy):
        self.apply(lambda p: shift(p, dx, dy))

    def clear(self):
        self.replace(self.code, BLANK)

    def revert(self):
        self.replace(self.code, self.saved[self.code])

    def set_dot(self, x, y, v):
        p = list(self.pattern)
        p[y * SIZE + x] = v
        self.chars[self.code] = tuple(p)

    def toggle_dot(self):
        x, y = self.cur
        before = self.pattern
        self.set_dot(x, y, 1 - before[y * SIZE + x])
        self.commit(self.code, before)

    def do_undo(self):
        if self.undo:
            item = self.undo.pop()
            self.redo.append(item)
            self.code = item[0]
            self.chars[self.code] = item[1]

    def do_redo(self):
        if self.redo:
            item = self.redo.pop()
            self.undo.append(item)
            self.code = item[0]
            self.chars[self.code] = item[2]

    def copy(self):
        self.clip = self.pattern
        self.message = "0x%02X をコピーしました。" % self.code

    def paste(self):
        if self.clip:
            self.replace(self.code, self.clip)
        else:
            self.message = "先にCtrl+Cでコピーしてください。"

    # ---- 文字の選択とファイル

    def with_code(self, func):
        def run(s):
            code = parse_code(s)
            if code is None:
                self.message = "1文字、または41のように2桁の16進数で入力してください。"
            else:
                func(code)
        return run

    def ask_load(self):
        self.prompt = ["選ぶ文字(1文字か16進2桁)", "", self.with_code(self.select)]

    def ask_store(self):
        self.prompt = ["書き込み先(1文字か16進2桁)", "", self.with_code(self.store)]

    def select(self, code):
        self.code = code % 256

    def store(self, code):
        """今のパターンを別の文字に複製して、そこへ移る"""
        self.message = "0x%02X を 0x%02X に複製しました。" % (self.code, code)
        self.replace(code, self.pattern)
        self.code = code

    def save(self):
        try:
            with open(self.path, "w", encoding="ascii") as f:
                f.write(dump_chars(self.chars))
        except OSError as e:
            self.message = "書き込みエラー: %s" % e
            return False
        self.saved = self.chars[:]
        self.message = "%s に保存しました。" % self.path
        return True

    def quit(self):
        if self.chars == self.saved:
            self.running = False
        else:
            self.asking_quit = True

    # ---- イベント

    @staticmethod
    def dot_at(pos):
        x, y = (pos[0] - CANVAS.x) // DOT, (pos[1] - CANVAS.y) // DOT
        return min(max(x, 0), SIZE - 1), min(max(y, 0), SIZE - 1)

    def handle(self, ev):
        if ev.type == KEYDOWN:
            # 押し続けて繰り返すのは移動と文字消去だけにする
            repeated = ev.key in self.held
            self.held.add(ev.key)
            if repeated and ev.key not in (K_LEFT, K_RIGHT, K_UP, K_DOWN,
                                           K_PAGEUP, K_PAGEDOWN, K_BACKSPACE):
                return
        elif ev.type == KEYUP:
            self.held.discard(ev.key)

        if ev.type == QUIT:
            self.end_drag()
            self.prompt = None
            self.quit()
        elif self.drag:
            if ev.type == MOUSEMOTION:
                self.move_drag(self.dot_at(ev.pos))
            elif ev.type == MOUSEBUTTONUP and ev.button == self.drag[0]:
                self.end_drag()
            elif ev.type == KEYDOWN and ev.key == K_ESCAPE:
                self.chars[self.code] = self.drag[3]
                self.drag = None
        elif self.asking_quit:
            if ev.type == KEYDOWN:
                self.quit_key(ev.key)
        elif self.prompt:
            if ev.type == KEYDOWN:
                self.prompt_key(ev)
        elif ev.type == KEYDOWN:
            self.key(ev)
        elif ev.type == MOUSEBUTTONDOWN and ev.button in (1, 3):
            self.click(ev.pos, ev.button)
        elif ev.type == MOUSEWHEEL:
            self.select(self.code - ev.y)

    def quit_key(self, k):
        if k == K_y:
            self.asking_quit = False
            self.running = not self.save()
        elif k == K_n:
            self.running = False
        elif k == K_ESCAPE:
            self.asking_quit = False

    def prompt_key(self, ev):
        if ev.key == K_ESCAPE:
            self.prompt = None
        elif ev.key in (K_RETURN, K_KP_ENTER):
            _, text, func = self.prompt
            self.prompt = None
            if text:
                func(text)
        elif ev.key == K_BACKSPACE:
            self.prompt[1] = self.prompt[1][:-1]
        elif ev.unicode and ev.unicode.isprintable() and not ev.mod & KMOD_CTRL:
            self.prompt[1] += ev.unicode

    def click(self, pos, button):
        if CANVAS.collidepoint(pos):
            x, y = self.dot_at(pos)
            # 左: 最初のドットを反転した値で描く  右: 消す
            v = 1 - self.pattern[y * SIZE + x] if button == 1 else 0
            self.drag = [button, v, (x, y), self.pattern]
            self.move_drag((x, y))
        elif button == 1 and TABLE.collidepoint(pos):
            self.select((pos[1] - TABLE.y) // PCELL * 16
                        + (pos[0] - TABLE.x) // PCELL)
        elif button == 1:
            for r, _, func in self.buttons:
                if r.collidepoint(pos):
                    func()
                    break

    def move_drag(self, dot):
        for x, y in line_dots(self.drag[2], dot):
            self.set_dot(x, y, self.drag[1])
        self.drag[2] = self.cur = dot

    def end_drag(self):
        if self.drag:
            before = self.drag[3]
            self.drag = None
            self.commit(self.code, before)

    def key(self, ev):
        k = ev.key
        if ev.mod & KMOD_CTRL:
            if k == K_z and ev.mod & KMOD_SHIFT:
                k = K_y
            func = {K_z: self.do_undo, K_y: self.do_redo, K_c: self.copy,
                    K_v: self.paste, K_s: self.save, K_q: self.quit}.get(k)
            if k == K_x:
                self.copy()
                self.clear()
            elif func:
                func()
        elif k in (K_LEFT, K_RIGHT, K_UP, K_DOWN):
            dx = (k == K_RIGHT) - (k == K_LEFT)
            dy = (k == K_DOWN) - (k == K_UP)
            if ev.mod & KMOD_SHIFT:
                self.move_pattern(dx, dy)
            else:
                self.cur = ((self.cur[0] + dx) % SIZE, (self.cur[1] + dy) % SIZE)
        else:
            func = {K_SPACE: self.toggle_dot,
                    K_PAGEUP: lambda: self.select(self.code - 1),
                    K_PAGEDOWN: lambda: self.select(self.code + 1),
                    K_h: lambda: self.apply(flip_h),
                    K_v: lambda: self.apply(flip_v),
                    K_r: lambda: self.apply(rotate),
                    K_i: lambda: self.apply(invert),
                    K_c: self.clear, K_u: self.revert, K_l: self.ask_load,
                    K_s: self.ask_store, K_w: self.save, K_q: self.quit}.get(k)
            if func:
                func()

    # ---- 描画

    def label(self, text, x, y, color=(220, 220, 220)):
        self.screen.blit(self.font.render(text, True, color), (x, y))

    def draw_glyph(self, p, x, y, scale):
        self.screen.fill(BLACK, (x, y, SIZE * scale, SIZE * scale))
        for i, v in enumerate(p):
            if v:
                self.screen.fill(WHITE, (x + i % SIZE * scale,
                                         y + i // SIZE * scale, scale, scale))

    def draw(self):
        scr = self.screen
        scr.fill((48, 48, 56))
        code = self.code
        name = " '%s'" % chr(code) if 0x20 < code < 0x7f else ""
        self.label("0x%02X (%d)%s" % (code, code, name), CANVAS.x, 8)
        self.draw_glyph(self.pattern, CANVAS.x, CANVAS.y, DOT)
        for i in range(SIZE + 1):
            c = (0, 200, 0) if i % 4 == 0 else (0, 100, 0)
            x, y = CANVAS.x + i * DOT, CANVAS.y + i * DOT
            pygame.draw.line(scr, c, (x, CANVAS.y), (x, CANVAS.bottom))
            pygame.draw.line(scr, c, (CANVAS.x, y), (CANVAS.right, y))
        pygame.draw.rect(scr, (255, 80, 80),
                         (CANVAS.x + self.cur[0] * DOT, CANVAS.y + self.cur[1] * DOT,
                          DOT + 1, DOT + 1), 2)

        self.label("キャラクタ表 (橙の印は未保存)", TABLE.x, 8)
        for i in range(16):
            self.label("%X" % i, TABLE.x + i * PCELL + 6, TABLE.y - 17, GRAY)
            self.label("%X" % i, TABLE.x - 14, TABLE.y + i * PCELL + 3, GRAY)
        for c, p in enumerate(self.chars):
            x = TABLE.x + c % 16 * PCELL
            y = TABLE.y + c // 16 * PCELL
            self.draw_glyph(p, x + 2, y + 2, 2)
            if p != self.saved[c]:
                scr.fill((255, 128, 0), (x + 14, y + 14, 5, 5))
            if c == code:
                pygame.draw.rect(scr, YELLOW, (x, y, PCELL, PCELL), 2)

        self.label("並べた表示", PREVIEW.x, 24)
        for i in range(9):
            self.draw_glyph(self.pattern, PREVIEW.x + i % 3 * 32,
                            PREVIEW.y + i // 3 * 32, 4)
        self.label("実寸", PREVIEW.x, PREVIEW.bottom + 14)
        self.draw_glyph(self.pattern, PREVIEW.x + 40, PREVIEW.bottom + 14, 2)
        if self.clip:
            self.label("コピー中", PREVIEW.x, PREVIEW.bottom + 48)
            self.draw_glyph(self.clip, PREVIEW.x, PREVIEW.bottom + 68, 4)

        for r, text, _ in self.buttons:
            pygame.draw.rect(scr, (76, 76, 88), r, border_radius=3)
            t = self.font.render(text, True, WHITE)
            scr.blit(t, t.get_rect(center=r.center))

        self.label(self.path + (" *" if self.chars != self.saved else ""),
                   8, WINDOW[1] - 42)
        if self.asking_quit:
            self.label("未保存の変更があります。 Y:保存して終了  N:保存せず終了  Esc:続ける",
                       8, WINDOW[1] - 21, (255, 220, 100))
        elif self.prompt:
            self.label("%s: %s_   Enter:決定 Esc:取消" % tuple(self.prompt[:2]),
                       8, WINDOW[1] - 21, (255, 220, 100))
        else:
            self.label(self.message, 8, WINDOW[1] - 21, (150, 220, 150))
        pygame.display.flip()

    def run(self):
        while self.running:
            self.draw()
            self.handle(pygame.event.wait())
            for ev in pygame.event.get():
                if self.running:
                    self.handle(ev)


def main():
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__.strip())
        return
    pygame.init()
    pygame.display.set_caption("Supertext Character Editor")
    try:
        editor = Editor(sys.argv[1] if len(sys.argv) > 1 else "chars.txt")
    except (OSError, ValueError) as e:
        sys.exit("キャラクタファイルを確認してください: %s" % e)
    editor.run()
    pygame.quit()


if __name__ == '__main__':
    main()
