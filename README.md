# Rock–Paper–Scissors–Plus – AI Game Referee
# Overview

This project implements a minimal AI referee for a short game of Rock–Paper–Scissors–Plus, played between a user and a bot. The referee is responsible for enforcing game rules, validating moves, tracking game state across rounds, and clearly communicating outcomes.
The solution is intentionally lightweight and self-contained, designed to demonstrate correct use of Google ADK agents and tools, clean state modeling, and clear separation between input handling, game logic, and responses.
The game runs in a simple conversational loop via the command line, as specified in the assignment.

# Game Rules

The game is played over three rounds
Valid moves are rock, paper, scissors, and bomb
Each player may use bomb once per game, bomb defeats all standard moves; bomb vs bomb results in a draw
Invalid input wastes the current round
The game ends automatically after the third round

# State Model

Game state is represented using an in-memory Python dataclass.
The state tracks:

Current round number
Scores for the user and the bot
Whether each player has used their bomb
Whether the game has ended
State is persisted across turns, passed explicitly to tools, and is not embedded in prompts or responses.

# Agent and Tool Design

The implementation follows a clear separation of responsibilities:

Input Interpretation
User input is treated as a candidate move and validated before any game logic is applied.
Game Logic (ADK Tools)
All validation and state mutation is handled through explicit tools:
# validate_move
Ensures moves are valid and enforces bomb usage limits.

# resolve_round
Determines the outcome of a round and provides a concise explanation.

# update_game_state
Updates scores, round count, bomb usage, and game termination status.

Each tool has a single responsibility and returns structured outputs to keep logic transparent and testable.

# Output Generation

The conversational loop presents clear, round-by-round feedback including:
Round number
Moves played
Winner and explanation

Final game result

# Bot Behavior

The bot uses a simple but intentional strategy:
If the user has already used their bomb and the bot has not, the bot may choose to use its bomb.
Otherwise, the bot selects a standard move at random.
This keeps the focus on referee logic while avoiding purely arbitrary behavior.
Technical Constraints Compliance

# Language: Python

# Framework / SDK: Google ADK concepts (agents and tools), mocked locally for execution

Tradeoffs

Google ADK primitives are mocked rather than imported directly to keep the project self-contained and runnable without external dependencies.

Bot strategy is intentionally simple to prioritize correctness, clarity, and rule enforcement over competitive play.
