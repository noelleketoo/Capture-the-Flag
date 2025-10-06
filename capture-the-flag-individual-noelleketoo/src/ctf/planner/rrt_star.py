from typing import Callable, Optional, override

from ctf_core import Position, point_is_free, segment_is_free

from ctf.planner.node import Node
from ctf.planner.rrt  import RRT, ExpansionError

class RRTStar(RRT):
    nodes: list[Node]

    def __init__(self, start_position: Position):
        super().__init__(start_position)

    def expand_tree_to(
            self,
            goal_position: Position,
            sampler: Callable[[Position, Position], Position],
            distance_tolerance: float,
            step_size: float,
            max_iters: int,
            neighborhood_radius: float = 5.0,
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

        # While the tree is not close enough to the goal position:
        #   Find a new collision-free node to add to the tree
        #       (a) Pick a new position to expand the tree towards using your sampler
        #       (b) Clamp the new position's distance from the tree to be [0, step_size)
        #       (c) Determine if moving to this position is collision free.
        #
        #   For all nearby nodes in the neighborhood radius (use a constant for now, there's a theoretically determined
        #   value that I'll look into)
        #       (a) Choose the best parent that is collision-free
        #       (b) Rewire: Improve nearby neighbors using n_new as a parent

        self.nodes = [Node(position=self.start_position, parent=None, cost=0.0)]
        
        # if agent is unable to occupy goal position
        if not point_is_free(goal_position):
            return ExpansionError.GoalObstacleIntersection

        for _ in range(max_iters):
            # if tree is close enough to the goal position
            to_goal = min(self.get_dist(node.position, goal_position) for node in self.nodes)
            if to_goal <= distance_tolerance:
                return None
            
            new_pos = sampler(self.start_position, goal_position)   #getting new pos
            new_nearest = self.get_nearest_node(new_pos)
            
            # I go to new position, checking conditions
            new_dist = self.get_dist(new_nearest.position, new_pos)
            if new_dist <= step_size:
                curr = new_pos
            else:
                dx = new_pos[0] - new_nearest.position[0]
                dy = new_pos[1] - new_nearest.position[1]
                factor = step_size / new_dist
                curr = (new_nearest.position[0] + dx * factor, new_nearest.position[1] + dy * factor)
            
            if not segment_is_free(new_nearest.position, curr):
                continue
            
            # finding neighbors
            q_near_nodes = []
            for node in self.nodes:
                if self.get_dist(node.position, curr) <= neighborhood_radius:
                    q_near_nodes.append(node)
            
            # finding ideal parent
            best_parent = new_nearest
            min_cost = new_nearest.cost + self.get_dist(new_nearest.position, curr)
            
            for node in q_near_nodes:
                potential_cost = node.cost + self.get_dist(node.position, curr)
                if potential_cost < min_cost and segment_is_free(node.position, curr):
                    best_parent = node
                    min_cost = potential_cost
            
            # adding parent and curr to tree
            new_node = Node(position=curr, parent=best_parent, cost=min_cost)
            self.nodes.append(new_node)
            
            # we have a new parent and improving neighbors
            for node in q_near_nodes:
                if node != best_parent:  
                    new_c = new_node.cost + self.get_dist(new_node.position, node.position)
                    if new_c < node.cost and segment_is_free(new_node.position, node.position):
                        node.parent = new_node
                        node.cost = new_c

        return ExpansionError.MaxIterationsExceeded
