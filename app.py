# app.py -- completely fixed Snake game

import os
import random
import pygame
from pygame.locals import *

# --------- Config ----------
SIZE = 40
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 800
FPS = 4
# --------------------------

def resource_path(*parts):
    """Return path to resource located in ./resources relative to this file."""
    base = os.path.dirname(__file__)
    return os.path.join(base, 'resources', *parts)

def load_image(name, fallback_size=(SIZE, SIZE)):
    """Try several common extensions and return a Surface; fallback to colored rect if not found."""
    candidates = [name]
    if not name.lower().endswith(('.png', '.jpg', '.jpeg')):
        candidates += [name + ext for ext in ('.png', '.jpg')]
    for cand in candidates:
        path = resource_path(cand)
        if os.path.exists(path):
            img = pygame.image.load(path)
            if img.get_alpha():
                return img.convert_alpha()
            return img.convert()
    # fallback: simple colored surface so game doesn't crash
    surf = pygame.Surface(fallback_size)
    if 'apple' in name.lower():
        surf.fill((255, 0, 0))  # Red for apple
    elif 'block' in name.lower():
        surf.fill((0, 255, 0))  # Green for snake
    else:
        surf.fill((50, 50, 50))  # Gray for background
    return surf

def load_sound(name):
    path = resource_path(name)
    return pygame.mixer.Sound(path) if os.path.exists(path) else None

class Apple:
    def __init__(self, parent_screen, image):
        self.parent_screen = parent_screen
        self.image = image
        self.move()  # place apple at start

    def draw(self):
        self.parent_screen.blit(self.image, (self.x, self.y))

    def move(self, snake=None):
        """Move apple to a random position not occupied by snake"""
        cols = self.parent_screen.get_width() // SIZE
        rows = self.parent_screen.get_height() // SIZE
        
        while True:
            x = random.randint(0, cols - 1) * SIZE
            y = random.randint(0, rows - 1) * SIZE
            
            # Check if apple would be on snake
            if snake:
                on_snake = False
                for i in range(snake.length):
                    if x == snake.x[i] and y == snake.y[i]:
                        on_snake = True
                        break
                if on_snake:
                    continue  # Try again
            
            self.x, self.y = x, y
            break

class Snake:
    def __init__(self, parent_screen, image):
        self.parent_screen = parent_screen
        self.image = image
        self.direction = 'down'
        self.length = 1
        
        # Start snake in middle of screen
        start_x = (WINDOW_WIDTH // SIZE // 2) * SIZE
        start_y = (WINDOW_HEIGHT // SIZE // 2) * SIZE
        self.x = [start_x]
        self.y = [start_y]

    def move_left(self):
        if self.direction != 'right':  # Can't reverse into itself
            self.direction = 'left'

    def move_right(self):
        if self.direction != 'left':
            self.direction = 'right'

    def move_up(self):
        if self.direction != 'down':
            self.direction = 'up'

    def move_down(self):
        if self.direction != 'up':
            self.direction = 'down'

    def walk(self):
        """Move the snake one step in current direction"""
        # Move body segments (from tail to head)
        for i in range(self.length - 1, 0, -1):
            self.x[i] = self.x[i - 1]
            self.y[i] = self.y[i - 1]

        # Move head
        if self.direction == 'left':
            self.x[0] -= SIZE
        elif self.direction == 'right':
            self.x[0] += SIZE
        elif self.direction == 'up':
            self.y[0] -= SIZE
        elif self.direction == 'down':
            self.y[0] += SIZE

    def draw(self):
        """Draw all snake segments"""
        for i in range(self.length):
            self.parent_screen.blit(self.image, (self.x[i], self.y[i]))

    def increase_length(self):
        """Add a new segment to the snake"""
        # Add new segment at the end
        if self.length == 1:
            # First growth - add behind head
            if self.direction == 'left':
                new_x = self.x[0] + SIZE
                new_y = self.y[0]
            elif self.direction == 'right':
                new_x = self.x[0] - SIZE
                new_y = self.y[0]
            elif self.direction == 'up':
                new_x = self.x[0]
                new_y = self.y[0] + SIZE
            else:  # down
                new_x = self.x[0]
                new_y = self.y[0] - SIZE
        else:
            # Use current tail position
            new_x = self.x[-1]
            new_y = self.y[-1]
        
        self.x.append(new_x)
        self.y.append(new_y)
        self.length += 1

class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Snake Game")
        
        try:
            pygame.mixer.init()
        except Exception:
            pass  # audio not available; continue gracefully

        self.surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()

        # Load images with fallbacks (keeping your original assets)
        self.snake_image = load_image('block.png', (SIZE, SIZE))
        self.apple_image = load_image('apple.png', (SIZE, SIZE))
        
        # Load and scale background
        bg = load_image('background.jpg', (WINDOW_WIDTH, WINDOW_HEIGHT))
        self.background = pygame.transform.scale(bg, (WINDOW_WIDTH, WINDOW_HEIGHT))

        # Load sounds
        self.sounds = {
            'crash': load_sound('crash.mp3'),
            'ding': load_sound('ding.mp3'),
        }

        # Game state
        self.high_score = 0
        self.reset_game()

    def play_sound(self, sound_name):
        """Play sound if available"""
        sound = self.sounds.get(sound_name)
        if sound:
            try:
                sound.play()
            except Exception:
                pass

    def reset_game(self):
        """Reset game to initial state"""
        self.snake = Snake(self.surface, self.snake_image)
        self.apple = Apple(self.surface, self.apple_image)

    def is_collision(self, x1, y1, x2, y2):
        """Check if two positions collide"""
        return x1 == x2 and y1 == y2

    def render_background(self):
        """Draw background"""
        self.surface.blit(self.background, (0, 0))

    def update_game(self):
        """Main game update logic"""
        # Move snake
        self.snake.walk()
        
        # Check wall collisions
        head_x, head_y = self.snake.x[0], self.snake.y[0]
        if (head_x < 0 or head_x >= WINDOW_WIDTH or 
            head_y < 0 or head_y >= WINDOW_HEIGHT):
            self.play_sound('crash')
            return False  # Game over
            
        # Check self collision (head hitting body)
        for i in range(1, self.snake.length):
            if self.is_collision(head_x, head_y, self.snake.x[i], self.snake.y[i]):
                self.play_sound('crash')
                return False  # Game over

        # Check apple collision
        if self.is_collision(head_x, head_y, self.apple.x, self.apple.y):
            self.play_sound("ding")
            self.snake.increase_length()
            self.apple.move(snake=self.snake)  # Move apple to new position
            
            # Update high score
            current_score = self.snake.length - 1
            if current_score > self.high_score:
                self.high_score = current_score
        
        return True  # Game continues

    def draw_game(self):
        """Draw all game elements"""
        self.render_background()
        self.snake.draw()
        self.apple.draw()
        self.display_score()
        pygame.display.flip()

    def display_score(self):
        """Display current score and high score"""
        font = pygame.font.SysFont('arial', 30)
        current_score = self.snake.length - 1
        
        score_text = font.render(f"Score: {current_score}", True, (255, 255, 255))
        high_score_text = font.render(f"High Score: {self.high_score}", True, (255, 255, 0))
        
        self.surface.blit(score_text, (10, 10))
        self.surface.blit(high_score_text, (10, 50))

    def show_game_over(self):
        """Display game over screen"""
        self.render_background()
        font = pygame.font.SysFont('arial', 30)
        
        current_score = self.snake.length - 1
        line1 = font.render(f"Game Over! Score: {current_score}", True, (255, 255, 255))
        line2 = font.render(f"High Score: {self.high_score}", True, (255, 255, 0))
        line3 = font.render("Press Enter to play again or Escape to exit", True, (255, 255, 255))
        
        # Center the text
        y_start = WINDOW_HEIGHT // 2 - 60
        self.surface.blit(line1, (WINDOW_WIDTH // 2 - line1.get_width() // 2, y_start))
        self.surface.blit(line2, (WINDOW_WIDTH // 2 - line2.get_width() // 2, y_start + 40))
        self.surface.blit(line3, (WINDOW_WIDTH // 2 - line3.get_width() // 2, y_start + 80))
        
        pygame.display.flip()

    def run(self):
        """Main game loop"""
        running = True
        game_over = False

        while running:
            # Handle events
            for event in pygame.event.get():
                if event.type == QUIT:
                    running = False
                    
                elif event.type == KEYDOWN:
                    if event.key == K_ESCAPE:
                        running = False
                        
                    elif event.key == K_RETURN and game_over:
                        # Restart game
                        game_over = False
                        self.reset_game()
                        
                    elif not game_over:
                        # Control snake
                        if event.key == K_LEFT:
                            self.snake.move_left()
                        elif event.key == K_RIGHT:
                            self.snake.move_right()
                        elif event.key == K_UP:
                            self.snake.move_up()
                        elif event.key == K_DOWN:
                            self.snake.move_down()

            # Update game state
            if not game_over:
                if not self.update_game():
                    game_over = True
                self.draw_game()
            else:
                self.show_game_over()

            # Control frame rate
            self.clock.tick(FPS)

        pygame.quit()

if __name__ == '__main__':
    game = Game()
    game.run()