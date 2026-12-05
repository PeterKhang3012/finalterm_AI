from copy import deepcopy
from types import SimpleNamespace

import pytest

from agents import heuristic_alphabeta
from agents.alphabeta_agent import AlphaBetaAgent
from agents.evaluator import StateEvaluator
from agents.heuristic_alphabeta import HeuristicAlphaBetaAgent
from agents.heuristic_minimax import HeuristicMinimaxAgent
from agents.minimax_agent import MinimaxAgent
from core.constants import Action, Direction, GameConfig, LOSS_SCORE, WIN_SCORE
from core.game_engine import GameEngine
from core.game_state import BaseState, BulletState, GameState, TankState, initial_state


AGENTS = (MinimaxAgent, AlphaBetaAgent, HeuristicMinimaxAgent, HeuristicAlphaBetaAgent)


def fixed_agent(kind, pid, depth):
    if kind is HeuristicAlphaBetaAgent:
        return kind(pid, depth, time_limit=None, use_move_ordering=False)
    return kind(pid, depth)


def arena(pid, max_turns=None):
    opponent = 3 - pid
    return GameState(
        rows=15, cols=15,
        tanks={pid: TankState(pid, 7, 4, Direction.RIGHT, 4),
               opponent: TankState(opponent, 7, 9, Direction.LEFT, 5)},
        bases={pid: BaseState(pid, 14, 0, 9), opponent: BaseState(opponent, 0, 14, 9)},
        walls={}, bullets=[], current_player=pid, turn_count=0,
        config=GameConfig(15, 15, max_turns=max_turns),
    )


@pytest.mark.parametrize("kind", AGENTS)
@pytest.mark.parametrize("pid", [1, 2])
@pytest.mark.parametrize("position", ["immediate win", "forced loss", "blocked turn"])
def test_tactical_search(kind, pid, position):
    state = arena(pid)
    opponent = 3 - pid
    if position == "immediate win":
        state.tanks[opponent].col = 6
        state.tanks[opponent].hp = 1
        expected_action, expected_score = Action.FIRE, WIN_SCORE + 20
    elif position == "forced loss":
        state.bases[pid].hp = 1
        state.bullets.append(BulletState(opponent, 14, 2, Direction.LEFT))
        expected_action, expected_score = None, LOSS_SCORE - 10
    else:
        state.bases[opponent] = BaseState(opponent, 6, 4, 1)
        expected_action, expected_score = Action.MOVE_UP, WIN_SCORE

    snapshot = deepcopy(state)
    agent = fixed_agent(kind, pid, 3)
    action = agent.get_action(state)
    assert state == snapshot
    assert action in GameEngine.get_legal_actions(state, pid)
    assert agent.last_best_value == expected_score
    if expected_action is not None:
        assert action == expected_action
    child = GameEngine.apply_action(state, pid, action)
    if position == "immediate win":
        assert GameEngine.winner(child) == pid
    elif position == "blocked turn":
        assert (child.tanks[pid].row, child.tanks[pid].col) == (7, 4)
        assert child.tanks[pid].direction == Direction.UP
        for reply in GameEngine.get_legal_actions(child, opponent):
            after_reply = GameEngine.apply_action(child, opponent, reply)
            assert GameEngine.winner(GameEngine.apply_action(after_reply, pid, Action.FIRE)) == pid
    else:
        for move in GameEngine.get_legal_actions(state, pid):
            after_move = GameEngine.apply_action(state, pid, move)
            for reply in GameEngine.get_legal_actions(after_move, opponent):
                assert GameEngine.winner(GameEngine.apply_action(after_move, opponent, reply)) == opponent


@pytest.mark.parametrize("pid", [1, 2])
@pytest.mark.parametrize("depth", [1, 2, 3, 4])
@pytest.mark.parametrize("plain,pruning", [(MinimaxAgent, AlphaBetaAgent),
                                          (HeuristicMinimaxAgent, HeuristicAlphaBetaAgent)])
def test_equal_root_on_matched_tree(pid, depth, plain, pruning):
    state = arena(pid)
    mm, ab = fixed_agent(plain, pid, depth), fixed_agent(pruning, pid, depth)
    if pruning is HeuristicAlphaBetaAgent:
        # Check even the nodes that AB will prune, without altering either search.
        frontier = [state]
        for _ in range(depth):
            children = []
            for parent in frontier:
                side = parent.current_player
                legal = GameEngine.get_legal_actions(parent, side)
                assert ab._filter_redundant_actions(parent, side) == legal
                children.extend(GameEngine.apply_action(parent, side, a) for a in legal)
            frontier = children
    assert mm.get_action(state) == ab.get_action(state)  # same tie order
    assert mm.last_best_value == pytest.approx(ab.last_best_value)
    assert ab.last_stats.nodes_explored <= mm.last_stats.nodes_explored


def test_filter_removes_only_identical_successor_in_blocked_fixture():
    state = arena(1)
    state.walls = {(7, 5): 3, (6, 4): 3}
    state.bullets.append(BulletState(1, 7, 7, Direction.RIGHT))
    agent = fixed_agent(HeuristicAlphaBetaAgent, 1, 2)
    legal = GameEngine.get_legal_actions(state, 1)
    retained = agent._filter_redundant_actions(state, 1)
    assert set(legal) - set(retained) == {Action.MOVE_RIGHT}
    stay = GameEngine.apply_action(state, 1, Action.STAY)
    assert GameEngine.apply_action(state, 1, Action.MOVE_RIGHT) == stay
    assert Action.MOVE_UP in retained
    assert GameEngine.apply_action(state, 1, Action.MOVE_UP) != stay


def test_visit_and_cutoff_counts_on_two_ply_draw_tree():
    state = arena(1, max_turns=2)
    mm, ab = MinimaxAgent(1, 4), AlphaBetaAgent(1, 4)
    for agent in (mm, ab):
        agent.get_action(state)
        assert agent.last_best_value == 0
    # Root excluded. AB visits six root children and 6+5*1 grandchildren.
    assert mm.last_stats.nodes_explored == 42
    assert ab.last_stats.nodes_explored == 17
    assert ab.last_stats.pruned_branches == 5


def test_live_heuristic_is_not_terminal_zero_sum_utility():
    state = arena(1)
    evaluator = StateEvaluator()
    assert evaluator.evaluate_basic(state, 1) == -1
    assert evaluator.evaluate_basic(state, 2) == 1
    # Shared tank distance (five cells) is penalized from both perspectives.
    total = sum(evaluator.evaluate_heuristic(state, pid) for pid in (1, 2))
    assert total == pytest.approx(-3.6 * 5)
    state.bases[1].hp = 0
    assert GameEngine.winner(state) == 2
    assert evaluator.evaluate_terminal(state, 1, 2) == LOSS_SCORE - 20
    assert evaluator.evaluate_terminal(state, 2, 2) == WIN_SCORE + 20


def test_partial_iteration_keeps_completed_value_and_counts_extra_work(monkeypatch):
    state = arena(2)
    expected = fixed_agent(HeuristicAlphaBetaAgent, 2, 1)
    expected_action = expected.get_action(state)
    assert expected_action != GameEngine.get_legal_actions(state, 2)[0]
    agent = HeuristicAlphaBetaAgent(2, 4, time_limit=1, use_move_ordering=False)

    def clock():
        return 2.0 if agent.last_stats.explored_depth == 2 else 0.0

    monkeypatch.setattr(heuristic_alphabeta, "time", SimpleNamespace(perf_counter=clock))
    assert agent.get_action(state) == expected_action
    assert agent.last_best_value == expected.last_best_value
    assert agent.last_stats.depth_reached == 1
    assert agent.last_stats.completed_depth == 1
    assert agent.last_stats.requested_depth == 4
    assert agent.last_stats.explored_depth == 2
    assert agent.last_stats.nodes_explored == expected.last_stats.nodes_explored + 2


def test_expiry_before_depth_one_returns_first_legal_action(monkeypatch):
    state = arena(1)
    agent = HeuristicAlphaBetaAgent(1, 4, time_limit=1)
    agent.time_limit = None
    agent.get_action(state)
    assert agent.last_best_value is not None
    agent.time_limit = 1
    ticks = iter([0.0, 2.0, 2.0])
    monkeypatch.setattr(heuristic_alphabeta, "time", SimpleNamespace(perf_counter=lambda: next(ticks)))
    assert agent.get_action(state) == GameEngine.get_legal_actions(state, 1)[0]
    assert agent.last_stats.depth_reached == agent.last_stats.nodes_explored == 0
    assert agent.last_stats.explored_depth == 0
    assert agent.last_best_value is None


@pytest.mark.parametrize("kind", AGENTS)
@pytest.mark.parametrize("depth", [0, -1, True, 1.5])
def test_invalid_depth_rejected(kind, depth):
    with pytest.raises(ValueError):
        fixed_agent(kind, 1, depth)


@pytest.mark.parametrize("budget", [-1, float("nan"), float("inf")])
def test_invalid_budget_rejected(budget):
    with pytest.raises(ValueError):
        HeuristicAlphaBetaAgent(1, 1, time_limit=budget)


@pytest.mark.parametrize("kind", AGENTS)
def test_short_tree_and_reused_agent_statistics(kind):
    agent = fixed_agent(kind, 1, 4)
    state = arena(1, max_turns=2)
    agent.get_action(state)
    stats = agent.last_stats
    assert agent.last_best_value == 0
    assert (stats.requested_depth, stats.completed_depth, stats.explored_depth) == (4, 4, 2)

    state.bases[1].hp = 0
    assert agent.get_action(state) == Action.STAY
    assert agent.last_best_value is None
    stats = agent.last_stats
    assert (stats.requested_depth, stats.completed_depth, stats.explored_depth) == (4, 0, 0)
    assert stats.nodes_explored == stats.pruned_branches == 0


@pytest.mark.parametrize("first,second", [(MinimaxAgent, AlphaBetaAgent),
                                         (AlphaBetaAgent, MinimaxAgent),
                                         (HeuristicMinimaxAgent, HeuristicAlphaBetaAgent),
                                         (HeuristicAlphaBetaAgent, HeuristicMinimaxAgent)])
def test_short_headless_match(first, second):
    state = initial_state(GameConfig(max_turns=8))
    agents = {1: fixed_agent(first, 1, 2), 2: fixed_agent(second, 2, 2)}
    for ply in range(8):
        pid = 1 + ply % 2
        assert state.current_player == pid and not GameEngine.is_terminal(state)
        parent = deepcopy(state)
        action = agents[pid].get_action(state)
        assert state == parent
        assert action in GameEngine.get_legal_actions(state, pid)
        state = GameEngine.apply_action(state, pid, action)
        assert state.turn_count == ply + 1
    assert GameEngine.is_terminal(state) and GameEngine.winner(state) is None
