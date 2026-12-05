import re
import uuid
from pathlib import Path, PurePosixPath

RESERVED = {'requirements.txt', 'manifest.json'}


def validate_path(value: str) -> str:
    if not isinstance(value, str) or len(value) > 240:
        raise ValueError('Invalid file path')
    parts = value.split('/')
    if not parts or any(not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]*', p) for p in parts):
        raise ValueError(f'Unsafe file path: {value!r}')
    path = PurePosixPath(value)
    if path.suffix != '.py' or value in RESERVED:
        raise ValueError('Only Python source files are supported')
    return str(path)


class FileManager:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def create_workspace(self, name):
        slug = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')[:48] or 'project'
        path = self.root / f'{slug}-{uuid.uuid4().hex[:12]}'
        path.mkdir(mode=0o700, exist_ok=False)
        return path

    def write(self, workspace, relative, content, *, metadata=False):
        if metadata:
            if relative not in RESERVED:
                raise ValueError('Invalid metadata path')
        else:
            relative = validate_path(relative)
        workspace = Path(workspace)
        if workspace.is_symlink() or workspace.resolve().parent != self.root:
            raise ValueError('Invalid workspace')
        target = workspace / relative
        parent = workspace
        for part in PurePosixPath(relative).parts[:-1]:
            parent = parent / part
            if parent.is_symlink():
                raise ValueError('Symlink not allowed')
            parent.mkdir(exist_ok=True)
        if not target.resolve().is_relative_to(workspace.resolve()):
            raise ValueError('Path outside workspace')
        with target.open('x', encoding='utf-8') as handle:
            handle.write(content)
        return target
