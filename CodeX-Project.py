import tkinter as tk
from tkinter import messagebox
import random
from enum import Enum


class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)


class SnakeNode:
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.next = None


class SnakeList:
    def __init__(self, start_row, start_col):
        self.head = SnakeNode(start_row, start_col)
        self.tail = self.head
        self.length = 1
    
    def add_head(self, row, col):
        new_head = SnakeNode(row, col)
        new_head.next = self.head
        self.head = new_head
        self.length += 1
    
    def remove_tail(self):
        if self.length == 1:
            return
        
        current = self.head
        while current.next != self.tail:
            current = current.next
        
        current.next = None
        self.tail = current
        self.length -= 1
    
    def contains(self, row, col):
        current = self.head
        while current:
            if current.row == row and current.col == col:
                return True
            current = current.next
        return False
    
    def get_body_list(self):
        body = []
        current = self.head
        while current:
            body.append((current.row, current.col))
            current = current.next
        return body


class SnakeGame:
    def __init__(self, grid_size=20):
        self.grid_size = grid_size
        self.reset_game()
    
    def reset_game(self):
        start_row = self.grid_size // 2
        start_col = self.grid_size // 2
        
        self.snake = SnakeList(start_row, start_col)
        self.direction = Direction.RIGHT
        self.next_direction = Direction.RIGHT
        self.food = None
        self.score = 0
        self.game_over = False
        self.generate_food()
    
    def generate_food(self):
        while True:
            food_row = random.randint(0, self.grid_size - 1)
            food_col = random.randint(0, self.grid_size - 1)
            
            if not self.snake.contains(food_row, food_col):
                self.food = (food_row, food_col)
                break
    
    def check_wall_collision(self, row, col):
        return row < 0 or row >= self.grid_size or col < 0 or col >= self.grid_size
    
    def check_self_collision(self, row, col):
        current = self.snake.head.next
        while current:
            if current.row == row and current.col == col:
                return True
            current = current.next
        return False
    
    def set_direction(self, new_direction):
        if new_direction == Direction.UP and self.direction != Direction.DOWN:
            self.next_direction = new_direction
        elif new_direction == Direction.DOWN and self.direction != Direction.UP:
            self.next_direction = new_direction
        elif new_direction == Direction.LEFT and self.direction != Direction.RIGHT:
            self.next_direction = new_direction
        elif new_direction == Direction.RIGHT and self.direction != Direction.LEFT:
            self.next_direction = new_direction
    
    def update(self):
        if self.game_over:
            return False
        
        self.direction = self.next_direction
        
        dx, dy = self.direction.value
        new_col = self.snake.head.col + dx
        new_row = self.snake.head.row + dy
        
        if self.check_wall_collision(new_row, new_col):
            self.game_over = True
            return False
        
        if self.check_self_collision(new_row, new_col):
            self.game_over = True
            return False
        
        food_eaten = (new_row, new_col) == self.food
        
        self.snake.add_head(new_row, new_col)
        
        if food_eaten:
            self.score += 10
            self.generate_food()
        else:
            self.snake.remove_tail()
        
        return True


class SnakeGameGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Snake Game")
        self.root.resizable(False, False)
        
        self.grid_size = 20
        self.cell_size = 25
        self.initial_speed = 150
        
        self.game = SnakeGame(self.grid_size)
        self.paused = False
        self.high_score = 0
        self.level = 1
        self.speed = self.initial_speed
        self.game_running = False
        
        self.setup_gui()
        self.bind_keys()
        self.start_game()
    
    def setup_gui(self):
        info_frame = tk.Frame(self.root, bg='#2d5016')
        info_frame.pack(fill=tk.X, padx=10, pady=5)
        
        score_frame = tk.Frame(info_frame, bg='#4ade80', relief=tk.RAISED, bd=2)
        score_frame.pack(side=tk.LEFT, padx=5, pady=5)
        tk.Label(score_frame, text="Score", font=('Arial', 10), bg='#4ade80').pack()
        self.score_label = tk.Label(score_frame, text="0", font=('Arial', 16, 'bold'), 
                                     bg='#4ade80', fg='#1e3a0f')
        self.score_label.pack(padx=10, pady=2)
        
        level_frame = tk.Frame(info_frame, bg='#60a5fa', relief=tk.RAISED, bd=2)
        level_frame.pack(side=tk.LEFT, padx=5, pady=5)
        tk.Label(level_frame, text="Level", font=('Arial', 10), bg='#60a5fa').pack()
        self.level_label = tk.Label(level_frame, text="1", font=('Arial', 16, 'bold'),
                                     bg='#60a5fa', fg='#1e3a8a')
        self.level_label.pack(padx=10, pady=2)
        
        high_frame = tk.Frame(info_frame, bg='#c084fc', relief=tk.RAISED, bd=2)
        high_frame.pack(side=tk.LEFT, padx=5, pady=5)
        tk.Label(high_frame, text="High Score", font=('Arial', 10), bg='#c084fc').pack()
        self.high_score_label = tk.Label(high_frame, text="0", font=('Arial', 16, 'bold'),
                                          bg='#c084fc', fg='#581c87')
        self.high_score_label.pack(padx=10, pady=2)
        
        length_frame = tk.Frame(info_frame, bg='#fbbf24', relief=tk.RAISED, bd=2)
        length_frame.pack(side=tk.LEFT, padx=5, pady=5)
        tk.Label(length_frame, text="Length", font=('Arial', 10), bg='#fbbf24').pack()
        self.length_label = tk.Label(length_frame, text="1", font=('Arial', 16, 'bold'),
                                      bg='#fbbf24', fg='#78350f')
        self.length_label.pack(padx=10, pady=2)
        
        canvas_frame = tk.Frame(self.root, bg='#2d5016', relief=tk.SUNKEN, bd=4)
        canvas_frame.pack(padx=10, pady=5)
        
        self.canvas = tk.Canvas(
            canvas_frame,
            width=self.grid_size * self.cell_size,
            height=self.grid_size * self.cell_size,
            bg='#f0f0f0',
            highlightthickness=0
        )
        self.canvas.pack()
        
        button_frame = tk.Frame(self.root, bg='#2d5016')
        button_frame.pack(pady=5)
        
        self.pause_button = tk.Button(
            button_frame,
            text="Pause",
            font=('Arial', 12, 'bold'),
            bg='#60a5fa',
            fg='white',
            command=self.toggle_pause,
            width=10
        )
        self.pause_button.pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            button_frame,
            text="Restart",
            font=('Arial', 12, 'bold'),
            bg='#4ade80',
            fg='white',
            command=self.restart_game,
            width=10
        ).pack(side=tk.LEFT, padx=5)
        
        instructions = tk.Label(
            self.root,
            text="Controls: Arrow Keys or WASD | Space: Pause | R: Restart",
            font=('Arial', 9),
            bg='#2d5016',
            fg='white'
        )
        instructions.pack(pady=5)
    
    def bind_keys(self):
        self.root.bind('<Up>', lambda e: self.game.set_direction(Direction.UP))
        self.root.bind('<Down>', lambda e: self.game.set_direction(Direction.DOWN))
        self.root.bind('<Left>', lambda e: self.game.set_direction(Direction.LEFT))
        self.root.bind('<Right>', lambda e: self.game.set_direction(Direction.RIGHT))
        
        self.root.bind('w', lambda e: self.game.set_direction(Direction.UP))
        self.root.bind('s', lambda e: self.game.set_direction(Direction.DOWN))
        self.root.bind('a', lambda e: self.game.set_direction(Direction.LEFT))
        self.root.bind('d', lambda e: self.game.set_direction(Direction.RIGHT))
        
        self.root.bind('<space>', lambda e: self.toggle_pause())
        self.root.bind('r', lambda e: self.restart_game())
    
    def draw_grid(self):
        for i in range(self.grid_size + 1):
            self.canvas.create_line(
                i * self.cell_size, 0,
                i * self.cell_size, self.grid_size * self.cell_size,
                fill='#d0d0d0', width=1
            )
            self.canvas.create_line(
                0, i * self.cell_size,
                self.grid_size * self.cell_size, i * self.cell_size,
                fill='#d0d0d0', width=1
            )
    
    def draw_snake(self):
        body = self.game.snake.get_body_list()
        
        for i, (row, col) in enumerate(body):
            x1 = col * self.cell_size + 1
            y1 = row * self.cell_size + 1
            x2 = x1 + self.cell_size - 2
            y2 = y1 + self.cell_size - 2
            
            if i == 0:
                self.canvas.create_rectangle(x1, y1, x2, y2, fill='#2d5016', outline='#1e3a0f', width=2)
                
                eye_size = 3
                if self.game.direction == Direction.RIGHT:
                    self.canvas.create_oval(x1+14, y1+5, x1+17, y1+8, fill='white')
                    self.canvas.create_oval(x1+14, y1+15, x1+17, y1+18, fill='white')
                elif self.game.direction == Direction.LEFT:
                    self.canvas.create_oval(x1+5, y1+5, x1+8, y1+8, fill='white')
                    self.canvas.create_oval(x1+5, y1+15, x1+8, y1+18, fill='white')
                elif self.game.direction == Direction.UP:
                    self.canvas.create_oval(x1+5, y1+5, x1+8, y1+8, fill='white')
                    self.canvas.create_oval(x1+15, y1+5, x1+18, y1+8, fill='white')
                else:
                    self.canvas.create_oval(x1+5, y1+15, x1+8, y1+18, fill='white')
                    self.canvas.create_oval(x1+15, y1+15, x1+18, y1+18, fill='white')
            else:
                self.canvas.create_rectangle(x1, y1, x2, y2, fill='#4ade80', outline='#22c55e', width=1)
    
    def draw_food(self):
        if self.game.food:
            row, col = self.game.food
            x = col * self.cell_size + self.cell_size // 2
            y = row * self.cell_size + self.cell_size // 2
            r = self.cell_size // 2 - 2
            
            self.canvas.create_oval(x-r, y-r, x+r, y+r, fill='#ef4444', outline='#dc2626', width=2)
    
    def update_display(self):
        self.score_label.config(text=str(self.game.score))
        self.length_label.config(text=str(self.game.snake.length))
        
        new_level = self.game.score // 50 + 1
        if new_level != self.level:
            self.level = new_level
            self.speed = max(50, self.initial_speed - (self.level - 1) * 15)
        self.level_label.config(text=str(self.level))
        
        if self.game.score > self.high_score:
            self.high_score = self.game.score
            self.high_score_label.config(text=str(self.high_score))
    
    def game_loop(self):
        if not self.game_running:
            return
        
        if not self.paused and not self.game.game_over:
            if not self.game.update():
                self.game_over()
                return
            
            self.canvas.delete('all')
            self.draw_grid()
            self.draw_snake()
            self.draw_food()
            self.update_display()
        
        self.root.after(self.speed, self.game_loop)
    
    def start_game(self):
        self.game_running = True
        self.game_loop()
    
    def toggle_pause(self):
        if not self.game.game_over:
            self.paused = not self.paused
            self.pause_button.config(text="Resume" if self.paused else "Pause")
    
    def restart_game(self):
        self.game.reset_game()
        self.paused = False
        self.level = 1
        self.speed = self.initial_speed
        self.pause_button.config(text="Pause")
        self.canvas.delete('all')
        self.draw_grid()
        self.draw_snake()
        self.draw_food()
        self.update_display()
    
    def game_over(self):
        message = f"Game Over!\n\nScore: {self.game.score}\nLevel: {self.level}\nLength: {self.game.snake.length}"
        if self.game.score == self.high_score and self.high_score > 0:
            message += "\n\n🏆 New High Score! 🏆"
        
        result = messagebox.askyesno("Game Over", message + "\n\nPlay again?")
        if result:
            self.restart_game()
        else:
            self.root.quit()


def main():
    root = tk.Tk()
    root.configure(bg='#2d5016')
    game_gui = SnakeGameGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()