import ast


def validate_python(source):
    if not source.strip():
        raise ValueError('Empty source code')
    try:
        tree = ast.parse(source)
        compile(tree, '<generated>', 'exec')
    except (SyntaxError, ValueError) as exc:
        raise ValueError(f'Invalid Python: {exc}') from exc
    return tree
