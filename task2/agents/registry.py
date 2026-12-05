from importlib import import_module
from inspect import signature

from agents.base_agent import BaseAgent
from agents.alphabeta_agent import AlphaBetaAgent
from agents.heuristic_alphabeta import HeuristicAlphaBetaAgent
from agents.heuristic_minimax import HeuristicMinimaxAgent
from agents.minimax_agent import MinimaxAgent


BUILTINS = {
    "Minimax": MinimaxAgent,
    "Alpha-Beta": AlphaBetaAgent,
    "Heuristic Minimax": HeuristicMinimaxAgent,
    "Heuristic Alpha-Beta": HeuristicAlphaBetaAgent,
}
DEPTHS = range(1, 5)


def available_agents():
    return list(BUILTINS)


def make_agent(key, player_id, depth=3):
    if key not in BUILTINS or type(player_id) is not int or player_id not in (1, 2):
        raise ValueError("Unknown agent or player")
    if type(depth) is not int or depth not in DEPTHS:
        raise ValueError("Select a depth from 1 to 4")
    return BUILTINS[key](player_id, max_depth=depth)


class AgentRegistry:
    def __init__(self, approved_modules=()):
        self.external = {}
        for name in approved_modules:
            if not name.isidentifier() or name.startswith("_"):
                raise ValueError("Use a short module name inside external_agents (no path or dots)")
            self.external[f"Guest: {name}"] = f"external_agents.{name}"

    def choices(self):
        return [*available_agents(), *self.external]

    def load_external(self, key, pid):
        if key not in self.external or type(pid) is not int or pid not in (1, 2):
            raise ValueError("Unknown or unapproved external seat")
        factory = getattr(import_module(self.external[key]), "create_agent", None)
        if not callable(factory):
            raise ValueError("Expected create_agent(player_id)")
        agent = factory(pid)
        if not isinstance(agent, BaseAgent) or type(agent.player_id) is not int or agent.player_id != pid:
            raise ValueError("Factory must return a BaseAgent for the requested player")
        signature(agent.get_action).bind(object())
        return agent
