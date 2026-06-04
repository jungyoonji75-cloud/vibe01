import random
import tkinter as tk

CELL_SIZE = 30
GRID_WIDTH = 30
GRID_HEIGHT = 20
UPDATE_DELAY = 100

DIRECTIONS = {
    "Up": (0, -1),
    "Down": (0, 1),
    "Left": (-1, 0),
    "Right": (1, 0),
}
OPPOSITE = {"Up": "Down", "Down": "Up", "Left": "Right", "Right": "Left"}

class SnakeGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Snake vs AI")
        self.running = False

        self.canvas = tk.Canvas(
            root,
            width=CELL_SIZE * GRID_WIDTH,
            height=CELL_SIZE * GRID_HEIGHT,
            bg="black",
        )
        self.canvas.pack()

        self.score_label = tk.Label(root, text="", font=("Arial", 14))
        self.score_label.pack(pady=8)

        self.info_label = tk.Label(root, text="Arrows: Human | Space: Restart", font=("Arial", 12))
        self.info_label.pack(pady=4)

        self.root.bind("<Up>", lambda event: self.change_direction("Up"))
        self.root.bind("<Down>", lambda event: self.change_direction("Down"))
        self.root.bind("<Left>", lambda event: self.change_direction("Left"))
        self.root.bind("<Right>", lambda event: self.change_direction("Right"))
        self.root.bind("<space>", lambda event: self.start_game())

        self.start_game()

    def start_game(self):
        self.running = True
        self.human_score = 0
        self.ai_score = 0
        self.human_direction = "Right"
        self.next_human_direction = "Right"
        self.ai_direction = "Left"
        self.human_alive = True
        self.ai_alive = True
        self.human_snake = [(5, 10), (4, 10), (3, 10)]
        self.ai_snake = [(24, 10), (25, 10), (26, 10)]
        self.food = None
        self.canvas.delete("all")
        self.place_food()
        self.update_score()
        self.draw_board()
        self.game_loop()

    def change_direction(self, new_direction):
        if self.human_alive and new_direction != OPPOSITE.get(self.human_direction):
            self.next_human_direction = new_direction

    def place_food(self):
        occupied = set(self.human_snake + self.ai_snake)
        available_positions = [
            (x, y)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if (x, y) not in occupied
        ]
        self.food = random.choice(available_positions) if available_positions else None

    def draw_board(self):
        self.canvas.delete("snake")
        self.canvas.delete("food")

        if self.food:
            fx, fy = self.food
            self.draw_cell(fx, fy, "red", tag="food")

        for index, (x, y) in enumerate(self.human_snake):
            color = "#66ff66" if index == 0 else "#00cc00"
            self.draw_cell(x, y, color, tag="snake")

        for index, (x, y) in enumerate(self.ai_snake):
            color = "#ffcc33" if index == 0 else "#ff9900"
            self.draw_cell(x, y, color, tag="snake")

    def draw_cell(self, grid_x, grid_y, color, tag=None):
        x0 = grid_x * CELL_SIZE
        y0 = grid_y * CELL_SIZE
        x1 = x0 + CELL_SIZE
        y1 = y0 + CELL_SIZE
        self.canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="#111111", tag=tag)

    def update_score(self):
        self.score_label.config(
            text=f"Human: {self.human_score}   AI: {self.ai_score}"
        )

    def game_loop(self):
        if not self.running:
            return

        if self.human_alive:
            self.human_direction = self.next_human_direction

        self.move_human_snake()
        self.move_ai_snake()

        if not self.human_alive and not self.ai_alive:
            self.game_over()
            return

        self.draw_board()
        self.root.after(UPDATE_DELAY, self.game_loop)

    def move_human_snake(self):
        if not self.human_alive:
            return

        head = self.human_snake[0]
        dx, dy = DIRECTIONS[self.human_direction]
        new_head = (head[0] + dx, head[1] + dy)

        if self.check_collision(new_head, self.human_snake, self.ai_snake):
            self.human_alive = False
            return

        self.human_snake.insert(0, new_head)

        if new_head == self.food:
            self.human_score += 1
            self.place_food()
            self.update_score()
        else:
            self.human_snake.pop()

    def move_ai_snake(self):
        if not self.ai_alive:
            return

        self.ai_direction = self.choose_ai_direction()
        head = self.ai_snake[0]
        dx, dy = DIRECTIONS[self.ai_direction]
        new_head = (head[0] + dx, head[1] + dy)

        if self.check_collision(new_head, self.ai_snake, self.human_snake):
            self.ai_alive = False
            return

        self.ai_snake.insert(0, new_head)

        if new_head == self.food:
            self.ai_score += 1
            self.place_food()
            self.update_score()
        else:
            self.ai_snake.pop()

    def choose_ai_direction(self):
        if not self.food:
            return self.ai_direction

        best_direction = self.ai_direction
        best_distance = float("inf")
        current_head = self.ai_snake[0]

        for direction, (dx, dy) in DIRECTIONS.items():
            if direction == OPPOSITE.get(self.ai_direction):
                continue

            next_pos = (current_head[0] + dx, current_head[1] + dy)
            if self.check_collision(next_pos, self.ai_snake, self.human_snake, test_mode=True):
                continue

            distance = abs(next_pos[0] - self.food[0]) + abs(next_pos[1] - self.food[1])
            if distance < best_distance:
                best_distance = distance
                best_direction = direction

        return best_direction

    def check_collision(self, position, own_snake, opponent_snake, test_mode=False):
        x, y = position
        if x < 0 or x >= GRID_WIDTH or y < 0 or y >= GRID_HEIGHT:
            return True

        if position in own_snake:
            return True

        if position in opponent_snake:
            return True

        if not test_mode:
            # head-to-head collision: if both snakes attempt the same position simultaneously
            other_head = opponent_snake[0]
            if position == other_head and self.human_alive and self.ai_alive:
                return True

        return False

    def game_over(self):
        self.running = False
        winner = self.determine_winner()
        message = f"Game Over\nHuman: {self.human_score}   AI: {self.ai_score}\n{winner}\nPress Space to Restart"
        self.canvas.create_text(
            CELL_SIZE * GRID_WIDTH // 2,
            CELL_SIZE * GRID_HEIGHT // 2,
            text=message,
            fill="white",
            font=("Arial", 20),
            justify="center",
            tag="game_over",
        )

    def determine_winner(self):
        if self.human_score > self.ai_score:
            return "Human wins!"
        if self.ai_score > self.human_score:
            return "AI wins!"
        return "Tie!"

if __name__ == "__main__":
    root = tk.Tk()
    game = SnakeGame(root)
    root.mainloop()
