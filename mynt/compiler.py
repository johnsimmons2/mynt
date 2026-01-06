from __future__ import annotations

import json
from typing import Dict, List, Optional

import mynt.funchelper as fh
from mynt.logging import Logger, LogLevel
from mynt.parser import (
    ASTNodeType,
    AssignmentNode,
    BlockNode,
    ExpressionNode,
    FunctionNode,
    IdentifierNode,
    IfStatementNode,
    MCStatementNode,
    MyntError,
    NumberNode,
    ProgramNode,
    RunStatementNode,
)

lgl = Logger.log
lgll = LogLevel


class MyntCompilerError(MyntError):
    """Raised when compilation fails due to invalid source."""

    def __init__(self, message: str):
        super().__init__(message)


class Compiler:
    """Compile a parsed Mynt AST into a JSON structure consumable by datapack generation."""

    def __init__(self, ast: ProgramNode, filename: str):
        self.ast = ast
        self.filename = filename
        self.main: Optional[FunctionNode] = None
        self.load: Optional[FunctionNode] = None
        self.myntjson: Dict[str, object] = {
            "variables": [],
            "functions": {},
            "metadata": {},
        }

    # ---------- Validation helpers ----------
    def _validate_identifier(self, identifier: str):
        if not identifier:
            raise MyntCompilerError("Identifiers must not be empty.")

    def _existing_variable(self, name: str) -> Optional[Dict[str, object]]:
        for var in self.myntjson["variables"]:
            if var["name"] == name:
                return var
        return None

    def _register_variable(self, name: str, var_type: str, data=None, important: bool = False):
        self._validate_identifier(name)
        if self._existing_variable(name):
            raise MyntCompilerError(f"Variable '{name}' is defined more than once.")
        entry = {"name": name, "type": var_type}
        if data is not None:
            entry["data"] = data
        if important:
            entry["important"] = True
        self.myntjson["variables"].append(entry)

    def _ensure_known_variable(self, identifier: IdentifierNode):
        match = self._existing_variable(identifier.name)
        if not match:
            raise MyntCompilerError(f"Variable '{identifier.name}' is not defined.")
        return match

    # ---------- Expression evaluation ----------
    def _op(self, left, right, op):
        match op:
            case "+":
                return left + right
            case "-":
                return left - right
            case "*":
                return left * right
            case "/":
                return left / right
            case "%":
                return left % right
            case ">":
                return left > right
            case "<":
                return left < right
            case ">=":
                return left >= right
            case "<=":
                return left <= right
            case "==":
                return left == right
            case "!=":
                return left != right
            case _:
                return None

    def _evaluate(self, expression: ExpressionNode):
        if isinstance(expression, IdentifierNode):
            var = self._ensure_known_variable(expression)
            return var.get("data")
        if isinstance(expression, NumberNode):
            return expression.value
        if isinstance(expression, ExpressionNode):
            left = self._evaluate(expression.left)
            right = self._evaluate(expression.right)
            val = self._op(left, right, expression.operator)
            if val is not None:
                return val
            if expression.operator in ["and", "or", "nor"]:
                if expression.operator == "and":
                    return left and right
                if expression.operator == "or":
                    return left or right
                if expression.operator == "nor":
                    return not left or not right
            raise MyntCompilerError(f"Unknown operator: {expression.operator}")
        return getattr(expression, "value", expression)

    # ---------- Compilation helpers ----------
    def _compile_condition(self, condition_node: ExpressionNode) -> str:
        op = condition_node.operator
        left = condition_node.left
        right = condition_node.right
        numeric_only = op in [">", "<", ">=", "<="]

        if isinstance(left, IdentifierNode):
            var = self._ensure_known_variable(left)
            if numeric_only and var.get("type") != "number":
                raise MyntCompilerError(f"Variable '{left.name}' must be numeric for operator '{op}'.")
        if isinstance(right, IdentifierNode):
            var = self._ensure_known_variable(right)
            if numeric_only and var.get("type") != "number":
                raise MyntCompilerError(f"Variable '{right.name}' must be numeric for operator '{op}'.")

        # Pseudo-code hook: translate condition_node into Minecraft `execute if` syntax.
        # (Pseudo) command = f"execute if <condition> run function <then>"
        return f"#if {left} {op} {right}"

    def _compile_function(self, function_node: FunctionNode) -> List[str]:
        commands: List[str] = []
        if function_node.name == "main":
            self.main = function_node
        elif function_node.name == "load":
            self.load = function_node

        for statement in function_node.body:
            if isinstance(statement, RunStatementNode):
                delay = statement.delay or "0t"
                delay_val, unit = (delay[:-1], delay[-1]) if delay[-1] in ["s", "t"] else (delay, "t")
                command = fh.schedule(statement.function, delay_val, unit)
                commands.append(command)
                lgl(lgll.DEBUG, f"Added scheduled command: {command}")
            elif isinstance(statement, IfStatementNode):
                compiled_body = self._compile_function(statement.then)
                condition = self._compile_condition(statement.condition)
                commands.append(condition)
                commands.extend(compiled_body)
                if statement.otherwise:
                    # Pseudo-code for else branch; placeholder for future translation.
                    commands.append("#else")
                    commands.extend(self._compile_function(statement.otherwise))
            elif isinstance(statement, MCStatementNode):
                commands.append(statement.mcCommand)
                lgl(lgll.DEBUG, f"Added raw MC command: {statement.mcCommand}")
            else:
                raise MyntCompilerError(f"Unknown statement type: {statement.type}")

        self.myntjson["functions"][function_node.name] = commands
        return commands

    def _compile_assignment(self, assignment_node: AssignmentNode):
        if not isinstance(assignment_node, AssignmentNode):
            raise MyntCompilerError(f"Expected assignment node, received: {assignment_node}")

        data = None
        if hasattr(assignment_node.assignment, "type"):
            if assignment_node.assignment.type == ASTNodeType.BLOCK:
                data = json.loads(assignment_node.assignment.data)
            elif assignment_node.assignment.type == ASTNodeType.NUMBER:
                data = assignment_node.assignment.value
            elif assignment_node.assignment.type == ASTNodeType.RESOURCE:
                data = assignment_node.assignment.resource
        elif isinstance(assignment_node.assignment, str):
            data = assignment_node.assignment

        self._register_variable(
            assignment_node.variable,
            assignment_node.varType,
            data=data,
            important=getattr(assignment_node, "important", False),
        )

    # ---------- Public API ----------
    def compile(self):
        lgl(lgll.DEBUG, "Compiling Mynt program.")

        if not isinstance(self.ast, ProgramNode):
            raise MyntCompilerError("Root AST node must be a Program.")

        for statement in list(self.ast.statements):
            if isinstance(statement, AssignmentNode):
                lgl(lgll.DEBUG, f"Compiling assignment statement: [{statement.variable}]")
                self._compile_assignment(statement)

        for statement in self.ast.statements:
            if isinstance(statement, BlockNode):
                lgl(lgll.DEBUG, f"Compiling function block: [{statement.name}]")
                self._compile_function(statement)

        if not self.main:
            raise MyntCompilerError("Main function not found")
        if not self.load:
            raise MyntCompilerError("Load function not found")

        self._save_json()
        return self.myntjson

    # Saves the compiled json file as "file-name"-mynt.json
    def _save_json(self):
        with open(f"{self.filename}-mynt.json", "w") as f:
            f.write(json.dumps(self.myntjson, indent=4))
