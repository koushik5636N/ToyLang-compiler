from dataclasses import dataclass
from typing import List, Optional

class ASTNode:
    pass

@dataclass
class NumberNode(ASTNode):
    value: float
    type_: str # 'int' or 'float'

@dataclass
class StringNode(ASTNode):
    value: str

@dataclass
class IdentifierNode(ASTNode):
    name: str

@dataclass
class BinaryOpNode(ASTNode):
    left: ASTNode
    op: str
    right: ASTNode

@dataclass
class VarDeclNode(ASTNode):
    name: str
    var_type: str
    value: ASTNode

@dataclass
class FunctionCallNode(ASTNode):
    name: str
    args: List[ASTNode]

@dataclass
class ReturnNode(ASTNode):
    value: Optional[ASTNode]

@dataclass
class ExternDeclNode(ASTNode):
    name: str
    arg_types: List[str]
    return_type: str

@dataclass
class FunctionDefNode(ASTNode):
    name: str
    args: List[tuple[str, str]] # (name, type)
    return_type: str
    body: List[ASTNode]

@dataclass
class ProgramNode(ASTNode):
    statements: List[ASTNode]
