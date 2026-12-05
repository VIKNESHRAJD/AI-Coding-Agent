import json
from unittest.mock import Mock
import pytest
from schemas.task_schema import TaskPlan
from schemas.code_schema import GeneratedFile
from core.file_manager import FileManager, validate_path
from core.code_validator import validate_python
from core.generation_engine import GenerationEngine, validate_plan
from agents.coder import CodingAgent


def plan():
    return TaskPlan(project_name='Demo', description='Demo project', language='Python', complexity='beginner', dependencies=[], steps=['Create program'], files=[{'path':'main.py','purpose':'Entry point'}], entry_point='main.py', testing_strategy=['Check result'], expected_output='Hello')

@pytest.mark.parametrize('path', ['../x.py','/tmp/x.py','a/../../x.py','a\\x.py','.env','requirements.txt','a//b.py'])
def test_bad_path(path):
    with pytest.raises(ValueError):
        validate_path(path)


def test_syntax():
    validate_python('print("hello")')
    with pytest.raises(ValueError):
        validate_python('def broken(')


def test_entry_point():
    p = plan()
    p.entry_point = 'missing.py'
    with pytest.raises(ValueError):
        validate_plan(p)


def test_dependency():
    p = plan()
    p.dependencies = ['--index-url=https://example.com']
    with pytest.raises(ValueError):
        validate_plan(p)


def test_no_overwrite(tmp_path):
    manager = FileManager(tmp_path)
    root = manager.create_workspace('demo')
    manager.write(root,'main.py','pass')
    with pytest.raises(FileExistsError):
        manager.write(root,'main.py','print(1)')


def test_generation(tmp_path):
    coder = Mock()
    coder.generate_file.return_value = GeneratedFile(path='main.py', content='print("hello")')
    root = GenerationEngine(coder, FileManager(tmp_path)).generate(plan())
    assert (root/'main.py').read_text() == 'print("hello")'
    assert json.loads((root/'manifest.json').read_text())['executed'] is False
    assert (root/'requirements.txt').exists()


def test_cleanup(tmp_path):
    coder = Mock()
    coder.generate_file.side_effect = RuntimeError('failed')
    with pytest.raises(RuntimeError):
        GenerationEngine(coder, FileManager(tmp_path)).generate(plan())
    assert not list(tmp_path.iterdir())


def test_coder_retry():
    llm = Mock()
    llm.generate_structured.side_effect = [GeneratedFile(path='main.py',content='def bad('), GeneratedFile(path='main.py',content='pass')]
    p = plan()
    assert CodingAgent(llm).generate_file(p,p.files[0],{}).content == 'pass'
    assert llm.generate_structured.call_count == 2
