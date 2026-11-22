
import ast


def parse_python_file(file_path: str) -> dict:
    with open(file_path, "r", encoding="utf-8", errors="replace") as file:
        source_code = file.read()

    result = {
        "file": file_path,
        "functions": [],
        "classes": [],
        "methods": [],
        "imports": [],
        "has_syntax_errors": False
    }

    try:
        tree = ast.parse(source_code, filename=file_path)
    except SyntaxError:
        result["has_syntax_errors"] = True
        return result

    class CodeVisitor(ast.NodeVisitor):

        def __init__(self):
            self.class_depth = 0

        def visit_ClassDef(self, node):
            result["classes"].append({
                "name": node.name,
                "start_line": node.lineno,
                "end_line": node.end_lineno or node.lineno
            })

            self.class_depth += 1
            self.generic_visit(node)
            self.class_depth -= 1

        def visit_FunctionDef(self, node):
            self._add_function(node)
            self.generic_visit(node)

        def visit_AsyncFunctionDef(self, node):
            self._add_function(node)
            self.generic_visit(node)

        def _add_function(self, node):
            item = {
                "name": node.name,
                "start_line": node.lineno,
                "end_line": node.end_lineno or node.lineno
            }

            if self.class_depth > 0:
                result["methods"].append(item)
            else:
                result["functions"].append(item)

        def visit_Import(self, node):
            result["imports"].append({
                "statement": ast.get_source_segment(source_code, node),
                "line": node.lineno
            })

        def visit_ImportFrom(self, node):
            result["imports"].append({
                "statement": ast.get_source_segment(source_code, node),
                "line": node.lineno
            })

    CodeVisitor().visit(tree)

    return result
