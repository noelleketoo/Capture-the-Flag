from argparse import ArgumentParser
from ctf_core import run, run_headless
from ctf.utils import parse_config

def main():
    parser = ArgumentParser(description="Capture the Flag")
    parser.add_argument(
        "--config",
        type=str,
        default="configs/teleop.yaml",
        help="Path to configuration file",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run in headless mode (no GUI)",
    )
    args = parser.parse_args()

    if not args.headless:
        run(parse_config(args.config))
    else:
        queue = run_headless(parse_config(args.config))
        while True:
            queue.get(timeout_ms=None)

if __name__ == "__main__":
    main()
