from typing import Callable, Optional
from enum import Enum
from collections import deque
from ctf_core import Position, point_is_free, segment_is_free

from ctf.planner.node import Node

class ExpansionError(Enum):
    MaxIterationsExceeded = 0
    GoalObstacleIntersection = 1

class RRT:
    nodes: list[Node]

    def __init__(self, start_position: Position):
        self.start_position = start_position
        self.nodes = []  # Initialize empty, will be populated in expand_tree_to

    @staticmethod
    def get_dist(start, end):
        return ((start[0] - end[0]) ** 2 + (start[1] - end[1]) ** 2) ** 0.5

    def get_nearest_node(self, position):
        nearest_node = self.nodes[0]
        min_dist = RRT.get_dist(position, nearest_node.position)
        for node in self.nodes:
            dist = RRT.get_dist(position, node.position)
            if dist < min_dist:
                nearest_node = node
                min_dist = dist
        return nearest_node


    def expand_tree_to(
            self,
            goal_position: Position,
            sampler: Callable[[Position, Position], Position],
            distance_tolerance: float,
            step_size: float,
            max_iters: int
        ) -> Optional[ExpansionError]:
        """
        Expands the tree to include a node within `distance_tolerance` of the `goal_position`

        Parameters:
            goal_position      - the position to expand the tree towards
            sampler            - a function which determines a new random position to have the tree expand towards
            distance_tolerance - the margin for which two positions x, y are considered "equal" in terms of
                                 reachability, i.e. x == y <=> ||x - y|| <= distance_tolerance
            step_size          - the maximum distance between new adjacent nodes in the tree
            max_iters          - the maximum number of position samples to consider

        Returns:
            None: if the `goal_position` was successfully expanded to
            ExpansionError.MaxIterationsExceeded: if the `goal_position` was not expanded to in under `max_iters`
            ExpansionError.GoalObstacleIntersection: if the agent is unable to occupy `goal_position`
        """
        self.nodes = [Node(self.start_position)]
        
        # if agent is unable to occupy goal position, it just wouldn't exist
        if not point_is_free(goal_position):
            return ExpansionError.GoalObstacleIntersection

        for _ in range(max_iters):  # going through iterations until max
            min_dist_to_goal = min(RRT.get_dist(node.position, goal_position) for node in self.nodes)
            if min_dist_to_goal <= distance_tolerance:
                return None
                
            rand = sampler(self.start_position, goal_position)
            nearest = self.get_nearest_node(rand)
            
            dist = RRT.get_dist(nearest.position, rand)
            if dist <= step_size:
                curr = rand # setting curr to the random we found earlier
            else:
                dx = rand[0] - nearest.position[0]
                dy = rand[1] - nearest.position[1]
                factor = step_size / dist
                curr = (nearest.position[0] + dx * factor, nearest.position[1] + dy * factor)

            if segment_is_free(nearest.position, curr):
                self.nodes.append(Node(curr, nearest))

        return ExpansionError.MaxIterationsExceeded

    def get_path(self, start_position: Position, goal_position, distance_tolerance: float) -> Optional[list[Position]]:
        """
        Determines a collision-free path from the `start_position` to the `goal_position` using the nodes of the RRT

        Parameters:
            start_position  - the position to start the path from
            goal_position   - the position to end the path at

        Returns:
            None: If `start_position` or `goal_position` are not within `distance_tolerance` of any node in the tree
            list[Position]: A `path` from `start_position` to `goal_position` consisting of positions in the tree.
                            Note: this path should consist only of positions already in the tree.
                            Therefore, `start_position` and `goal_position` may not appear in the path
        """

        # finding closest to the parameter start pos
        start = None
        min_start_dist = float('inf')
        for node in self.nodes:
            dist = RRT.get_dist(node.position, start_position)
            if dist <= distance_tolerance and dist < min_start_dist:
                start = node
                min_start_dist = dist
        
        if start is None:
            return None
        
        # I find the closest to goal
        goal = None
        min_goal_dist = float('inf')
        for node in self.nodes:
            dist = RRT.get_dist(node.position, goal_position)
            if dist <= distance_tolerance and dist < min_goal_dist:
                goal = node
                min_goal_dist = dist
        
        if goal is None:
            return None
        
        # build path backwards
        path = []
        current = goal
        while current is not None:
            path.append(current.position)
            current = current.parent
        
        # reverse because we build it backwards
        path.reverse()
        
        return path

        