import random
import pytest

from ctf_core import run_headless, Config, Team, Position

def is_close(pos1: Position, pos2: Position, tol: float = 1e-3) -> bool:
    return ((pos1[0] - pos2[0]) ** 2 + (pos1[1] - pos2[1]) ** 2) ** 0.5 < tol

@pytest.mark.parametrize("seed", range(10))
def test_straight_line_trajectory(seed):
    random.seed(seed)
    config = Config()
    config.red_team_agent_ids = ["waypoint"]
    config.red_team_agent_positions = [(random.randint(0, 5), random.randint(0, 5))]

    state_queue = run_headless(config)
    min_distance = float('inf')
    for _ in range(500):
        state = state_queue.get(1000)
        if state is None:
            assert False, "No state received from the simulation."
        agent = state.get_team_agents(Team.RED)[0]
        min_distance = min(min_distance, (agent.position[0]**2 + agent.position[1]**2) ** 0.5)
        if (is_close(agent.position, (0, 0), tol=1e-3)):
            assert True, "Agent reached the target position."
            state_queue.stop()
            return

    assert False, f"Agent did not reach the target position within the time limit: {min_distance}"