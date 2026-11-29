"""Detect cycles among direct, module-level imports within a flat Python package."""

import argparse
import ast
import sys
from pathlib import Path


def local_imports(path: Path, package: str) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
    prefix = f"{package}."
    dependencies: set[str] = set()
    for node in tree.body:
        if isinstance(node, ast.Import):
            dependencies.update(
                alias.name.removeprefix(prefix).split(".", 1)[0]
                for alias in node.names if alias.name.startswith(prefix)
            )
        elif isinstance(node, ast.ImportFrom):
            if node.level == 1 and node.module:
                dependencies.add(node.module.split(".", 1)[0])
            elif (node.level == 1 and node.module is None) or (
                node.level == 0 and node.module == package
            ):
                dependencies.update(alias.name for alias in node.names)
            elif node.level == 0 and node.module and node.module.startswith(prefix):
                dependencies.add(node.module.removeprefix(prefix).split(".", 1)[0])
    return dependencies


def first_cycle(graph: dict[str, set[str]]) -> list[str] | None:
    checked: set[str] = set()
    stack: list[str] = []

    def visit(module: str) -> list[str] | None:
        if module in stack:
            return stack[stack.index(module):] + [module]
        if module in checked:
            return None
        stack.append(module)
        for dependency in sorted(graph[module]):
            cycle = visit(dependency)
            if cycle:
                return cycle
        stack.pop()
        checked.add(module)
        return None

    for module in graph:
        cycle = visit(module)
        if cycle:
            return cycle
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package_dir", type=Path)
    parser.add_argument("--graph", action="store_true", help="show direct internal edges")
    args = parser.parse_args()
    package_dir: Path = args.package_dir
    modules = {path.stem: path for path in sorted(package_dir.glob("*.py")) if path.stem != "__init__"}
    if not modules:
        parser.error(f"No Python modules in {package_dir}")
    graph = {name: local_imports(path, package_dir.name) & modules.keys() for name, path in modules.items()}
    print(f"{len(graph)} modules, {sum(map(len, graph.values()))} direct internal imports")
    if args.graph:
        for name, dependencies in graph.items():
            if dependencies:
                print(f"{name}: {', '.join(sorted(dependencies))}")
    cycle = first_cycle(graph)
    if cycle:
        print("Circular imports: " + " -> ".join(cycle), file=sys.stderr)
        return 1
    print("No direct module-level import cycles.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
