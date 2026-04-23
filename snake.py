#!/usr/bin/env python3
"""Snake game for macOS terminal. Run with: python3 snake.py"""

import curses
import random
import time

# Directions
UP    = (-1,  0)
DOWN  = ( 1,  0)
LEFT  = ( 0, -1)
RIGHT = ( 0,  1)

KEY_TO_DIR = {
    curses.KEY_UP:    UP,
    curses.KEY_DOWN:  DOWN,
    curses.KEY_LEFT:  LEFT,
    curses.KEY_RIGHT: RIGHT,
    ord('w'): UP,
    ord('s'): DOWN,
    ord('a'): LEFT,
    ord('d'): RIGHT,
}

OPPOSITES = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}


def place_food(snake_set, height, width):
    while True:
        pos = (random.randint(1, height - 2), random.randint(1, width - 2))
        if pos not in snake_set:
            return pos


def draw_border(win, height, width, score, level):
    win.border()
    title = " SNAKE "
    win.addstr(0, (width - len(title)) // 2, title, curses.A_BOLD)
    info = f" Score: {score}  Level: {level}  WASD/Arrows: move  Q: quit "
    if len(info) < width - 2:
        win.addstr(height - 1, 1, info)


def run_game(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(0)

    curses.start_color()
    curses.init_pair(1, curses.COLOR_GREEN,  curses.COLOR_BLACK)  # snake
    curses.init_pair(2, curses.COLOR_RED,    curses.COLOR_BLACK)  # food
    curses.init_pair(3, curses.COLOR_YELLOW, curses.COLOR_BLACK)  # head
    curses.init_pair(4, curses.COLOR_CYAN,   curses.COLOR_BLACK)  # border/text

    height, width = stdscr.getmaxyx()
    if height < 15 or width < 30:
        stdscr.addstr(0, 0, "Terminal too small (need 30x15). Press any key.")
        stdscr.nodelay(False)
        stdscr.getch()
        return

    win = curses.newwin(height, width, 0, 0)
    win.keypad(True)
    win.nodelay(True)

    # Initial snake in the center, length 3, moving right
    cy, cx = height // 2, width // 2
    snake = [(cy, cx - i) for i in range(3)]
    snake_set = set(snake)
    direction = RIGHT
    food = place_food(snake_set, height, width)
    score = 0
    level = 1
    # Delay in seconds between frames (decreases as score grows)
    base_delay = 0.12

    last_tick = time.monotonic()

    while True:
        key = win.getch()

        if key in (ord('q'), ord('Q')):
            break

        new_dir = KEY_TO_DIR.get(key)
        if new_dir and new_dir != OPPOSITES.get(direction):
            direction = new_dir

        now = time.monotonic()
        delay = max(0.05, base_delay - (level - 1) * 0.01)
        if now - last_tick < delay:
            time.sleep(0.01)
            continue
        last_tick = now

        # Compute new head
        head = (snake[0][0] + direction[0], snake[0][1] + direction[1])

        # Wall collision
        if head[0] <= 0 or head[0] >= height - 1 or head[1] <= 0 or head[1] >= width - 1:
            break

        # Self collision
        if head in snake_set:
            break

        snake.insert(0, head)
        snake_set.add(head)

        if head == food:
            score += 10
            level = score // 50 + 1
            food = place_food(snake_set, height, width)
        else:
            tail = snake.pop()
            snake_set.discard(tail)

        # Draw
        win.erase()
        win.attron(curses.color_pair(4))
        draw_border(win, height, width, score, level)
        win.attroff(curses.color_pair(4))

        # Food
        fy, fx = food
        win.attron(curses.color_pair(2) | curses.A_BOLD)
        win.addch(fy, fx, '*')
        win.attroff(curses.color_pair(2) | curses.A_BOLD)

        # Snake body
        win.attron(curses.color_pair(1))
        for y, x in snake[1:]:
            win.addch(y, x, 'o')
        win.attroff(curses.color_pair(1))

        # Snake head
        win.attron(curses.color_pair(3) | curses.A_BOLD)
        hy, hx = snake[0]
        win.addch(hy, hx, '@')
        win.attroff(curses.color_pair(3) | curses.A_BOLD)

        win.refresh()

    # Game over screen
    win.nodelay(False)
    msg  = f" GAME OVER — Final Score: {score} "
    msg2 = " Press any key to exit "
    win.attron(curses.color_pair(2) | curses.A_BOLD)
    win.addstr(height // 2,     (width - len(msg))  // 2, msg)
    win.addstr(height // 2 + 1, (width - len(msg2)) // 2, msg2)
    win.attroff(curses.color_pair(2) | curses.A_BOLD)
    win.refresh()
    win.getch()


def main():
    curses.wrapper(run_game)


if __name__ == "__main__":
    main()
