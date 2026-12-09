"""Create the private Kaggle Stage 4 full-run notebook from the local source."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'notebooks/04_multimodal_transformer.ipynb'
OUTPUT = ROOT / 'integrations/kaggle/datn-stage4-full-evaluation/datn-stage4-full-evaluation.ipynb'


def main():
    notebook = json.loads(SOURCE.read_text(encoding='utf-8'))
    setup = notebook['cells'][1]
    source = ''.join(setup['source'])
    old = "RUN_MODE = 'smoke'"
    if source.count(old) != 1:
        raise ValueError('Expected exactly one Stage 4 run-mode setting')
    setup['source'] = source.replace(old, "RUN_MODE = 'full'", 1).splitlines(keepends=True)
    for cell in notebook['cells']:
        if cell['cell_type'] == 'code':
            cell['execution_count'] = None
            cell['outputs'] = []
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(OUTPUT)


if __name__ == '__main__':
    main()
