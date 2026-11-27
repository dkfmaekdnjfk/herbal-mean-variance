"""Run the packaged numerical workflows in separate interpreters (module names overlap)."""
import argparse
import importlib.metadata
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TASKS = {'theory': 'reproduce_models.py', 'beta': 'reproduce_models.py',
         'sensitivity': 'reproduce_models.py', 'cnki': 'reproduce_literature.py',
         'cxc': 'reproduce_literature.py'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--task', choices=['all'] + list(TASKS), default='all')
    args = parser.parse_args()
    tasks = list(TASKS) if args.task == 'all' else [args.task]
    out = ROOT / 'reproduced'
    out.mkdir(exist_ok=True)
    reports = []
    for task in tasks:
        proc = subprocess.run([sys.executable, str(HERE / TASKS[task]), task], cwd=ROOT,
                              text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        (out/f'{task}.log').write_text(proc.stdout)
        print(proc.stdout, flush=True)
        reports.append({'task': task, 'exit_code': proc.returncode})
        if proc.returncode:
            raise SystemExit(proc.returncode)
    report = {'python': sys.version.split()[0],
              'libraries': {n: importlib.metadata.version(n) for n in ('numpy','pandas','scipy','matplotlib','lxml')},
              'tasks': reports, 'passed': True}
    (out/'run_summary.json').write_text(json.dumps(report, indent=2)+'\n')
    print('PASS:', ', '.join(tasks))


if __name__ == '__main__':
    main()
