# CS182 Individual Programming Assignment 2: Capture the Flag

Welcome back to the CS182 Arcade! Over the course of the semester we'll be taking a deeper dive into many of the topics covered in lecture through the individual and programming assignments. In particular, we will focus on how to apply the knowledge you've learned in class for agent planning and learning in games.

For this series of assignments, we're especially interested in diving deep into _continuous state search_ and _motion planning_.

As always, we highly recommend reading through the entire assignment and the stencil code before beginning with any parts of the assignment.

## Game

In the individual and group assignments, you will be playing a _simultaneous_ game in a continuous world with _translationally holonomic_ agents. Looking at the keywords one by one:

-   A _simultaneous game_ is one in which agents take their actions at the same time, as opposed to one after another.
-   Informally, an agent is said to be _holonomic_ if it is freely able to translate and rotate in space. An agent is said to be _translationally holonomic_ if it can freely translate in space but its rotation is constrained.

<details>
  <summary>Examples of Holonomic Robots</summary>

A ground robot equipped with [Mecanum wheels](https://en.wikipedia.org/wiki/Mecanum_wheel) is said to be holonomic since it can move forward, backwards, side-to-side and rotate in-place. A [quadcopter](https://en.wikipedia.org/wiki/Quadcopter) is translationally holonomic since it is able to move up, down, left, and right. A quadcopter is not holonomic, however, since its roll and pitch are coupled with its forward and sideways motion.

</details>

For these assignments, you are tasked with developing a team of agents that cooperatively attempt to retrieve the opponent's "flags" while defending their own "flags". This requires you to be able to navigate this team of agents in continuous space, unlike the discrete gridworld you played with in Segmentation.

### World Structure

The game takes place in $W$-meter by $H$-meter rectangular arena. The origin of the world is placed at the center of the arena and walls are placed around the outside of the arena to prevent agents from moving out of bounds.

<div align="center">
    <img src="docs/imgs/world.png" alt="world" width="500"/>

Agents of a team are represented as squares of the the team's color. Teams attempt to defend the flags (circles) of their color from being picked up. Capture points are shown as annuli of the same color as the flag that they can claim.

</div>

### Player Movement

Agents can move freely though the world and are affected by collisions with walls and other agents. An agent's velocity can be controlled directly via `Action(...)`. When an agent does not have a flag, they are able to move at a maximum speed. Upon picking up a flag, this maximum speed is reduced. The maximum speed than an agent can currently travel can be queried off the `max_speed` property on the `AgentState`.

### Capturing Flags

An agent can capture a flag if it is within a radius of the flag's location. This range is depicted as a white circle around a flag's location. Upon picking up a flag, the agent can now be "tagged" by the opposing team's agents. To do so, an agent of the opposing team must be within some radius of the agent's location. When an agent with a flag is tagged, the flag is dropped and the agent is frozen for [FILL IN] seconds.

## Code Structure

This repository contains two major directories of interest: `src` and `configs`.

### `src`

All of the code that you will be responsible for belongs here. In general, refrain from making destructive edits to the stencil code (unless otherwise indicated) to ensure compatibility with the autograder. Adding new files, functions, and methods is encouraged!

Adding additional external dependencies is not allowed without asking for permission on Ed; however, feel free to import any built-in Python module.

As you work through this assignment you'll find useful the exports from the `ctf_core` package which contains all of the game logic for this assignment. All of the classes, methods, and functions are documented and can be viewed in your IDE, by looking at the type stubs located in the package (`CTRL`/`CMD`-click on the package name in VSCode), or by using the `help` command in the Python REPL. Alternatively, the doc comments have been replicated and placed in the `docs` folder of this repository.

In particular, it would be good to familiarize yourself with the `GameState` and `Action` classes alongside the `segment_is_free` and `point_is_free` helper functions!

If you have any questions about what things do/how things work please feel free to post a question on [Ed](https://edstem.org/us/courses/82550/discussion)!

### `configs`

The positions of the agents, flags, and capture points alongside the policies used for each agent on a team are stored in the config files in the `configs` directory. Please feel free to create copies and modify these files as you work through the assignment to make sure things are working as expected!

## Tasks

For the individual portion of this assignment we'll restrict ourselves to playing Capture the Flag without any adversaries. In particular, by the end of this portion of the assignment you should have a policy that is able to route a single agent from a starting position to a flag and back to a capture point. To do so, we'll explore two highly related motion planning algorithms: RRT and RRT\*.

### RRT

Let's begin by taking a look at RRT. As you've seen in lecture, RRT stands for "rapidly-exploring random tree". The high-level idea behind RRT is that if we are able to efficiently sample points in our configuration space and check for collisions between points, then we can build a tree of connected points in our configuration space such that we can move from adjacent points in the tree in a collision-free manner! In our scenario, our configuration space is $[-W/2, W/2] \times -[H/2, H/2] \subseteq \mathbb{R}^2$, a space that we can very efficiently sample from. Furthermore, `ctf_core` provides useful helper functions that checks for collisions between our agent and any obstacles in the world. This makes implementing a motion planning algorithm like RRT very tractable and appealing.

Here's the pseudo-code for the RRT algorithm:

```
Procedure RRT
    Input:
        - q_init:             A point in the configuration space to start from
        - q_goal:             A point in the configuration space that you wish to reach (optional)
        - sampler:            A function that is able to sample a new point in the configuration space
        - check_collisions:   A function that is able to check if there is a collision free path between two points
        - distance_tolerance: How close to the goal point you want the tree to be before terminating construction
        - step_size:          An upper limit on the distance between two adjacent points in the constructed RRT

    tree = [start_position]
    while distance(tree, q_goal) >= distance_tolerance:
        Sample a new point in the configuration space: `q_rand`
        Find the nearest vertex in `tree` to `q_rand`: `q_near`
        Step in the direction of `q_rand` from `q_near` by at most `step_size`: `q_new`
        If there are no collisions when moving from `q_near` to `q_new`, add `q_new` to `tree`, otherwise, discard `q_new`
```

-   In `src/ctf/planner/rrt.py`, implement the `__init__` and `expand_tree_to` method that builds your RRT rooted at `start_position` to the `goal_position`.

Once you have an RRT, we can use it to determine waypoints to route our agent with.

-   In `src/ctf/planner/rrt.py`, implement the `get_path` method that uses your built RRT to produce a list of waypoints that your agent can follow to navigate to the goal.

Now that you have a list of waypoints to follow, you can control your agent to follow them.

-   In `src/ctf/agents/utils.py`, implement the `go_to_position` method which produces a velocity that the agent can use to move to get to the `goal_position`

-   In `src/ctf/agents/rrt_agent.py`, use your `RRT` planner and `go_to_position` method to pick up and capture the opposing team's flag!

### RRT\*

One of the downsides of RRT is that the generated tree is often very web-like which leads to inefficient paths between points. RRT\* solves this problem by "re-wiring" the tree when a new node is added.

The RRT\* algorithm looks very similar in structure to RRT except for rewiring:

```
Procedure RRT*
    Input:
        - q_init:             A point in the configuration space to start from
        - q_goal:             A point in the configuration space that you wish to reach (optional)
        - sampler:            A function that is able to sample a new point in the configuration space
        - check_collisions:   A function that is able to check if there is a collision free path between two points
        - distance_tolerance: How close to the goal point you want the tree to be before terminating construction
        - step_size:          An upper limit on the distance between two adjacent points in the constructed RRT
        - neighbor_radius:    How far a node in the tree can be to be considered for re-wiring

    tree = [start_position]
    while distance(tree, q_goal) >= distance_tolerance:
        # RRT
        Sample a new point in the configuration space: `q_rand`
        Find the nearest vertex in `tree` to `q_rand`: `q_near`
        Step in the direction of `q_rand` from `q_near` by at most `step_size`: `q_new`

        If there are collisions when moving from `q_near` to `q_new`, discard `q_new` and continue

        # Rewiring
        Let `Q_near` be all vertices in `tree` within `neighbor_radius` of `q_new`
        Choose a parent `q_parent` from `Q_near` for `q_new` that minimizes the cost of the path from the root to `q_new`, checking for collisions
        Add `q_new` to `tree` with parent `q_parent`

        Check to see if the cost of reaching a vertex `q` in `Q_near` through `q_new` is now lower and still collision free, if so change the parent of `q` to `q_new`
```

-   In `src/ctf/planner/rrt_star.py`, implement the `__init__` and `expand_tree_to` method that builds your RRT rooted at `start_position` to the `goal_position`.

Retrieving the path from your tree and controlling your agent should be exactly the same, and therefore, should be handled by your `RRT` subclass.

-   In `src/ctf/agents/rrt_star.py`, use your `RRT*` planner and `go_to_position` method to pick up and capture the opposing team's flag!

## Installation

### `uv`

You should have `uv` installed from the previous programming assignment. If so, you should feel free to skip to [Installing Project Dependencies](#installing-project-dependencies). Otherwise, we've duplicated the instructions for installing `uv` below. We highly recommend that you use `uv` to manage your virtual environments for this course. Feel free to post on Ed or stop by office hours if you have any questions or trouble setting up your environment!

#### Installing `uv`

A headache-free way to start running the starter code is via the [`uv`](https://docs.astral.sh/uv/getting-started/installation/) package manager. To install (on Mac, Linux, WSL):

```
curl -LsSf https://astral.sh/uv/install.sh | sh
```

> [!NOTE]
> The above command requires `curl` installed! You'll most likely have this installed, already but if not it should be a small `brew/apt/pacman install` away. Alternatively, if you have `wget` already installed you can use
>
> ```
> wget -qO- https://astral.sh/uv/install.sh | sh
> ```

Alternative approaches exist to install `uv` which you are invited to explore in the [Astral documentation](https://docs.astral.sh/uv/getting-started/installation/).

#### Installing Project Dependencies

One of the major superpowers of `uv` is its ability to manage different versions of Python using a combination of virtual environments and configuration files. Initialize this project's virtual environment and install all the required dependencies by running the following command **in the root of your cloned GitHub repository**:

```
uv sync
```

> [!NOTE]
> You'll need to create a new virtual environment for each assignment!

This should install an appropriate Python version (3.13) and all the project's dependencies including `pytest`.

### Selecting your Python Interpreter

Using typed Python can highly improve your programming (and especially your debugging experience). To enable type checking in VSCode:

-   Open Settings (`CTRL`/`CMD` + `,`)
-   Search for `Type Checking Mode`
-   Set the mode to your desired level of strictness (`standard` is a good default!)

<div align="center">
    <img src="docs/imgs/type_checking.png" width="1000"/>
</div>

To ensure that all the type stubs are resolved for your installed dependencies, you have to select the correct Python interpreter. To do so:

-   Open the Command Pallette (`CTRL`/`CMD` + `SHIFT` + `P`)
-   Type and select `Python: Select Interpreter`
-   Choose the virtual environment located in the stencil directory.

<div align="center">
    <img src="docs/imgs/interpreter_selection.png" width="1000"/>
</div>

For this to be correctly detected, be sure that the opened folder in VSCode is your cloned Github repository!

#### Running the code

To run the starter code use:

```
uv run ctf [--help] [--config CONFIG]
```

> [!NOTE]
> Items surrounded in `[]` are optional arguments while those in `<>` are required!

Some helpful commands:

```bash
uv run ctf
```

To run the provided tests (or ones you created) use:

```
uv run pytest
```

> [!NOTE]
> No sourcing required! If you prefer the virtual environment folder to not be called `.venv` then you can pass a name to the `uv venv` command. However, this would require setting the `UV_PROJECT_ENVIRONMENT` variable to this name either prior to every `uv sync` and `uv run` command, exporting the variable in every terminal session, or using some external dependency to manage your environment variables like [`direnv`](https://direnv.net/).

## Tips and Debugging

We use `pytest` to write and run tests for your assignments. `pytest` comes with a ton of handy and useful flags to help you test and debug parts of your code! Here's a list of useful flags to pass to `pytest` when debugging your assignment.

### Selecting Tests

```
pytest                      # run all tests (auto-discovery)
pytest path/                # run tests under a directory
pytest tests/test_x.py      # run tests in a file
```

### Failure Control

```
pytest -x                  # stop after first failure
pytest --maxfail=3         # stop after 3 failures
pytest --lf                # run last-failed tests only
pytest --ff                # run failures first, then the rest
pytest --sw                # stepwise: stop on first fail, resume next time
```

### Output

```
pytest -q                  # quiet (less output)
pytest -v                  # verbose (test names)
pytest -vv                 # extra verbose
pytest -s                  # don't capture stdout/stderr (show prints)
pytest -rA                 # show summary for all outcomes (reasons)
pytest -l                  # show local variables in tracebacks
pytest --tb=short          # shorter tracebacks
pytest --tb=line           # one-line tracebacks
pytest --durations=10      # show 10 slowest tests
```

### Common Combinations

```
# Fail fast with clear reasons
pytest -x -vv -rA --tb=short

# Re-run only what failed last time, show prints
pytest --lf -s -vv

# Redirecting output to a file for readability
pytest -s > foo.txt
```
