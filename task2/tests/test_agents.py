import pytest
from core.constants import Action, Direction, GameConfig
from core.game_state import GameState, TankState, BaseState, BulletState
from core.game_engine import GameEngine
from agents.minimax_agent import MinimaxAgent
from agents.alphabeta_agent import AlphaBetaAgent
from agents.heuristic_minimax import HeuristicMinimaxAgent
from agents.heuristic_alphabeta import HeuristicAlphaBetaAgent


def create_endgame_state() -> GameState:
    """Small tactical scenario where P1 tank faces P2 tank (1 HP) with open line of fire."""
    return GameState(
        rows=13,
        cols=13,
        tanks={
            1: TankState(player_id=1, row=7, col=6, direction=Direction.UP, hp=2),
            2: TankState(player_id=2, row=5, col=6, direction=Direction.DOWN, hp=1),
        },
        bases={
            1: BaseState(player_id=1, row=12, col=6, hp=9),
            2: BaseState(player_id=2, row=0, col=6, hp=9),
        },
        walls={},
        bullets=[],
        current_player=1,
        turn_count=0,
    )


def create_dodge_bullet_state() -> GameState:
    """Enemy bullet is 2 cells above P1 tank; P1 should sidestep instead of staying."""
    return GameState(
        rows=13,
        cols=13,
        tanks={
            1: TankState(player_id=1, row=7, col=6, direction=Direction.LEFT, hp=1),
            2: TankState(player_id=2, row=2, col=6, direction=Direction.DOWN, hp=6),
        },
        bases={
            1: BaseState(player_id=1, row=12, col=6, hp=9),
            2: BaseState(player_id=2, row=0, col=6, hp=9),
        },
        walls={},
        bullets=[BulletState(owner_id=2, row=5, col=6, direction=Direction.DOWN)],
        current_player=1,
        turn_count=0,
    )


def test_minimax_and_alphabeta_equivalence():
    """Alpha-Beta must find the exact same optimal value as Minimax with fewer nodes."""
    state = create_endgame_state()
    mm = MinimaxAgent(player_id=1, max_depth=3)
    ab = AlphaBetaAgent(player_id=1, max_depth=3)

    mm_action = mm.get_action(state)
    ab_action = ab.get_action(state)

    assert mm.last_best_value == pytest.approx(ab.last_best_value)
    assert ab.last_stats.nodes_explored < mm.last_stats.nodes_explored
    assert mm_action == Action.FIRE
    assert ab_action == Action.FIRE


def test_state_immutability_after_search():
    """AI search must never mutate the original GameState passed from GameEngine."""
    state = create_endgame_state()
    orig_hp = (state.tanks[1].hp, state.tanks[2].hp)
    orig_pos = (state.tanks[1].row, state.tanks[1].col)

    agent = HeuristicAlphaBetaAgent(player_id=1, max_depth=3, time_limit=None)
    agent.get_action(state)

    assert (state.tanks[1].hp, state.tanks[2].hp) == orig_hp
    assert (state.tanks[1].row, state.tanks[1].col) == orig_pos
    assert state.current_player == 1


def test_heuristic_agent_dodges_lethal_bullet():
    """Heuristic Alpha-Beta should move left/right to survive a lethal incoming bullet."""
    state = create_dodge_bullet_state()
    agent = HeuristicAlphaBetaAgent(player_id=1, max_depth=2, time_limit=None)
    action = agent.get_action(state)
    assert action in {Action.MOVE_LEFT, Action.MOVE_RIGHT}


def test_realtime_time_budget_respected():
    """Iterative Deepening must return a legal action within reasonable time budget."""
    state = create_endgame_state()
    agent = HeuristicAlphaBetaAgent(player_id=1, max_depth=6, time_limit=0.15)
    action = agent.get_action(state)
    assert isinstance(action, Action)
    assert agent.last_stats.execution_time < 0.35
    assert agent.last_stats.depth_reached >= 1