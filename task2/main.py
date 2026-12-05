import argparse

from agents.registry import AgentRegistry
from game_controller import GameController
from ui.pygame_view import run


def main(argv=None):
    parser = argparse.ArgumentParser(description="Tank Battle AI")
    parser.add_argument("--approve-agent", metavar="NAME", action="append", default=[],
                        help="allow this reviewed external_agents.NAME module to execute locally")
    args = parser.parse_args(argv)
    try:
        registry = AgentRegistry(args.approve_agent)
    except ValueError as exc:
        parser.error(str(exc))
    run(GameController(registry=registry))


if __name__ == "__main__":
    main()
