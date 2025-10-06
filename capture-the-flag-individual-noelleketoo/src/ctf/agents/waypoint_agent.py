from ctf_core import GameState, AgentState, Action, Position, Team
from ctf.agents.utils import go_to_position

class WaypointAgent:
    def __init__(self, side: Team, target_position: Position = (0, 0)):
        self._name = "WaypointAgent"
        self._side = side
        self.target_position = target_position

    @property
    def name(self) -> str:
        return self._name

    def startup(self, initial_state: GameState):
        pass

    def get_action(self, game_state: GameState, agent_state: AgentState) -> Action:
        return Action(agent_state.id, go_to_position(agent_state, self.target_position))