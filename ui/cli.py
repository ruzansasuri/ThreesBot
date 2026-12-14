
import argparse
import os
from src.enums import GameState, Messages
from src.game import GameEngine
from src.logs import Logs


logs = Logs()


class GameRunner:
    _game_engine: GameEngine = None

    def __init__(self):
        """Initialize the GameEngine class."""
        self._game_engine = GameEngine()

    def start_game(self):
        """Start and run the game."""
        # Create new game
        if self._game_engine is None:
            logs.error("Game engine not initialized")
            return       
        self._game_engine.setup_initial_state()
        
        # Main game loop
        while True:
            # Clear screen and show current state
            self.clear_screen()
            self.display_header()
            print(self._game_engine.get_board().render())
            self.display_game_info()
            game_info = self._game_engine.get_game_info()
            # Check if game is over
            if game_info and game_info['state'] != GameState.ONGOING:
                self.display_game_over()
                break
            
            # Get user input
            move = input("\nEnter move (l/r/u/d) or 'q' to quit: ").strip().lower()
            
            # Handle quit
            if move == 'q':
                print("Thanks for playing!")
                break
            
            # Parse and execute move
            direction, msg_direction = self._game_engine.parse_move_lrud(move)
            if direction:
                success = self._game_engine.make_move(direction)
                if not success:
                    logs.info(f"Invalid move in the {msg_direction} direction.")
                    input(f"❌ {Messages.BAD_MOVE} Press Enter...")
            else:
                logs.warning(f"Invalid input {move}")
                input(f"❓ {Messages.BAD_INPUT} Press Enter...")

    def display_header(self):
        print("🎮 Welcome to Threes!")
        print("Controls: l=Left, r=Right, u=Up, d=Down, q=Quit")
        print("-" * 40)
    
    def display_game_info(self):
        """Display current score and game info."""
        info = self._game_engine.get_game_info()
        print(f"\nScore: {info['score']}")
        print(f"Moves: {info['moves']}")
        print(f"Next tile: {' / '.join(str(t) for t in info['next_tiles'])}")

    def display_game_over(self):
        """Display game over message."""
        info = self._game_engine.get_game_info()
        print("\n" + "=" * 40)
        if info['state'] == 'WON':
            print("🎉 Congratulations! You won! 🎉")
        else:
            print("💀 GAME OVER! 💀")
        print(f"Final Score: {info['score']}")
        print(f"Total Moves: {info['moves']}")
        print("=" * 40)
    
    def clear_screen(self):
        """Clear the terminal screen."""
        os.system('cls' if os.name == 'nt' else 'clear')

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Play Threes.")
    parser.add_argument("--silent", action="store_true", help="don't write a debug log")
    if not parser.parse_args().silent:
        logs.start()
    game_runner = GameRunner()
    game_runner.clear_screen()
    game_runner.start_game()