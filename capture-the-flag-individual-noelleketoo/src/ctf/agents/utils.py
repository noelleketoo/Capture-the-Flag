from ctf_core import AgentState, Position, Velocity

# from README:
# implement the `go_to_position` method which produces a 
# velocity that the agent can use to move to get to the `goal_position`

def distance(a, b):
    return (a**2 + b**2)**0.5

def go_to_position(agent_state: AgentState, goal_position: Position) -> Velocity:
    curr = agent_state.position
    
    dx = goal_position[0] - curr[0]
    dy = goal_position[1] - curr[1]
    
    dist = distance(dx, dy)
    
    # I stop if super close to the goal
    if dist < 0.001:
        return (0.0, 0.0)
    
    max_s = agent_state.max_speed   # max speed
    
    # if we are close, then we need to slow down to not go over goal
    if dist < 0.1:
        gain = 10.0  
        vx = dx * gain
        vy = dy * gain

        vm = distance(vx, vy)
        if vm > max_s:
            vx = (vx / vm) * max_s
            vy = (vy / vm) * max_s
    else:
        speed = min(max_s, dist) 
        vx = (dx / dist) * speed
        vy = (dy / dist) * speed
    
    return (vx, vy)