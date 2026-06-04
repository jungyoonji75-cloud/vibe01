import random
import tkinter as tk

CELL_SIZE = 30
GRID_WIDTH = 30
GRID_HEIGHT = 20
UPDATE_DELAY = 100

class SnakeGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Snake Game")
        self.score = 0
        self.direction = "Right"
        self.next_direction = "Right"
        self.running = False

        self.canvas = tk.Canvas(
            root,
            width=CELL_SIZE * GRID_WIDTH,
            height=CELL_SIZE * GRID_HEIGHT,
            bg="black",
        )
        self.canvas.pack()

        self.score_label = tk.Label(root, text=f"Score: {self.score}", font=("Arial", 14))
        self.score_label.pack(pady=8)

        self.root.bind("<Up>", lambda event: self.change_direction("Up"))
        self.root.bind("<Down>", lambda event: self.change_direction("Down"))
        self.root.bind("<Left>", lambda event: self.change_direction("Left"))
        self.root.bind("<Right>", lambda event: self.change_direction("Right"))
        self.root.bind("<space>", lambda event: self.start_game())

        self.start_game()

    def start_game(self):
        self.score = 0
        self.direction = "Right"
        self.next_direction = "Right"
        self.running = True
        self.snake = [(5, 10), (4, 10), (3, 10)]
        self.food = None
        self.canvas.delete("all")
        self.place_food()
        self.update_score()
        self.draw_board()
        self.game_loop()

    def change_direction(self, new_direction):
        opposite = {"Up": "Down", "Down": "Up", "Left": "Right", "Right": "Left"}
        if new_direction != opposite.get(self.direction):
            self.next_direction = new_direction

    def place_food(self):
        available_positions = [
            (x, y)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if (x, y) not in self.snake
        ]
        self.food = random.choice(available_positions)

    def draw_board(self):
        self.canvas.delete("snake")
        self.canvas.delete("food")

        for index, (x, y) in enumerate(self.snake):
            color = "#66ff66" if index == 0 else "#00cc00"
            self.draw_cell(x, y, color, tag="snake")

        fx, fy = self.food
        self.draw_cell(fx, fy, "red", tag="food")

    def draw_cell(self, grid_x, grid_y, color, tag=None):
        x0 = grid_x * CELL_SIZE
        y0 = grid_y * CELL_SIZE
        x1 = x0 + CELL_SIZE
        y1 = y0 + CELL_SIZE
        self.canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="#111111", tag=tag)

    def update_score(self):
        self.score_label.config(text=f"Score: {self.score}")

    def game_loop(self):
        if not self.running:
            return

        self.direction = self.next_direction
        head_x, head_y = self.snake[0]

        if self.direction == "Up":
            head_y -= 1
        elif self.direction == "Down":
            head_y += 1
        elif self.direction == "Left":
            head_x -= 1
        elif self.direction == "Right":
            head_x += 1

        new_head = (head_x, head_y)

        if self.has_collision(new_head):
            self.game_over()
            return

        self.snake.insert(0, new_head)

        if new_head == self.food:
            self.score += 1
            self.place_food()
            self.update_score()
        else:
            self.snake.pop()

        self.draw_board()
        self.root.after(UPDATE_DELAY, self.game_loop)

    def has_collision(self, position):
        x, y = position
        if x < 0 or x >= GRID_WIDTH or y < 0 or y >= GRID_HEIGHT:
            return True
        if position in self.snake:
            return True
        return False

    def game_over(self):
        self.running = False
        self.canvas.create_text(
            CELL_SIZE * GRID_WIDTH // 2,
            CELL_SIZE * GRID_HEIGHT // 2,
            text=f"Game Over\nScore: {self.score}\nPress Space to Restart",
            fill="white",
            font=("Arial", 20),
            justify="center",
            tag="game_over",
        )

if __name__ == "__main__":
    root = tk.Tk()
    game = SnakeGame(root)
    root.mainloop()
