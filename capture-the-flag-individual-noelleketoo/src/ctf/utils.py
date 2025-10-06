from ctf.agents import RRTAgent, RRTStarAgent, TeleopAgent, WaypointAgent
from ctf_core import Team, Config, AgentProtocol, DefenseBot
from enum import Enum
from yaml import safe_load

class AgentId(str, Enum):
    RRT = "rrt"
    RRT_STAR = "rrt_star"
    TELEOP = "teleop"
    WAYPOINT = "waypoint"
    DEFENSE = "defense"

def parse_config(config_path: str):
    with open(config_path, 'r') as file:
        config = safe_load(file)

    red_config_data = config.get('red', [])
    blue_config_data = config.get('blue', [])
    world_config_data = config.get('world', {})
    config = Config()

    config.red_team_agent_ids = red_config_data
    config.blue_team_agent_ids = blue_config_data
    config.red_team_agent_positions = list(map(tuple, world_config_data.get('red', {}).get('agents', [])))
    config.blue_team_agent_positions = list(map(tuple, world_config_data.get('blue', {}).get('agents', [])))
    config.red_team_flag_positions = list(map(tuple, world_config_data.get('red', {}).get('flags', [])))
    config.blue_team_flag_positions = list(map(tuple, world_config_data.get('blue', {}).get('flags', [])))
    config.red_team_capture_point_positions = list(map(tuple, world_config_data.get('red', {}).get('capture_points', [])))
    config.blue_team_capture_point_positions = list(map(tuple, world_config_data.get('blue', {}).get('capture_points', [])))
    config.rate_hz = world_config_data.get('rate_hz', 60)
    config.debug = world_config_data.get('debug', False)

    return  config

def get_team_agent_types(config: Config, side: Team) -> list[type[AgentProtocol]]:
    agent_map = {
        AgentId.RRT: RRTAgent,
        AgentId.RRT_STAR: RRTStarAgent,
        AgentId.TELEOP: TeleopAgent,
        AgentId.WAYPOINT: WaypointAgent,
        AgentId.DEFENSE: DefenseBot,
    }

    agent_ids = config.red_team_agent_ids if side == Team.RED else config.blue_team_agent_ids
    agents = [agent_map[AgentId(agent_id)] for agent_id in agent_ids]

    return agents