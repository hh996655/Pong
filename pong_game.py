import tkinter as tk
import random
import math
import time

# Game constants
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 600
PADDLE_WIDTH = 15
PADDLE_HEIGHT = 100
BALL_RADIUS = 8
INITIAL_BALL_SPEED = 5
MAX_BALL_SPEED = 15
PADDLE_SPEED = 8
道具_DURATION = 10000  # 10 seconds in milliseconds
道具_SPAWN_INTERVAL = 3  # Every 3 points
WINNING_SCORE = 11

# Game colors
BACKGROUND_COLOR = "#001f3f"
PADDLE_COLOR = "#00ffff"
BALL_COLOR = "#ffffff"
TEXT_COLOR = "#ffffff"
道具_COLORS = {
    "大拍": "#ff6b6b",
    "小拍": "#4ecdc4",
    "球速加快": "#45b7d1",
    "球速减慢": "#96ceb4",
    "磁吸球": "#feca57",
    "多球": "#ff9ff3"
}

class Paddle:
    def __init__(self, canvas, x, is_player=True):
        self.canvas = canvas
        self.x = x
        self.y = WINDOW_HEIGHT // 2 - PADDLE_HEIGHT // 2
        self.width = PADDLE_WIDTH
        self.height = PADDLE_HEIGHT
        self.is_player = is_player
        self.speed = PADDLE_SPEED
        self.normal_width = PADDLE_WIDTH
        self.normal_height = PADDLE_HEIGHT
        self.magnetic = False

        # Create gradient paddle
        self.id = self.canvas.create_rectangle(
            self.x, self.y,
            self.x + self.width, self.y + self.height,
            fill=self.get_gradient_color()
        )

    def get_gradient_color(self):
        if self.is_player:
            return "#00ffff"  # Cyan for player
        else:
            return "#ff6b6b"  # Red for AI

    def move(self, dy):
        self.y += dy
        # Boundary checking
        if self.y < 0:
            self.y = 0
        if self.y + self.height > WINDOW_HEIGHT:
            self.y = WINDOW_HEIGHT - self.height
        self.update()

    def update(self):
        self.canvas.coords(
            self.id,
            self.x, self.y,
            self.x + self.width, self.y + self.height
        )

    def resize(self, factor):
        # Resize paddle
        center_y = self.y + self.height // 2
        self.height = int(self.normal_height * factor)
        self.width = int(self.normal_width * factor) if factor != 1 else self.normal_width
        self.y = center_y - self.height // 2
        self.update()

    def reset_size(self):
        self.width = self.normal_width
        self.height = self.normal_height
        self.update()

class Ball:
    def __init__(self, canvas, x=WINDOW_WIDTH//2, y=WINDOW_HEIGHT//2):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.radius = BALL_RADIUS
        self.speed = INITIAL_BALL_SPEED
        self.dx = random.choice([-1, 1]) * self.speed
        self.dy = random.uniform(-0.5, 0.5) * self.speed
        self.trail = []
        self.max_trail_length = 10

        self.id = self.canvas.create_oval(
            self.x - self.radius, self.y - self.radius,
            self.x + self.radius, self.y + self.radius,
            fill=BALL_COLOR
        )

    def move(self):
        # Add trail
        self.trail.append((self.x, self.y))
        if len(self.trail) > self.max_trail_length:
            self.trail.pop(0)

        # Update position
        self.x += self.dx
        self.y += self.dy

        # Wall collision
        if self.y - self.radius <= 0 or self.y + self.radius >= WINDOW_HEIGHT:
            self.dy = -self.dy
            # Add sound effect
            self.play_sound()

        self.update()

    def update(self):
        self.canvas.coords(
            self.id,
            self.x - self.radius, self.y - self.radius,
            self.x + self.radius, self.y + self.radius
        )
        # Update trail
        self.update_trail()

    def update_trail(self):
        # Remove old trail
        for item in self.canvas.find_withtag("trail"):
            self.canvas.delete(item)
        # Draw new trail
        for i, (tx, ty) in enumerate(self.trail):
            alpha = (i + 1) / len(self.trail) * 0.3
            size = self.radius * alpha
            self.canvas.create_oval(
                tx - size, ty - size,
                tx + size, ty + size,
                fill=BALL_COLOR,
                tags="trail"
            )

    def collide_with_paddle(self, paddle):
        # Check collision
        if (self.x - self.radius <= paddle.x + paddle.width and
            self.x + self.radius >= paddle.x and
            self.y >= paddle.y and
            self.y <= paddle.y + paddle.height):

            # Calculate hit position on paddle
            hit_pos = (self.y - paddle.y) / paddle.height - 0.5
            # Change angle based on hit position
            self.dy = hit_pos * 8
            # Reverse direction
            self.dx = abs(self.dx) if paddle.is_player else -abs(self.dx)
            # Increase speed slightly
            if abs(self.dx) < MAX_BALL_SPEED:
                self.dx *= 1.05
            # Add sound effect
            self.play_sound()
            return True
        return False

    def reset(self, serve_to_player=True):
        self.x = WINDOW_WIDTH // 2
        self.y = WINDOW_HEIGHT // 2
        self.speed = INITIAL_BALL_SPEED
        self.dx = random.choice([-1, 1]) * self.speed if not serve_to_player else -self.speed
        self.dy = random.uniform(-0.5, 0.5) * self.speed
        self.trail.clear()

    def play_sound(self):
        # Simulate sound with beep (works on Windows)
        try:
            import winsound
            winsound.Beep(1000, 50)
        except:
            pass  # Ignore on non-Windows systems

class PowerUp:
    def __init__(self, canvas, power_up_type):
        self.canvas = canvas
        self.type = power_up_type
        self.x = random.randint(200, WINDOW_WIDTH - 200)
        self.y = random.randint(100, WINDOW_HEIGHT - 100)
        self.radius = 20
        self.spawn_time = time.time()

        self.id = self.canvas.create_oval(
            self.x - self.radius, self.y - self.radius,
            self.x + self.radius, self.y + self.radius,
            fill=道具_COLORS[self.type],
            outline="white",
            width=2
        )
        # Add text label
        self.text_id = self.canvas.create_text(
            self.x, self.y,
            text=self.get_short_name(),
            fill="white",
            font=("Arial", 10, "bold")
        )

    def get_short_name(self):
        names = {
            "大拍": "大",
            "小拍": "小",
            "球速加快": "快",
            "球速减慢": "慢",
            "磁吸球": "磁",
            "多球": "多"
        }
        return names.get(self.type, self.type)

    def update(self):
        # Rotate or animate the power-up
        pass

    def check_collision(self, paddle):
        distance = math.hypot(self.x - (paddle.x + paddle.width//2),
                               self.y - (paddle.y + paddle.height//2))
        return distance < self.radius + max(paddle.width, paddle.height)//2

class AI:
    def __init__(self, paddle, difficulty="normal"):
        self.paddle = paddle
        self.difficulty = difficulty
        self.reaction_time = 0.1  # Seconds

    def update(self, balls):
        if not balls:
            return

        # Focus on the main ball or closest ball
        target_ball = balls[0]

        if self.difficulty == "easy":
            # Random movement
            if random.random() < 0.02:
                dy = random.choice([-self.paddle.speed, self.paddle.speed, 0])
                self.paddle.move(dy)

        elif self.difficulty == "normal":
            # Basic prediction
            target_y = target_ball.y
            # Simple lead prediction
            lead = abs(target_ball.x - self.paddle.x) / abs(target_ball.dx) if target_ball.dx != 0 else 0
            predicted_y = target_ball.y + target_ball.dy * lead

            # Move towards predicted position
            if predicted_y > self.paddle.y + self.paddle.height // 2 + 10:
                self.paddle.move(self.paddle.speed)
            elif predicted_y < self.paddle.y + self.paddle.height // 2 - 10:
                self.paddle.move(-self.paddle.speed)

        elif self.difficulty == "hard":
            # Advanced prediction with occasional mistakes
            target_y = target_ball.y
            # More accurate lead prediction
            lead = abs(target_ball.x - self.paddle.x) / abs(target_ball.dx) if target_ball.dx != 0 else 0
            predicted_y = target_ball.y + target_ball.dy * lead

            # Add occasional error
            if random.random() < 0.05:
                predicted_y += random.uniform(-50, 50)

            # Move towards predicted position with higher speed
            if predicted_y > self.paddle.y + self.paddle.height // 2 + 5:
                self.paddle.move(self.paddle.speed * 1.2)
            elif predicted_y < self.paddle.y + self.paddle.height // 2 - 5:
                self.paddle.move(-self.paddle.speed * 1.2)

class PongGame:
    def __init__(self, root):
        self.root = root
        self.root.title("乒乓球人机对战")
        self.root.resizable(False, False)

        # Game state
        self.game_state = "menu"  # menu, playing, paused, game_over
        self.player_score = 0
        self.ai_score = 0
        self.current_set = 1
        self.sets_to_win = 1
        self.serve_count = 0
        self.last_power_up_score = 0

        # Create canvas
        self.canvas = tk.Canvas(
            root,
            width=WINDOW_WIDTH,
            height=WINDOW_HEIGHT,
            bg=BACKGROUND_COLOR
        )
        self.canvas.pack()

        # Create game objects
        self.player_paddle = Paddle(self.canvas, 50, is_player=True)
        self.ai_paddle = Paddle(self.canvas, WINDOW_WIDTH - 50 - PADDLE_WIDTH, is_player=False)
        self.balls = [Ball(self.canvas)]
        self.ai = AI(self.ai_paddle, difficulty="normal")
        self.power_ups = []
        self.active_power_ups = []

        # Create UI elements
        self.create_ui()

        # Bind keyboard events
        self.root.bind("<KeyPress>", self.key_press)
        self.root.bind("<KeyRelease>", self.key_release)
        self.keys_pressed = set()

        # Start game loop
        self.game_loop()

    def create_ui(self):
        # Score display
        self.score_text = self.canvas.create_text(
            WINDOW_WIDTH // 2, 30,
            text=f"{self.player_score} : {self.ai_score}",
            fill=TEXT_COLOR,
            font=("Arial", 24, "bold")
        )

        # Set display
        self.set_text = self.canvas.create_text(
            WINDOW_WIDTH // 2, 60,
            text=f"局数: {self.current_set}/{self.sets_to_win}",
            fill=TEXT_COLOR,
            font=("Arial", 14)
        )

        # Power-up timer
        self.power_up_timer = self.canvas.create_rectangle(
            WINDOW_WIDTH - 200, 10,
            WINDOW_WIDTH - 50, 30,
            fill="gray"
        )
        self.power_up_timer_text = self.canvas.create_text(
            WINDOW_WIDTH - 125, 20,
            text="",
            fill=TEXT_COLOR,
            font=("Arial", 10)
        )

        # Menu buttons
        self.menu_frame = tk.Frame(self.root)
        self.menu_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        self.title_label = tk.Label(
            self.menu_frame,
            text="乒乓球人机对战",
            font=("Arial", 32, "bold"),
            fg=TEXT_COLOR,
            bg=BACKGROUND_COLOR
        )
        self.title_label.pack(pady=20)

        self.start_button = tk.Button(
            self.menu_frame,
            text="开始游戏",
            font=("Arial", 16),
            command=self.start_game
        )
        self.start_button.pack(pady=10)

        self.difficulty_label = tk.Label(
            self.menu_frame,
            text="难度选择:",
            font=("Arial", 14),
            fg=TEXT_COLOR,
            bg=BACKGROUND_COLOR
        )
        self.difficulty_label.pack(pady=5)

        self.difficulty_var = tk.StringVar(value="normal")
        self.difficulty_menu = tk.OptionMenu(
            self.menu_frame,
            self.difficulty_var,
            "easy", "normal", "hard"
        )
        self.difficulty_menu.config(font=("Arial", 12))
        self.difficulty_menu.pack(pady=5)

        self.sets_label = tk.Label(
            self.menu_frame,
            text="局数设置:",
            font=("Arial", 14),
            fg=TEXT_COLOR,
            bg=BACKGROUND_COLOR
        )
        self.sets_label.pack(pady=5)

        self.sets_var = tk.StringVar(value="1")
        self.sets_menu = tk.OptionMenu(
            self.menu_frame,
            self.sets_var,
            "1", "3", "5"
        )
        self.sets_menu.config(font=("Arial", 12))
        self.sets_menu.pack(pady=5)

        # Pause button
        self.pause_button = tk.Button(
            self.root,
            text="暂停",
            font=("Arial", 12),
            command=self.toggle_pause
        )
        self.pause_button.place(x=10, y=10)
        self.pause_button.config(state=tk.DISABLED)

    def key_press(self, event):
        self.keys_pressed.add(event.keysym)

    def key_release(self, event):
        if event.keysym in self.keys_pressed:
            self.keys_pressed.remove(event.keysym)

    def update_player_paddle(self):
        if "w" in self.keys_pressed or "Up" in self.keys_pressed:
            self.player_paddle.move(-self.player_paddle.speed)
        if "s" in self.keys_pressed or "Down" in self.keys_pressed:
            self.player_paddle.move(self.player_paddle.speed)

    def start_game(self):
        self.game_state = "playing"
        self.player_score = 0
        self.ai_score = 0
        self.current_set = 1
        self.sets_to_win = int(self.sets_var.get())
        self.ai.difficulty = self.difficulty_var.get()
        self.menu_frame.place_forget()
        self.pause_button.config(state=tk.NORMAL)
        self.update_score()
        self.balls[0].reset(serve_to_player=True)

    def toggle_pause(self):
        if self.game_state == "playing":
            self.game_state = "paused"
            self.pause_button.config(text="继续")
        elif self.game_state == "paused":
            self.game_state = "playing"
            self.pause_button.config(text="暂停")

    def spawn_power_up(self):
        if (self.player_score + self.ai_score) // 道具_SPAWN_INTERVAL > self.last_power_up_score:
            power_up_types = list(道具_COLORS.keys())
            power_up = PowerUp(self.canvas, random.choice(power_up_types))
            self.power_ups.append(power_up)
            self.last_power_up_score = (self.player_score + self.ai_score) // 道具_SPAWN_INTERVAL

    def apply_power_up(self, power_up, paddle):
        # Remove power-up from display
        self.canvas.delete(power_up.id)
        self.canvas.delete(power_up.text_id)

        # Apply effect
        effect = {
            "type": power_up.type,
            "start_time": time.time(),
            "paddle": paddle
        }

        if power_up.type == "大拍":
            paddle.resize(1.5)
        elif power_up.type == "小拍":
            paddle.resize(0.7)
        elif power_up.type == "球速加快":
            for ball in self.balls:
                ball.dx *= 1.5
                ball.dy *= 1.5
        elif power_up.type == "球速减慢":
            for ball in self.balls:
                ball.dx *= 0.7
                ball.dy *= 0.7
        elif power_up.type == "磁吸球":
            paddle.magnetic = True
        elif power_up.type == "多球":
            # Add 1-2 more balls
            for _ in range(random.randint(1, 2)):
                new_ball = Ball(self.canvas)
                new_ball.reset(serve_to_player=random.choice([True, False]))
                self.balls.append(new_ball)

        self.active_power_ups.append(effect)
        self.update_power_up_timer()

    def update_power_up_timer(self):
        if self.active_power_ups:
            remaining = int(道具_DURATION - (time.time() - self.active_power_ups[-1]["start_time"]) * 1000)
            if remaining > 0:
                # Update timer bar
                bar_width = 150 * remaining // 道具_DURATION
                self.canvas.coords(self.power_up_timer, WINDOW_WIDTH - 200, 10, WINDOW_WIDTH - 200 + bar_width, 30)
                self.canvas.itemconfig(self.power_up_timer, fill=道具_COLORS[self.active_power_ups[-1]["type"]])
                self.canvas.itemconfig(self.power_up_timer_text, text=f"{remaining//1000}s")
            else:
                self.remove_power_up(self.active_power_ups.pop(0))
        else:
            self.canvas.coords(self.power_up_timer, WINDOW_WIDTH - 200, 10, WINDOW_WIDTH - 50, 30)
            self.canvas.itemconfig(self.power_up_timer, fill="gray")
            self.canvas.itemconfig(self.power_up_timer_text, text="")

    def remove_power_up(self, effect):
        if effect["type"] == "大拍" or effect["type"] == "小拍":
            effect["paddle"].reset_size()
        elif effect["type"] == "磁吸球":
            effect["paddle"].magnetic = False
        elif effect["type"] == "多球":
            # Remove extra balls, keep only one
            while len(self.balls) > 1:
                ball = self.balls.pop()
                self.canvas.delete(ball.id)

    def check_ball_out(self, ball):
        if ball.x - ball.radius <= 0:
            # Player lost, AI scores
            self.ai_score += 1
            self.serve_count += 1
            self.update_score()
            self.balls.remove(ball)
            self.canvas.delete(ball.id)
            # Check if AI wins the set
            if self.ai_score >= WINNING_SCORE and self.ai_score - self.player_score >= 2:
                self.end_set(winner="AI")
            else:
                # Serve
                self.serve()
            return True
        elif ball.x + ball.radius >= WINDOW_WIDTH:
            # AI lost, player scores
            self.player_score += 1
            self.serve_count += 1
            self.update_score()
            self.balls.remove(ball)
            self.canvas.delete(ball.id)
            # Check if player wins the set
            if self.player_score >= WINNING_SCORE and self.player_score - self.ai_score >= 2:
                self.end_set(winner="Player")
            else:
                # Serve
                self.serve()
            return True
        return False

    def serve(self):
        # Serve every 2 points
        if self.serve_count % 2 == 0:
            # Serve to player
            new_ball = Ball(self.canvas)
            new_ball.reset(serve_to_player=True)
            self.balls.append(new_ball)
        else:
            # Serve to AI
            new_ball = Ball(self.canvas)
            new_ball.reset(serve_to_player=False)
            self.balls.append(new_ball)

    def end_set(self, winner):
        if winner == "Player":
            self.current_set += 1
            if self.current_set > self.sets_to_win:
                self.game_over(winner="Player")
            else:
                self.reset_set()
        else:
            self.current_set += 1
            if self.current_set > self.sets_to_win:
                self.game_over(winner="AI")
            else:
                self.reset_set()

    def reset_set(self):
        self.player_score = 0
        self.ai_score = 0
        self.update_score()
        while self.balls:
            ball = self.balls.pop()
            self.canvas.delete(ball.id)
        self.serve()

    def game_over(self, winner):
        self.game_state = "game_over"
        self.pause_button.config(state=tk.DISABLED)

        # Show game over screen
        self.game_over_frame = tk.Frame(self.root)
        self.game_over_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        winner_text = "恭喜你获胜！" if winner == "Player" else "很遗憾，你输了。"
        self.winner_label = tk.Label(
            self.game_over_frame,
            text=winner_text,
            font=("Arial", 24, "bold"),
            fg=TEXT_COLOR,
            bg=BACKGROUND_COLOR
        )
        self.winner_label.pack(pady=20)

        self.final_score_label = tk.Label(
            self.game_over_frame,
            text=f"最终比分: {self.player_score} : {self.ai_score}",
            font=("Arial", 16),
            fg=TEXT_COLOR,
            bg=BACKGROUND_COLOR
        )
        self.final_score_label.pack(pady=10)

        self.play_again_button = tk.Button(
            self.game_over_frame,
            text="再来一局",
            font=("Arial", 16),
            command=self.play_again
        )
        self.play_again_button.pack(pady=10)

    def play_again(self):
        self.game_over_frame.place_forget()
        self.start_game()

    def update_score(self):
        self.canvas.itemconfig(self.score_text, text=f"{self.player_score} : {self.ai_score}")
        self.canvas.itemconfig(self.set_text, text=f"局数: {self.current_set}/{self.sets_to_win}")

    def game_loop(self):
        if self.game_state == "playing":
            # Update player paddle
            self.update_player_paddle()

            # Update AI paddle
            self.ai.update(self.balls)

            # Update balls
            balls_to_remove = []
            for ball in self.balls:
                ball.move()

                # Check collision with paddles
                if ball.collide_with_paddle(self.player_paddle) or ball.collide_with_paddle(self.ai_paddle):
                    pass

                # Check if ball is out
                if self.check_ball_out(ball):
                    balls_to_remove.append(ball)

            # Remove out balls
            for ball in balls_to_remove:
                if ball in self.balls:
                    self.balls.remove(ball)

            # Spawn power-ups
            self.spawn_power_up()

            # Update power-ups
            for power_up in self.power_ups[:]:
                power_up.update()
                # Check collision with paddles
                if power_up.check_collision(self.player_paddle):
                    self.apply_power_up(power_up, self.player_paddle)
                    self.power_ups.remove(power_up)
                elif power_up.check_collision(self.ai_paddle):
                    self.apply_power_up(power_up, self.ai_paddle)
                    self.power_ups.remove(power_up)

            # Update active power-ups timer
            self.update_power_up_timer()

        # Schedule next frame
        self.root.after(30, self.game_loop)  # ~33 FPS

if __name__ == "__main__":
    root = tk.Tk()
    game = PongGame(root)
    root.mainloop()