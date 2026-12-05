from agents.base_agent import BaseAgent
from core.constants import Action
from core.game_engine import GameEngine


class Sentry(BaseAgent):
    def get_action(self, state):
        legal = GameEngine.get_legal_actions(state, self.player_id)
        return Action.FIRE if Action.FIRE in legal else Action.STAY


def create_agent(player_id):
    return Sentry(player_id, name="Sentry")
