#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Block Puzzle — 俄罗斯方块拼图
Mouse-driven drag & drop block puzzle game built with Pygame.
"""

import pygame
import random
import json
import os
import sys

# ── Constants ────────────────────────────────────────────────────────────────
WIDTH = 600
HEIGHT = 800
CELL = 56
BOARD_N = 8
BOARD_PX = BOARD_N * CELL
BOARD_LEFT = (WIDTH - BOARD_PX) // 2
BOARD_TOP = 90

SLOTS_Y = 580
SLOT_CENTERS = [130, 300, 470]

FPS = 60

COLORS = [
    (255, 100, 100),   # 0 Red
    (100, 200, 255),   # 1 Light Blue
    (255, 240, 60),    # 2 Yellow
    (80, 230, 100),    # 3 Green
    (255, 160, 40),    # 4 Orange
    (200, 110, 255),   # 5 Purple
    (255, 100, 200),   # 6 Pink
    (80, 220, 220),    # 7 Cyan
]

PIECE_SHAPES = [
    [[1]],
    [[1, 1]],
    [[1], [1]],
    [[1, 1], [1, 1]],
    [[1, 1, 1]],
    [[1], [1], [1]],
    [[1, 1, 1], [1, 0, 0]],
    [[1, 1, 1], [0, 0, 1]],
    [[1, 0, 0], [1, 1, 1]],
    [[0, 0, 1], [1, 1, 1]],
    [[1, 1], [1, 0]],
    [[1, 1], [0, 1]],
    [[1, 0], [1, 1]],
    [[0, 1], [1, 1]],
    [[1, 1, 1], [0, 1, 0]],
    [[1, 0], [1, 1], [0, 1]],
    [[0, 1], [1, 1], [1, 0]],
    [[1, 1, 1], [1, 1, 1]],
    [[1, 1, 1], [1, 0, 1]],
    [[1, 0, 0], [1, 1, 0], [0, 1, 0]],
]

BG = (22, 24, 32)
GRID_BG = (28, 30, 40)
CELL_EMPTY = (36, 38, 50)
CELL_BORDER = (50, 52, 66)
SLOT_BG = (32, 34, 46)
SLOT_BORDER = (50, 52, 68)
TEXT_WHITE = (235, 235, 245)
TEXT_GRAY = (160, 162, 175)
HIGHSCORE_FILE = "block_puzzle_highscore.json"


# ── Piece ─────────────────────────────────────────────────────────────────────
class Piece:
    """A draggable block piece with full position tracking."""

    def __init__(self, matrix, slot_idx, color_idx):
        self.matrix = [row[:] for row in matrix]
        self.color_idx = color_idx
        self.rows = len(matrix)
        self.cols = len(matrix[0])

        cx = SLOT_CENTERS[slot_idx]
        ox = cx - (self.cols * CELL) // 2
        oy = SLOTS_Y
        self.origin_pos = (ox, oy)
        self.current_pos = (ox, oy)
        self.is_dragging = False
        self.drag_offset = (0, 0)
        self.slot_idx = slot_idx

    # ── helpers ──────────────────────────────────────────────────────────
    def rect(self):
        return pygame.Rect(self.current_pos[0], self.current_pos[1],
                           self.cols * CELL, self.rows * CELL)

    def contains(self, pt):
        return self.rect().collidepoint(pt)

    def reset_to_slot(self):
        self.current_pos = self.origin_pos
        self.is_dragging = False

    def snap_to_origin(self):
        self.current_pos = self.origin_pos

    # ── draw ─────────────────────────────────────────────────────────────
    def draw(self, surf, alpha=255):
        base = COLORS[self.color_idx]
        highlight = tuple(min(v + 55, 255) for v in base)
        shadow = tuple(max(v - 40, 0) for v in base)

        for r in range(self.rows):
            for c in range(self.cols):
                if not self.matrix[r][c]:
                    continue
                x = int(self.current_pos[0]) + c * CELL
                y = int(self.current_pos[1]) + r * CELL

                if alpha < 255:
                    # ghost / preview: draw with alpha surface
                    pass

                # main fill
                rect = pygame.Rect(x + 1, y + 1, CELL - 2, CELL - 2)
                pygame.draw.rect(surf, base, rect, border_radius=5)

                # highlight top-left
                hl = pygame.Rect(x + 2, y + 2, CELL - 4, 6)
                pygame.draw.rect(surf, highlight, hl, border_radius=3)
                hl2 = pygame.Rect(x + 2, y + 2, 6, CELL - 4)
                pygame.draw.rect(surf, highlight, hl2, border_radius=3)

                # shadow bottom-right
                sh = pygame.Rect(x + 2, y + CELL - 8, CELL - 4, 6)
                pygame.draw.rect(surf, shadow, sh, border_radius=3)
                sh2 = pygame.Rect(x + CELL - 8, y + 2, 6, CELL - 4)
                pygame.draw.rect(surf, shadow, sh2, border_radius=3)

    def draw_ghost(self, surf, snap_r, snap_c, valid):
        """Draw a semi-transparent preview of where the piece would snap."""
        ghost_x = BOARD_LEFT + snap_c * CELL
        ghost_y = BOARD_TOP + snap_r * CELL
        base = COLORS[self.color_idx]

        if valid:
            clr = (*base, 80)
        else:
            clr = (255, 60, 60, 60)

        ghost_surf = pygame.Surface((self.cols * CELL, self.rows * CELL),
                                    pygame.SRCALPHA)

        for r in range(self.rows):
            for c in range(self.cols):
                if not self.matrix[r][c]:
                    continue
                x = c * CELL + 1
                y = r * CELL + 1
                rect = pygame.Rect(x, y, CELL - 2, CELL - 2)
                pygame.draw.rect(ghost_surf, clr, rect, border_radius=5)
                if not valid:
                    # red X
                    pad = 6
                    pygame.draw.line(ghost_surf, (255, 40, 40, 100),
                                     (x + pad, y + pad),
                                     (x + CELL - pad, y + CELL - pad), 3)
                    pygame.draw.line(ghost_surf, (255, 40, 40, 100),
                                     (x + CELL - pad, y + pad),
                                     (x + pad, y + CELL - pad), 3)

        surf.blit(ghost_surf, (ghost_x, ghost_y))


# ── Game ─────────────────────────────────────────────────────────────────────
class Game:
    """Main game state and logic."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Block Puzzle")
        self.clock = pygame.time.Clock()

        self.font_large = pygame.font.SysFont("Segoe UI", 32, bold=True)
        self.font_med = pygame.font.SysFont("Segoe UI", 22)
        self.font_small = pygame.font.SysFont("Segoe UI", 18)
        self.font_title = pygame.font.SysFont("Segoe UI", 48, bold=True)

        self.grid = [[0] * BOARD_N for _ in range(BOARD_N)]
        self.score = 0
        self.high_score = self._load_highscore()
        self.active_pieces = []
        self.drag_idx = -1
        self.game_over = False

        self._refill_pieces()

    # ── high score persistence ───────────────────────────────────────────
    def _load_highscore(self):
        try:
            with open(HIGHSCORE_FILE) as f:
                return json.load(f).get("high_score", 0)
        except (FileNotFoundError, json.JSONDecodeError):
            return 0

    def _save_highscore(self):
        try:
            with open(HIGHSCORE_FILE, "w") as f:
                json.dump({"high_score": self.high_score}, f)
        except OSError:
            pass

    # ── piece lifecycle ──────────────────────────────────────────────────
    def _refill_pieces(self):
        self.active_pieces = []
        for i in range(3):
            shape = random.choice(PIECE_SHAPES)
            ci = random.randrange(len(COLORS))
            self.active_pieces.append(Piece(shape, i, ci))

    # ── grid queries ─────────────────────────────────────────────────────
    def _snap_pos(self, piece):
        """Return (grid_row, grid_col) the piece snaps to at its current pixel pos."""
        c = round((piece.current_pos[0] - BOARD_LEFT) / CELL)
        r = round((piece.current_pos[1] - BOARD_TOP) / CELL)
        return r, c

    def _can_place(self, piece, gr, gc):
        for r in range(piece.rows):
            for c in range(piece.cols):
                if not piece.matrix[r][c]:
                    continue
                nr, nc = gr + r, gc + c
                if not (0 <= nr < BOARD_N and 0 <= nc < BOARD_N):
                    return False
                if self.grid[nr][nc] != 0:
                    return False
        return True

    def _place_on_grid(self, piece, gr, gc):
        for r in range(piece.rows):
            for c in range(piece.cols):
                if piece.matrix[r][c]:
                    self.grid[gr + r][gc + c] = piece.color_idx + 1

    def _check_clear(self):
        """Simultaneous line clear for rows and columns."""
        full_rows = [r for r in range(BOARD_N)
                     if all(self.grid[r][c] != 0 for c in range(BOARD_N))]
        full_cols = [c for c in range(BOARD_N)
                     if all(self.grid[r][c] != 0 for r in range(BOARD_N))]

        cleared = len(full_rows) + len(full_cols)
        if cleared == 0:
            return

        for r in full_rows:
            self.grid[r] = [0] * BOARD_N
        for c in full_cols:
            for r in range(BOARD_N):
                self.grid[r][c] = 0

        self.score += cleared * 10
        if self.score > self.high_score:
            self.high_score = self.score
            self._save_highscore()

    def _check_gameover(self):
        """Return True if no active piece can be placed anywhere on the board."""
        for piece in self.active_pieces:
            if piece is None:
                continue
            for gr in range(BOARD_N):
                for gc in range(BOARD_N):
                    if self._can_place(piece, gr, gc):
                        return False
        return True

    # ── input handlers ───────────────────────────────────────────────────
    def handle_mousedown(self, pos, btn):
        if btn != 1:
            return

        if self.game_over:
            self._restart()
            return

        # check from front-most (last index) backward
        for i in range(len(self.active_pieces) - 1, -1, -1):
            p = self.active_pieces[i]
            if p is None or not p.contains(pos):
                continue
            # stop any previous drag
            if self.drag_idx >= 0 and self.drag_idx != i:
                old = self.active_pieces[self.drag_idx]
                if old:
                    old.reset_to_slot()
            p.is_dragging = True
            p.drag_offset = (pos[0] - p.current_pos[0],
                             pos[1] - p.current_pos[1])
            self.drag_idx = i
            return

    def handle_mousemotion(self, pos):
        if self.drag_idx < 0:
            return
        p = self.active_pieces[self.drag_idx]
        if p and p.is_dragging:
            p.current_pos = (pos[0] - p.drag_offset[0],
                             pos[1] - p.drag_offset[1])

    def handle_mouseup(self, pos, btn):
        if btn != 1:
            return
        if self.drag_idx < 0:
            return
        p = self.active_pieces[self.drag_idx]
        if p is None or not p.is_dragging:
            self.drag_idx = -1
            return

        p.is_dragging = False

        gr, gc = self._snap_pos(p)

        if self._can_place(p, gr, gc):
            self._place_on_grid(p, gr, gc)
            self._check_clear()
            self.active_pieces[self.drag_idx] = None

            # refill when all three placed
            if all(pp is None for pp in self.active_pieces):
                self._refill_pieces()
                if self._check_gameover():
                    self.game_over = True
                    if self.score > self.high_score:
                        self.high_score = self.score
                        self._save_highscore()
        else:
            p.snap_to_origin()

        self.drag_idx = -1

    # ── restart ───────────────────────────────────────────────────────────
    def _restart(self):
        self.grid = [[0] * BOARD_N for _ in range(BOARD_N)]
        self.score = 0
        self.game_over = False
        self.drag_idx = -1
        self._refill_pieces()

    # ── rendering ─────────────────────────────────────────────────────────
    def _draw_board(self):
        # board background
        brd = pygame.Rect(BOARD_LEFT, BOARD_TOP, BOARD_PX, BOARD_PX)
        pygame.draw.rect(self.screen, GRID_BG, brd, border_radius=6)
        pygame.draw.rect(self.screen, CELL_BORDER, brd, 2, border_radius=6)

        # cells
        for r in range(BOARD_N):
            for c in range(BOARD_N):
                x = BOARD_LEFT + c * CELL
                y = BOARD_TOP + r * CELL
                cell_r = pygame.Rect(x + 1, y + 1, CELL - 2, CELL - 2)
                v = self.grid[r][c]
                if v != 0:
                    color = COLORS[(v - 1) % len(COLORS)]
                else:
                    color = CELL_EMPTY
                pygame.draw.rect(self.screen, color, cell_r, border_radius=4)

        # grid lines (thin, over cells)
        for i in range(BOARD_N + 1):
            x = BOARD_LEFT + i * CELL
            pygame.draw.line(self.screen, CELL_BORDER, (x, BOARD_TOP),
                             (x, BOARD_TOP + BOARD_PX), 1)
            y = BOARD_TOP + i * CELL
            pygame.draw.line(self.screen, CELL_BORDER, (BOARD_LEFT, y),
                             (BOARD_LEFT + BOARD_PX, y), 1)

    def _draw_slots(self):
        slot_h = 4 * CELL  # high enough for any piece
        for cx in SLOT_CENTERS:
            sr = pygame.Rect(cx - 100, SLOTS_Y - 8, 200, slot_h)
            pygame.draw.rect(self.screen, SLOT_BG, sr, border_radius=10)
            pygame.draw.rect(self.screen, SLOT_BORDER, sr, 2, border_radius=10)

    def _draw_ui(self):
        # score
        s = self.font_large.render(f"{self.score}", True, TEXT_WHITE)
        self.screen.blit(s, (20, 18))
        lbl_s = self.font_small.render("SCORE", True, TEXT_GRAY)
        self.screen.blit(lbl_s, (20, 52))

        # high score
        hs = self.font_med.render(f"{self.high_score}", True, TEXT_GRAY)
        hx = WIDTH - 20 - hs.get_width()
        self.screen.blit(hs, (hx, 22))
        lbl_hs = self.font_small.render("BEST", True, TEXT_GRAY)
        lx = WIDTH - 20 - lbl_hs.get_width()
        self.screen.blit(lbl_hs, (lx, 48))

    def _draw_gameover_overlay(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))

        title = self.font_title.render("GAME OVER", True, (255, 80, 80))
        tx = (WIDTH - title.get_width()) // 2
        self.screen.blit(title, (tx, HEIGHT // 2 - 80))

        sc = self.font_large.render(f"Score: {self.score}", True, TEXT_WHITE)
        sx = (WIDTH - sc.get_width()) // 2
        self.screen.blit(sc, (sx, HEIGHT // 2 - 20))

        if self.score == self.high_score and self.score > 0:
            best = self.font_med.render("New Best!", True, (255, 220, 50))
            bx = (WIDTH - best.get_width()) // 2
            self.screen.blit(best, (bx, HEIGHT // 2 + 20))

        prompt = self.font_med.render("Click to restart", True, TEXT_GRAY)
        px = (WIDTH - prompt.get_width()) // 2
        self.screen.blit(prompt, (px, HEIGHT // 2 + 70))

    # ── ghost preview ─────────────────────────────────────────────────────
    def _maybe_draw_ghost(self):
        if self.drag_idx < 0:
            return
        p = self.active_pieces[self.drag_idx]
        if p is None or not p.is_dragging:
            return

        piece_rect = p.rect()
        board_rect = pygame.Rect(BOARD_LEFT - CELL, BOARD_TOP - CELL,
                                 BOARD_PX + 2 * CELL, BOARD_PX + 2 * CELL)
        if not piece_rect.colliderect(board_rect):
            return

        gr, gc = self._snap_pos(p)
        valid = self._can_place(p, gr, gc)
        p.draw_ghost(self.screen, gr, gc, valid)

    # ── main draw ────────────────────────────────────────────────────────
    def _draw(self):
        self.screen.fill(BG)
        self._draw_ui()
        self._draw_board()
        self._draw_slots()

        # draw non-dragged pieces
        for i, p in enumerate(self.active_pieces):
            if p and i != self.drag_idx:
                p.draw(self.screen)

        # ghost preview
        self._maybe_draw_ghost()

        # draw dragged piece on top
        if self.drag_idx >= 0:
            p = self.active_pieces[self.drag_idx]
            if p:
                p.draw(self.screen)

        if self.game_over:
            self._draw_gameover_overlay()

        pygame.display.flip()

    # ── main loop ─────────────────────────────────────────────────────────
    def run(self):
        while True:
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif ev.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_mousedown(ev.pos, ev.button)
                elif ev.type == pygame.MOUSEMOTION:
                    self.handle_mousemotion(ev.pos)
                elif ev.type == pygame.MOUSEBUTTONUP:
                    self.handle_mouseup(ev.pos, ev.button)

            self._draw()
            self.clock.tick(FPS)


if __name__ == "__main__":
    Game().run()
