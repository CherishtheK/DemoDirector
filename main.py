from models import Brief
import argparse
from pathlib import Path
from config import EXAMPLE, STYLES
from agent.orchestrator import run

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--trust-local", action="store_true", required=True)
    parser.add_argument("--project", type=Path, default=EXAMPLE)
    parser.add_argument("--plan", type=Path)
    parser.add_argument("--style", choices=STYLES, default="Midnight")
    parser.add_argument("--ai", action="store_true")
    parser.add_argument("--description", default=Brief().description)
    parser.add_argument("--features", default=Brief().features)
    parser.add_argument("--audience", default=Brief().audience)
    parser.add_argument("--seconds", type=int, default=20)
    parser.add_argument("--retries", type=int, default=1)
    parser.add_argument("--resume", type=Path)
    parser.add_argument("--redo")
    args = parser.parse_args()
    brief = None
    if args.ai:
        brief = Brief(
            description=args.description,
            features=args.features,
            audience=args.audience,
            seconds=args.seconds,
        )
    run(
        brief=brief,
        resume=args.resume,
        redo=args.redo,
        retries=args.retries,
        trusted=args.trust_local,
        root=args.project,
        plan=args.plan,
        style=STYLES[args.style],
    )
