from ctf_core import AgentState, GameState, Team, Action, Position
from .utils import go_to_position
from ctf.planner.rrt import RRT
import random

class RRTAgent:
    _name = "RRTAgent"
    _side: Team

    def __init__(self, side: Team):
        self.side = side
        self.rrt_planner = None
        self.current_path = []
        self.current_waypoint_index = 0
        self.state = "go_to_flag"  # or "go_to_capture"
        self.target_flag = None

    @property
    def name(self) -> str:
        return self._name

    def startup(self, initial_state: GameState):
        """Initialize the agent with the starting game state"""
        # Find the opponent's flag to target
        opponent_flags = initial_state.flag_positions[Team.Blue if self.side == Team.Red else Team.Red]
        if opponent_flags:
            self.target_flag = opponent_flags[0]  # Target the first flag

    def simple_sampler(self, start_pos: Position, goal_pos: Position) -> Position:
        """Simple random sampler with bias towards goal"""
        if random.random() < 0.1:  # 10% chance to sample goal directly
            return goal_pos
        
        # Sample randomly in a reasonable area around start and goal
        min_x = min(start_pos[0], goal_pos[0]) - 10
        max_x = max(start_pos[0], goal_pos[0]) + 10
        min_y = min(start_pos[1], goal_pos[1]) - 10
        max_y = max(start_pos[1], goal_pos[1]) + 10
        
        return (random.uniform(min_x, max_x), random.uniform(min_y, max_y))

    def get_action(self, game_state: GameState, agent_state: AgentState) -> Action:
        """Get the action for this agent"""
        if not self.target_flag:
            return Action((0, 0))  # No target, stay still
        
        # Determine current goal based on state
        if self.state == "go_to_flag":
            goal_position = self.target_flag
            # Check if we've reached the flag
            distance_to_flag = ((agent_state.position[0] - self.target_flag[0])**2 + 
                              (agent_state.position[1] - self.target_flag[1])**2)**0.5
            if distance_to_flag < 1.0:  # Close enough to flag
                self.state = "go_to_capture"
                # Find our capture point
                our_capture_points = game_state.capture_point_positions[self.side]
                if our_capture_points:
                    goal_position = our_capture_points[0]
        else:  # go_to_capture
            our_capture_points = game_state.capture_point_positions[self.side]
            if our_capture_points:
                goal_position = our_capture_points[0]
            else:
                return Action((0, 0))
        
        # Check if we need a new path
        if not self.current_path or self.current_waypoint_index >= len(self.current_path):
            # Plan new path using RRT
            self.rrt_planner = RRT(agent_state.position)
            
            error = self.rrt_planner.expand_tree_to(
                goal_position=goal_position,
                sampler=self.simple_sampler,
                distance_tolerance=1.0,
                step_size=2.0,
                max_iters=500
            )
            
            if error is None:  # Success
                path = self.rrt_planner.get_path(
                    start_position=agent_state.position,
                    goal_position=goal_position,
                    distance_tolerance=2.0
                )
                if path:
                    self.current_path = path
                    self.current_waypoint_index = 0
                else:
                    # Direct movement if no path found
                    return Action(go_to_position(agent_state, goal_position))
            else:
                # Direct movement if RRT fails
                return Action(go_to_position(agent_state, goal_position))
        
        # Follow current path
        if self.current_path and self.current_waypoint_index < len(self.current_path):
            current_waypoint = self.current_path[self.current_waypoint_index]
            
            # Check if we've reached current waypoint
            distance_to_waypoint = ((agent_state.position[0] - current_waypoint[0])**2 + 
                                  (agent_state.position[1] - current_waypoint[1])**2)**0.5
            
            if distance_to_waypoint < 1.0:  # Close enough, move to next waypoint
                self.current_waypoint_index += 1
                if self.current_waypoint_index < len(self.current_path):
                    current_waypoint = self.current_path[self.current_waypoint_index]
                else:
                    # Reached end of path
                    return Action(go_to_position(agent_state, goal_position))
            
            # Move towards current waypoint
            return Action(go_to_position(agent_state, current_waypoint))
        
        # Fallback: direct movement
        return Action(go_to_position(agent_state, goal_position))