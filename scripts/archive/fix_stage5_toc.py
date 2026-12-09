"""Promote Stage 5 headings to Kaggle's visible table-of-contents level."""
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = (ROOT/'notebooks/05_missing_modalities.ipynb',
             ROOT/'integrations/kaggle/datn-notebook/datn-notebook.ipynb')
PROMOTE = (
    '### 1. Đường học theo epoch',
    '### 2. Chất lượng khi đủ dữ liệu',
    '### 3. Độ nhạy khi thiếu modality',
    '### 4. Đóng gói kết quả',
    '### 5.1.', '### 5.2.', '### 5.3.', '### 5.4.',
    '### 6.1.', '### 6.2.', '### 6.3.', '### 6.4.',
)


def update(path):
    notebook = json.loads(path.read_text(encoding='utf-8'))
    changed = []
    for index, item in enumerate(notebook['cells']):
        source = ''.join(item['source'])
        if item['cell_type'] == 'markdown':
            lines = source.splitlines(keepends=True)
            for line_index, line in enumerate(lines):
                stripped = line.lstrip()
                if stripped.startswith('## Biểu đồ từ kết quả thực tế'):
                    indent = line[:len(line)-len(stripped)]
                    lines[line_index] = indent + '**Biểu đồ từ kết quả thực tế.**\n'
                    changed.append(index)
                else:
                    for heading in PROMOTE:
                        if stripped.startswith(heading):
                            lines[line_index] = line.replace('### ', '## ', 1)
                            changed.append(index)
                            break
            item['source'] = lines
        elif item['cell_type'] == 'code' and 'RUN_STAGE5_FINAL = True' in source:
            source = source.replace('RUN_STAGE5_FINAL = True',
                                    'RUN_STAGE5_FINAL = False', 1)
            item['source'] = source.splitlines(keepends=True)
            item['execution_count'], item['outputs'] = None, []
            changed.append(index)
    for index, item in enumerate(notebook['cells']):
        item.setdefault('id', f's5toc{index:03d}')
    notebook.setdefault('metadata', {}).setdefault('kaggle', {})['isGpuEnabled'] = False
    path.write_text(json.dumps(notebook, ensure_ascii=False, indent=1)+'\n', encoding='utf-8')
    kernel_metadata = path.parent/'kernel-metadata.json'
    if path.name == 'datn-notebook.ipynb' and kernel_metadata.is_file():
        config = json.loads(kernel_metadata.read_text(encoding='utf-8'))
        config['enable_gpu'] = False
        kernel_metadata.write_text(json.dumps(config, ensure_ascii=False, indent=2)+'\n',
                                   encoding='utf-8')
    return sorted(set(changed))


if __name__ == '__main__':
    for path in NOTEBOOKS:
        print(path, update(path))
