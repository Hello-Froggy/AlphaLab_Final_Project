"""Run the reproducible protective-put project baseline and write JSON results."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from alphalab.risk.protective_put import ProtectivePutInputs, evaluate_protective_put


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="outputs/protective_put_demo.json")
    parser.add_argument("--paths", type=int, default=50_000)
    parser.add_argument("--seed", type=int, default=20_270_101)
    args = parser.parse_args()
    result = evaluate_protective_put(ProtectivePutInputs(paths=args.paths, seed=args.seed))
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"Wrote {output}")
    print(f"Unhedged CVaR 95%: {result['comparison']['unhedged']['cvar_95_loss']:.2%}")
    print(f"Hedged CVaR 95%:   {result['comparison']['hedged']['cvar_95_loss']:.2%}")


if __name__ == "__main__":
    main()
