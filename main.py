import numpy as np
import curses
from curses.ascii import ESC


class Board:
    def __init__(self):
        self._matrix = np.zeros((3, 3))
        self._players = [1, 2]
        self.move_count = 0

    def get_board(self):
        return self._matrix

    def update_location(self, x, y, c):
        if self._matrix[x][y] == 0:  # Only update if spot is empty
            self._matrix[x][y] = c
            self.move_count += 1
            return True
        return False

    def check_if_game_over(self, c):
        # Check rows
        for i in range(3):
            if all(self._matrix[i][j] == c for j in range(3)):
                return True
        # Check columns
        for j in range(3):
            if all(self._matrix[i][j] == c for i in range(3)):
                return True
        # Check diagonals
        if all(self._matrix[i][i] == c for i in range(3)) or \
                all(self._matrix[i][2 - i] == c for i in range(3)):
            return True
        return False

    def check_tie(self):
        # Tie occurs when board is full and no player has won
        return self.move_count == 9


class Interface:
    def __init__(self):
        self.stdscr = curses.initscr()
        curses.noecho()
        curses.cbreak()
        curses.start_color()
        self.stdscr.keypad(True)
        self.x = 0
        self.y = 0
        self.current_player = 1
        self.game_over = False
        self.winner = None
        self.is_tie = False
        self.names = {1: "X", 2: "O"}
        # colors
        curses.init_pair(10, curses.COLOR_RED, curses.COLOR_WHITE)
        curses.init_pair(20, curses.COLOR_BLUE, curses.COLOR_WHITE)

    def __enter__(self):
        self.board = Board()
        return self

    def change_position(self, key):
        if self.game_over:
            return

        # Fix movement logic
        if key == curses.KEY_UP and self.y > 0:
            self.y -= 1
        elif key == curses.KEY_DOWN and self.y < 2:
            self.y += 1
        elif key == curses.KEY_LEFT and self.x > 0:
            self.x -= 1
        elif key == curses.KEY_RIGHT and self.x < 2:
            self.x += 1

    def check_game_status(self):
        # Check for win
        for player in [1, 2]:
            if self.board.check_if_game_over(player):
                self.game_over = True
                self.winner = player
                return True

        # Check for tie
        if self.board.check_tie():
            self.game_over = True
            self.is_tie = True
            return True

        return False

    def get_player_name(self, position):
        return self.names[position]

    def boot(self):
        while True:
            try:
                self.stdscr.clear()

                # Display current position and player
                status_line = f"Welcome to TicTacToe! Player {self.get_player_name(self.current_player)}'s turn"
                if self.game_over:
                    if self.is_tie:
                        status_line = "Game Over: It's a tie!"
                    else:
                        status_line = f"Game Over: Player {self.get_player_name(self.winner)} wins!"

                self.stdscr.addstr(0, 0, status_line)
                self.stdscr.addstr(1, 0, f"Cursor: ({self.x}, {self.y}) | Moves: {self.board.move_count}/9")

                # Display board
                for i in range(3):
                    for j in range(3):
                        if i == self.y and j == self.x and not self.game_over:
                            color_pair = 20  # Highlight current position
                        else:
                            color_pair = 10

                        cell_value = self.board.get_board()[i][j]
                        display_char = ' '
                        if cell_value == 1:
                            display_char = self.get_player_name(1)
                        elif cell_value == 2:
                            display_char = self.get_player_name(2)

                        self.stdscr.addstr(i + 3, j * 4 + 2, f"[{display_char}]",
                                           curses.color_pair(color_pair))

                # Display game over message
                if self.game_over:
                    if self.is_tie:
                        self.stdscr.addstr(7, 0, "It's a tie! Press 'q' to quit or 'r' to restart.")
                    else:
                        self.stdscr.addstr(7, 0, f"Player {self.winner} wins! Press 'q' to quit or 'r' to restart.")

                self.stdscr.refresh()

                # Get input
                key = self.stdscr.getch()

                if self.game_over:
                    if key == ord('r') or key == ord('R'):
                        # Restart game
                        self.__init__()
                        self.board = Board()
                        continue
                    elif key == ord('q') or key == ESC:
                        break
                    else:
                        continue

                if key in [curses.KEY_UP, curses.KEY_DOWN, curses.KEY_RIGHT, curses.KEY_LEFT]:
                    self.change_position(key)
                elif key == ord(' ') or key == curses.KEY_ENTER or key == 10:  # Space or Enter
                    # Place marker
                    if self.board.update_location(self.y, self.x, self.current_player):
                        # Check if game is over after this move
                        if not self.check_game_status():
                            # Switch player only if move was successful and game continues
                            self.current_player = 3 - self.current_player  # Switches between 1 and 2
                elif key == ord('q') or key == ESC:
                    break

            except KeyboardInterrupt:
                break

    def __exit__(self, *args):
        curses.endwin()


if __name__ == '__main__':
    with Interface() as interface:
        interface.boot()
