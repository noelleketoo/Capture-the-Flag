from ctf_core import AgentState, GameState, Team, Action, Position
from .utils import go_to_position

class RRTStarAgent:
    _name = "RRTStarAgent"
    _side: Team

    def __init__(self, side: Team):
        self._side = side

    @property
    def name(self) -> str:
        return self._name

    def startup(self, initial_state: GameState):
        raise NotImplementedError

    def get_action(self, game_state: GameState, agent_state: AgentState) -> Action:
        raise NotImplementedError