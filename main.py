"""
Minesweeper - Windows Classic Style
A Minesweeper game with classic Windows 95/98 appearance.
"""

import sys
import random
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QPushButton, QLabel, QMenuBar, QMenu, QMessageBox,
    QFrame
)
from PyQt6.QtCore import Qt, QTimer, QSize
from PyQt6.QtGui import QIcon, QPainter, QColor, QFont, QAction


class MinesweeperGame:
    """Game logic for Minesweeper."""

    def __init__(self, rows, cols, mines):
        self.rows = rows
        self.cols = cols
        self.total_mines = mines
        self.reset()

    def reset(self):
        """Reset the game."""
        self.grid = [[0 for _ in range(self.cols)] for _ in range(self.rows)]
        self.revealed = [[False for _ in range(self.cols)] for _ in range(self.rows)]
        self.flagged = [[False for _ in range(self.cols)] for _ in range(self.rows)]
        self.game_over = False
        self.first_click = True
        self.placed_mines = False

    def place_mines(self, exclude_row, exclude_col):
        """Place mines randomly, excluding the first clicked cell and its neighbors."""
        available = []
        for r in range(self.rows):
            for c in range(self.cols):
                if abs(r - exclude_row) > 1 or abs(c - exclude_col) > 1:
                    available.append((r, c))

        mines = random.sample(available, min(self.total_mines, len(available)))
        for r, c in mines:
            self.grid[r][c] = -1  # -1 represents a mine

        # Calculate numbers
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] != -1:
                    self.grid[r][c] = self.count_adjacent_mines(r, c)

        self.placed_mines = True

    def count_adjacent_mines(self, row, col):
        """Count mines in the 8 neighboring cells."""
        count = 0
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = row + dr, col + dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols:
                    if self.grid[nr][nc] == -1:
                        count += 1
        return count

    def click(self, row, col):
        """Handle a left click on a cell."""
        if self.game_over or self.flagged[row][col]:
            return False

        if self.first_click:
            self.place_mines(row, col)
            self.first_click = False

        if self.grid[row][col] == -1:
            self.game_over = True
            return True  # Hit a mine

        self.reveal(row, col)
        return False

    def reveal(self, row, col):
        """Recursively reveal cells."""
        if not (0 <= row < self.rows and 0 <= col < self.cols):
            return
        if self.revealed[row][col] or self.flagged[row][col]:
            return

        self.revealed[row][col] = True

        # If it's an empty cell (0), reveal all neighbors
        if self.grid[row][col] == 0:
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0:
                        continue
                    self.reveal(row + dr, col + dc)

    def toggle_flag(self, row, col):
        """Toggle flag on a cell."""
        if self.game_over or self.revealed[row][col]:
            return
        self.flagged[row][col] = not self.flagged[row][col]

    def chord_click(self, row, col):
        """Handle a chord click (double click on a number)."""
        if self.game_over or not self.revealed[row][col]:
            return

        adj_flags = self.count_adjacent_flags(row, col)
        if adj_flags == self.grid[row][col]:
            # Reveal all non-flagged neighbors
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0:
                        continue
                    nr, nc = row + dr, col + dc
                    if 0 <= nr < self.rows and 0 <= nc < self.cols:
                        if not self.flagged[nr][nc] and not self.revealed[nr][nc]:
                            if self.grid[nr][nc] == -1:
                                self.game_over = True
                                return True
                            self.reveal(nr, nc)
        return False

    def count_adjacent_flags(self, row, col):
        """Count flagged cells in the 8 neighboring cells."""
        count = 0
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = row + dr, col + dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols:
                    if self.flagged[nr][nc]:
                        count += 1
        return count

    def get_flag_count(self):
        """Get the number of placed flags."""
        count = 0
        for r in range(self.rows):
            for c in range(self.cols):
                if self.flagged[r][c]:
                    count += 1
        return count

    def check_win(self):
        """Check if the game is won."""
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] != -1 and not self.revealed[r][c]:
                    return False
        self.game_over = True
        return True


class CellButton(QPushButton):
    """Custom button for a Minesweeper cell."""

    def __init__(self, row, col, parent=None):
        super().__init__(parent)
        self.row = row
        self.col = col
        self.setFixedSize(20, 20)
        self.setStyleSheet("""
            QPushButton {
                background-color: #c0c0c0;
                border: 2px solid;
                border-color: #ffffff #808080 #808080 #ffffff;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:pressed {
                border-color: #808080 #ffffff #ffffff #808080;
                padding: 1px;
            }
        """)

    def set_revealed(self, value):
        """Set revealed state."""
        self._revealed = value
        if value:
            self.setStyleSheet("""
                QPushButton {
                    background-color: #c0c0c0;
                    border: 1px solid #808080;
                    font-weight: bold;
                    font-size: 14px;
                }
            """)


class DigitDisplay(QLabel):
    """Seven-segment style digit display."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.value = 0
        self.setFixedSize(50, 25)
        self.setStyleSheet("""
            QLabel {
                background-color: #000000;
                color: #ff0000;
                font-family: 'Courier New', monospace;
                font-size: 20px;
                font-weight: bold;
            }
        """)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.update_display()

    def set_value(self, value):
        """Set the displayed value."""
        self.value = max(-99, min(999, value))
        self.update_display()

    def update_display(self):
        """Update the display text."""
        self.setText(f"{self.value:03d}")


class MinesweeperWindow(QMainWindow):
    """Main window for Minesweeper."""

    # Color scheme for numbers 1-8
    NUMBER_COLORS = [
        "",  # 0 - no color needed
        "#0000FF",  # 1 - blue
        "#008000",  # 2 - green
        "#FF0000",  # 3 - red
        "#000080",  # 4 - dark blue
        "#800000",  # 5 - maroon
        "#008080",  # 6 - teal
        "#000000",  # 7 - black
        "#808080",  # 8 - gray
    ]

    def __init__(self):
        super().__init__()
        self.current_difficulty = "medium"  # easy, medium, hard
        self.difficulties = {
            "easy": (9, 9, 10),
            "medium": (16, 16, 40),
            "hard": (16, 30, 99),
        }
        self.rows, self.cols, self.mines = self.difficulties[self.current_difficulty]
        self.game = MinesweeperGame(self.rows, self.cols, self.mines)
        self.buttons = []
        self.timer = QTimer()
        self.time_elapsed = 0
        self.timer.timeout.connect(self.update_timer)
        self.init_ui()

    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("Minesweeper")
        self.setStyleSheet("""
            QMainWindow {
                background-color: #c0c0c0;
            }
            QMenuBar {
                background-color: #c0c0c0;
            }
            QMenuBar::item:selected {
                background-color: #000080;
                color: white;
            }
            QMenu {
                background-color: #c0c0c0;
            }
            QMenu::item:selected {
                background-color: #000080;
                color: white;
            }
        """)

        # Create menu bar
        self.create_menu_bar()

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(2, 2, 2, 2)
        central_widget.setLayout(main_layout)

        # Top frame (status bar)
        top_frame = QFrame()
        top_frame.setStyleSheet("""
            QFrame {
                background-color: #c0c0c0;
                border: 2px solid;
                border-color: #808080 #ffffff #ffffff #808080;
            }
        """)
        top_layout = QHBoxLayout()
        top_layout.setSpacing(2)
        top_layout.setContentsMargins(2, 2, 2, 2)
        top_frame.setLayout(top_layout)

        # Mine counter
        self.mine_display = DigitDisplay()
        top_layout.addWidget(self.mine_display)

        top_layout.addStretch()

        # Face button
        self.face_button = QPushButton("🙂")
        self.face_button.setFixedSize(26, 26)
        self.face_button.setStyleSheet("""
            QPushButton {
                background-color: #c0c0c0;
                border: 2px solid;
                border-color: #ffffff #808080 #808080 #ffffff;
                font-size: 16px;
            }
            QPushButton:pressed {
                border-color: #808080 #ffffff #ffffff #808080;
            }
        """)
        self.face_button.clicked.connect(self.reset_game)
        top_layout.addWidget(self.face_button)

        top_layout.addStretch()

        # Timer
        self.timer_display = DigitDisplay()
        top_layout.addWidget(self.timer_display)

        main_layout.addWidget(top_frame)

        # Game grid
        self.grid_frame = QFrame()
        self.grid_frame.setStyleSheet("""
            QFrame {
                background-color: #c0c0c0;
                border: 3px solid;
                border-color: #808080 #ffffff #ffffff #808080;
            }
        """)
        self.create_grid()
        main_layout.addWidget(self.grid_frame)

        # Calculate window size
        self.adjustSize()
        self.setMinimumSize(self.width(), self.height())

    def create_menu_bar(self):
        """Create the menu bar."""
        menubar = self.menuBar()

        # Game menu
        game_menu = menubar.addMenu("游戏")

        new_game_action = QAction("新建游戏", self)
        new_game_action.setShortcut("F2")
        new_game_action.triggered.connect(self.reset_game)
        game_menu.addAction(new_game_action)

        game_menu.addSeparator()

        # Difficulty submenu
        difficulty_menu = QMenu("难度", self)

        self.easy_action = QAction("初级 (9×9, 10)", self)
        self.easy_action.triggered.connect(lambda: self.set_difficulty("easy"))
        difficulty_menu.addAction(self.easy_action)

        self.medium_action = QAction("中级 (16×16, 40)", self)
        self.medium_action.setCheckable(True)
        self.medium_action.setChecked(True)
        self.medium_action.triggered.connect(lambda: self.set_difficulty("medium"))
        difficulty_menu.addAction(self.medium_action)

        self.hard_action = QAction("高级 (30×16, 99)", self)
        self.hard_action.triggered.connect(lambda: self.set_difficulty("hard"))
        difficulty_menu.addAction(self.hard_action)

        game_menu.addMenu(difficulty_menu)

        game_menu.addSeparator()

        exit_action = QAction("退出", self)
        exit_action.setShortcut("Alt+F4")
        exit_action.triggered.connect(self.close)
        game_menu.addAction(exit_action)

        # Help menu
        help_menu = menubar.addMenu("帮助")

        about_action = QAction("关于扫雷", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def create_grid(self):
        """Create the game grid."""
        # Remove old layout if exists
        if self.grid_frame.layout():
            QWidget().setLayout(self.grid_frame.layout())

        grid_layout = QGridLayout()
        grid_layout.setSpacing(0)
        grid_layout.setContentsMargins(0, 0, 0, 0)
        self.grid_frame.setLayout(grid_layout)

        self.buttons = []
        for row in range(self.rows):
            row_buttons = []
            for col in range(self.cols):
                btn = CellButton(row, col)
                btn.clicked.connect(lambda checked, r=row, c=col: self.on_left_click(r, c))
                btn.customContextMenuRequested.connect(lambda pos, r=row, c=col: self.on_right_click(r, c))
                btn.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
                grid_layout.addWidget(btn, row, col)
                row_buttons.append(btn)
            self.buttons.append(row_buttons)

    def set_difficulty(self, difficulty):
        """Set the game difficulty."""
        self.current_difficulty = difficulty
        self.rows, self.cols, self.mines = self.difficulties[difficulty]

        # Update menu checkmarks
        self.easy_action.setChecked(difficulty == "easy")
        self.medium_action.setChecked(difficulty == "medium")
        self.hard_action.setChecked(difficulty == "hard")

        self.reset_game()

    def reset_game(self):
        """Reset the game."""
        self.timer.stop()
        self.time_elapsed = 0
        self.timer_display.set_value(0)
        self.mine_display.set_value(self.mines)
        self.face_button.setText("🙂")
        self.game = MinesweeperGame(self.rows, self.cols, self.mines)

        # Recreate grid for new difficulty
        if len(self.buttons) != self.rows or (self.rows > 0 and len(self.buttons[0]) != self.cols):
            self.create_grid()
        else:
            # Reset existing buttons
            for row in range(self.rows):
                for col in range(self.cols):
                    btn = self.buttons[row][col]
                    btn.setText("")
                    btn.setEnabled(True)
                    btn.setStyleSheet("""
                        QPushButton {
                            background-color: #c0c0c0;
                            border: 2px solid;
                            border-color: #ffffff #808080 #808080 #ffffff;
                            font-weight: bold;
                            font-size: 14px;
                        }
                        QPushButton:pressed {
                            border-color: #808080 #ffffff #ffffff #808080;
                            padding: 1px;
                        }
                    """)

    def on_left_click(self, row, col):
        """Handle left click on a cell."""
        if self.game.game_over:
            return

        # Start timer on first click
        if self.game.first_click:
            self.timer.start(1000)

        hit_mine = self.game.click(row, col)

        if hit_mine:
            self.game_over()
            return

        self.update_display()

        if self.game.check_win():
            self.game_win()

    def on_right_click(self, row, col):
        """Handle right click on a cell."""
        if self.game.game_over or self.game.revealed[row][col]:
            return

        self.game.toggle_flag(row, col)
        flag_count = self.game.get_flag_count()
        self.mine_display.set_value(self.mines - flag_count)
        self.update_display()

    def on_double_click(self, row, col):
        """Handle double click on a cell."""
        if self.game.game_over:
            return

        if self.game.first_click:
            return

        hit_mine = self.game.chord_click(row, col)
        if hit_mine:
            self.game_over()
            return

        self.update_display()

        if self.game.check_win():
            self.game_win()

    def update_display(self):
        """Update the display of all cells."""
        for row in range(self.rows):
            for col in range(self.cols):
                btn = self.buttons[row][col]
                if self.game.revealed[row][col]:
                    btn.set_revealed(True)
                    btn.setEnabled(False)

                    if self.game.grid[row][col] == -1:
                        btn.setText("💣")
                    elif self.game.grid[row][col] > 0:
                        btn.setText(str(self.game.grid[row][col]))
                        color = self.NUMBER_COLORS[self.game.grid[row][col]]
                        btn.setStyleSheet(f"""
                            QPushButton {{
                                background-color: #c0c0c0;
                                border: 1px solid #808080;
                                font-weight: bold;
                                font-size: 14px;
                                color: {color};
                            }}
                        """)
                    else:
                        btn.setText(" ")
                elif self.game.flagged[row][col]:
                    btn.setText("🚩")
                else:
                    btn.setText("")

    def update_timer(self):
        """Update the timer."""
        self.time_elapsed += 1
        self.timer_display.set_value(self.time_elapsed)

    def game_over(self):
        """Handle game over (loss)."""
        self.timer.stop()
        self.game.game_over = True
        self.face_button.setText("😵")

        # Reveal all mines
        for row in range(self.rows):
            for col in range(self.cols):
                btn = self.buttons[row][col]
                if self.game.grid[row][col] == -1:
                    btn.setText("💣")
                    btn.set_revealed(True)

    def game_win(self):
        """Handle game win."""
        self.timer.stop()
        self.face_button.setText("😎")

        # Mark all remaining mines as flagged
        for row in range(self.rows):
            for col in range(self.cols):
                if self.game.grid[row][col] == -1:
                    self.game.flagged[row][col] = True

        self.mine_display.set_value(0)
        self.update_display()

    def show_about(self):
        """Show about dialog."""
        QMessageBox.about(
            self,
            "关于扫雷",
            "扫雷\n\n经典Windows扫雷游戏\nPython + PyQt6实现"
        )

    def mousePressEvent(self, event):
        """Handle mouse press events for double-click detection."""
        if event.button() == Qt.MouseButton.LeftButton:
            # Get the widget under the cursor
            child = self.grid_frame.childAt(event.pos())
            if isinstance(child, CellButton):
                # Store the clicked button for double-click detection
                self._last_clicked = child
                # Use a single-shot timer to detect double-click
                QTimer.singleShot(300, lambda: self._check_double_click(child))
        super().mousePressEvent(event)

    def _check_double_click(self, button):
        """Check if the button was double-clicked."""
        # Check if the button was clicked again
        # Since we can't easily detect double-click on QPushButton,
        # we'll implement chord click differently
        pass


def main():
    app = QApplication(sys.argv)
    window = MinesweeperWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
