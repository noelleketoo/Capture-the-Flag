import sys
import json
import threading
import queue

from argparse import ArgumentParser
from ctf_core import AgentProtocol, Config, GameState, Team
from ctf.utils import get_team_agent_types

class TeamManager:
    def __init__(self, agents: list[type[AgentProtocol]], side: Team):
        self.side = side
        self.agents = [agent(side) for agent in agents]
        pass

    def startup(self, state: GameState):
        """
        Called once at the beginning of the game to initialize any state or data structures that
        would be useful to know at the beginning of the game.
        """

        for agent in self.agents:
            agent.startup(state)

    def get_actions(self, game_state: GameState):
        return [
            agent.get_action(game_state, agent_state)
            for agent, agent_state in zip(
                self.agents, game_state.get_team_agents(self.side)
            )
        ]

    def _push_latest(self, q: queue.Queue, item):
        """Keep only the latest item in a bounded queue (size=1)."""
        try:
            q.put_nowait(item)
        except queue.Full:
            try:
                _ = q.get_nowait()
            except queue.Empty:
                pass
            q.put_nowait(item)

    def _reader_thread(self, latest_q: queue.Queue):
        for line in sys.stdin:
            s = line.strip()
            if not s:
                continue
            try:
                gs = GameState.from_json(s)
            except Exception as e:
                print(f"[Team {self.side}] bad GameState json: {e}", file=sys.stderr)
                continue
            self._push_latest(latest_q, gs)

        # EOF sentinel
        self._push_latest(latest_q, None)


def main():
    arg_parser = ArgumentParser()
    arg_parser.add_argument("config_json", type=str)
    arg_parser.add_argument("--side", type=str)
    args = arg_parser.parse_args()

    config = Config.from_json(args.config_json)
    side = Team.from_str(args.side)
    manager = TeamManager(get_team_agent_types(config, side), side)

    latest_game_state: queue.Queue = queue.Queue(maxsize=1)
    t = threading.Thread(target=manager._reader_thread, args=(latest_game_state,), daemon=True)
    t.start()
    inited = False

    while True:
        game_state = latest_game_state.get()
        if game_state is None:
            break

        if not inited:
            manager.startup(game_state)
            inited = True

        try:
            actions = manager.get_actions(game_state)
        except Exception as e:
            print(f"[Team {args.side}] get_actions error: {e}", file=sys.stderr)
            actions = []

        try:
            out = json.dumps([json.loads(action.to_json()) for action in actions])
            print(out, flush=True)
        except Exception as e:
            print(f"[Team {args.side}] action json error: {e}", file=sys.stderr)

if __name__ == "__main__":
    main()
