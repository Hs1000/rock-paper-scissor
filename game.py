from dataclasses import dataclass, field
from typing import Dict
import random

# --------------------------------------------------
# Mock Google ADK primitives
# --------------------------------------------------
class tool:
    def __init__(self, fn):
        self.fn = fn

    def __call__(self, *args, **kwargs):
        return self.fn(*args, **kwargs)


class Agent:
    def __init__(self, name: str, instructions: str, tools: list):
        self.name = name
        self.instructions = instructions
        self.tools = tools


# --------------------------------------------------
# Constants & Rules
# --------------------------------------------------
VALID_MOVES = {"rock", "paper", "scissors", "bomb"}

WIN_RULES = {
    "rock": {"scissors"},
    "scissors": {"paper"},
    "paper": {"rock"},
}


# --------------------------------------------------
# Game State
# --------------------------------------------------
@dataclass
class GameState:
    round: int = 1
    scores: Dict[str, int] = field(default_factory=lambda: {"user": 0, "bot": 0})
    bomb_used: Dict[str, bool] = field(default_factory=lambda: {"user": False, "bot": False})
    game_over: bool = False


# --------------------------------------------------
# TOOLS
# --------------------------------------------------
@tool
def validate_move(move: str, player: str, state: GameState) -> Dict:
    move = move.lower().strip()

    if move not in VALID_MOVES:
        return {"valid": False, "reason": "Invalid move"}

    if move == "bomb" and state.bomb_used[player]:
        return {"valid": False, "reason": f"{player} already used bomb"}

    return {"valid": True, "move": move}


@tool
def resolve_round(user_move: str, bot_move: str) -> Dict:
    if user_move == bot_move:
        return {"winner": "draw", "reason": "Same move played"}

    if "bomb" in (user_move, bot_move):
        winner = "user" if user_move == "bomb" else "bot"
        return {"winner": winner, "reason": "Bomb overrides all standard moves"}

    if bot_move in WIN_RULES[user_move]:
        return {"winner": "user", "reason": f"{user_move} beats {bot_move}"}

    return {"winner": "bot", "reason": f"{bot_move} beats {user_move}"}


@tool
def apply_invalid_round(state: GameState) -> Dict:
    """
    Handles invalid input by consuming the round.
    """
    state.round += 1
    if state.round > 3:
        state.game_over = True

    return {"round": state.round, "game_over": state.game_over}


@tool
def update_game_state(user_move: str, bot_move: str, result: Dict, state: GameState) -> Dict:
    if user_move == "bomb":
        state.bomb_used["user"] = True
    if bot_move == "bomb":
        state.bomb_used["bot"] = True

    if result["winner"] in ("user", "bot"):
        state.scores[result["winner"]] += 1

    state.round += 1
    if state.round > 3:
        state.game_over = True

    return {
        "round": state.round,
        "scores": state.scores.copy(),
        "game_over": state.game_over,
    }


# --------------------------------------------------
# Agent
# --------------------------------------------------
referee_agent = Agent(
    name="game_referee",
    instructions=(
        "Referee a game of Rock–Paper–Scissors–Plus. "
        "Validate moves, resolve rounds, update state, "
        "and explain outcomes clearly."
    ),
    tools=[
        validate_move,
        resolve_round,
        apply_invalid_round,
        update_game_state,
    ],
)


# --------------------------------------------------
# Bot Strategy
# --------------------------------------------------
def bot_decide(state: GameState) -> str:
    if not state.bomb_used["bot"] and state.bomb_used["user"]:
        return "bomb"
    return random.choice(["rock", "paper", "scissors"])


# --------------------------------------------------
# CLI Loop
# --------------------------------------------------
def run_game():
    state = GameState()

    print(
        "Rock–Paper–Scissors–Plus\n"
        "- Best of 3 rounds\n"
        "- Bomb usable once per player\n"
        "- Invalid input wastes the round\n"
    )

    while not state.game_over:
        print(f"\nRound {state.round}")
        user_input = input("Your move: ")

        validation = validate_move(user_input, "user", state)
        if not validation["valid"]:
            print(f"Invalid input: {validation['reason']}")
            apply_invalid_round(state)
            continue

        user_move = validation["move"]
        bot_move = bot_decide(state)

        result = resolve_round(user_move, bot_move)
        update_game_state(user_move, bot_move, result, state)

        print(f"You played: {user_move}")
        print(f"Bot played: {bot_move}")
        print(f"Outcome: {result['winner']} ({result['reason']})")

    print("\nGame Over")
    print(f"Final Score → You: {state.scores['user']} | Bot: {state.scores['bot']}")

    if state.scores["user"] > state.scores["bot"]:
        print("You win")
    elif state.scores["bot"] > state.scores["user"]:
        print("Bot wins")
    else:
        print("Draw")


# --------------------------------------------------
# Tests
# --------------------------------------------------
def test_game():
    state = GameState()

    assert validate_move("rock", "user", state)["valid"]
    assert not validate_move("invalid", "user", state)["valid"]

    apply_invalid_round(state)
    assert state.round == 2

    result = resolve_round("bomb", "scissors")
    update_game_state("bomb", "scissors", result, state)
    assert state.scores["user"] == 1
    assert state.bomb_used["user"]

    print("All tests passed")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        test_game()
    else:
        run_game()
