import json
import re
import shutil
from core.config import Config
from core.file_manager import FileManager, validate_path
from core.code_validator import validate_python
from agents.coder import CodingAgent


def validate_plan(plan):
    paths = [validate_path(f.path) for f in plan.files]
    if len(paths) > 12 or len(set(paths)) != len(paths):
        raise ValueError('Expected 1–12 unique Python files')
    if validate_path(plan.entry_point) not in paths:
        raise ValueError('Entry point must be a planned file')
    for a in paths:
        if any(b.startswith(a + '/') for b in paths):
            raise ValueError('Conflicting file paths')
    for dep in plan.dependencies:
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*(?:==[A-Za-z0-9][A-Za-z0-9_.+-]*)?', dep):
            raise ValueError(f'Unsupported dependency: {dep!r}')


class GenerationEngine:
    def __init__(self, coder=None, manager=None):
        self.coder = coder if coder is not None else CodingAgent()
        self.manager = manager if manager is not None else FileManager(Config.WORKSPACE)

    def generate(self, plan):
        validate_plan(plan)
        workspace = self.manager.create_workspace(plan.project_name)
        sources = {}
        try:
            for file in plan.files:
                generated = self.coder.generate_file(plan, file, sources.copy())
                if generated.path != file.path:
                    raise ValueError('Unexpected generated path')
                validate_python(generated.content)
                self.manager.write(workspace, file.path, generated.content)
                sources[file.path] = generated.content
            self.manager.write(workspace, 'requirements.txt', '\n'.join(plan.dependencies) + ('\n' if plan.dependencies else ''), metadata=True)
            manifest = {'plan': plan.model_dump(), 'files': list(sources), 'status': 'syntax_validated', 'executed': False}
            self.manager.write(workspace, 'manifest.json', json.dumps(manifest, indent=2), metadata=True)
            return workspace
        except Exception:
            shutil.rmtree(workspace)
            raise
