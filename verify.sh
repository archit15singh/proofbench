#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p .work
out=$(mktemp -d "$PWD/.work/verification.XXXXXX")
echo "Evidence in $out"
python3 -m unittest discover -s tests
python3 bench.py pilot "$out/runs"
python3 agent.py --retry "$out/baseline" python3 "$PWD/baseline.py"
python3 bench.py replay "$out"/runs/*.json "$out"/baseline/round-?.json
python3 - "$out" <<'PY'
import sys
from pathlib import Path
from bench import load

out = Path(sys.argv[1])
count = 0
for folder in ('runs', 'baseline'):
    for path in sorted(Path(folder).glob('*.json')):
        saved = load(path)
        current = load(out/path)
        for key in ('suite','answers','previous'):
            if saved[key] != current[key]:
                sys.exit(f'{path} changed {key}')
        for key in ('rattle','flags','extensions'):
            if saved['tool'][key] != current['tool'][key]:
                sys.exit(f'{path} changed tool {key}')
        if saved['rows'].keys() != current['rows'].keys():
            sys.exit(f'{path} changed task set')
        for task, row in saved['rows'].items():
            for field in ('status','code','source'):
                if row.get(field) != current['rows'][task].get(field):
                    sys.exit(f'{path} changed {task} {field}')
            count += 1
    board = Path(folder)/'leaderboard.md'
    if board.read_bytes() != (out/board).read_bytes():
        sys.exit(f'{board} changed')
if count != 255:
    sys.exit(f'expected 255 results, got {count}')
print(f'{count} matching outcomes across local and archived runs')
PY
