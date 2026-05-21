from llvmlite import ir
from ast_nodes import *

class CodeGen:
    def __init__(self):
        self.module = ir.Module('main')
        self.builder = None
        self.func_symtab = {}
        self.var_symtab = {}

    def get_llvm_type(self, type_str):
        if type_str == 'int':
            return ir.IntType(32)
        elif type_str == 'float':
            return ir.DoubleType()
        elif type_str == 'i8*':
            return ir.PointerType(ir.IntType(8))
        elif type_str == 'void':
            return ir.VoidType()
        raise ValueError(f"Unknown type: {type_str}")

    def generate_code(self, node):
        if isinstance(node, ProgramNode):
            for statement in node.statements:
                self.generate_code(statement)
        elif isinstance(node, ExternDeclNode):
            arg_types = [self.get_llvm_type(t) for t in node.arg_types]
            return_type = self.get_llvm_type(node.return_type)
            fnty = ir.FunctionType(return_type, arg_types)
            func = ir.Function(self.module, fnty, name=node.name)
            self.func_symtab[node.name] = func
        elif isinstance(node, FunctionDefNode):
            arg_types = [self.get_llvm_type(t) for _, t in node.args]
            return_type = self.get_llvm_type(node.return_type)
            fnty = ir.FunctionType(return_type, arg_types)
            func = ir.Function(self.module, fnty, name=node.name)
            
            for i, (arg_name, _) in enumerate(node.args):
                func.args[i].name = arg_name
            
            block = func.append_basic_block(name="entry")
            self.builder = ir.IRBuilder(block)
            
            self.var_symtab.clear()
            for i, (arg_name, arg_type) in enumerate(node.args):
                # allocate on stack
                ptr = self.builder.alloca(self.get_llvm_type(arg_type), name=arg_name)
                self.builder.store(func.args[i], ptr)
                self.var_symtab[arg_name] = ptr
            
            self.func_symtab[node.name] = func
            
            for statement in node.body:
                self.generate_code(statement)
                
            # Add a default return if block is unterminated (simplified)
            if not self.builder.block.is_terminated:
                if node.return_type == 'void':
                    self.builder.ret_void()
                else:
                    self.builder.ret(ir.Constant(return_type, 0))
                    
        elif isinstance(node, VarDeclNode):
            val = self.generate_code(node.value)
            # handle 'struct' or pointers if needed; simplify by alloc'ing on stack
            llvm_type = self.get_llvm_type(node.var_type)
            ptr = self.builder.alloca(llvm_type, name=node.name)
            self.builder.store(val, ptr)
            self.var_symtab[node.name] = ptr
            
        elif isinstance(node, ReturnNode):
            if node.value is None:
                self.builder.ret_void()
            else:
                retval = self.generate_code(node.value)
                self.builder.ret(retval)
                
        elif isinstance(node, BinaryOpNode):
            lhs = self.generate_code(node.left)
            rhs = self.generate_code(node.right)
            
            # Type casting logic
            if lhs.type == ir.DoubleType() and rhs.type == ir.IntType(32):
                rhs = self.builder.sitofp(rhs, ir.DoubleType(), 'casttmp')
            elif lhs.type == ir.IntType(32) and rhs.type == ir.DoubleType():
                lhs = self.builder.sitofp(lhs, ir.DoubleType(), 'casttmp')

            if lhs.type == ir.DoubleType() or rhs.type == ir.DoubleType():
                if node.op == '+': return self.builder.fadd(lhs, rhs, 'addtmp')
                elif node.op == '-': return self.builder.fsub(lhs, rhs, 'subtmp')
                elif node.op == '*': return self.builder.fmul(lhs, rhs, 'multmp')
                elif node.op == '/': return self.builder.fdiv(lhs, rhs, 'divtmp')
            else:
                if node.op == '+': return self.builder.add(lhs, rhs, 'addtmp')
                elif node.op == '-': return self.builder.sub(lhs, rhs, 'subtmp')
                elif node.op == '*': return self.builder.mul(lhs, rhs, 'multmp')
                elif node.op == '/': return self.builder.sdiv(lhs, rhs, 'divtmp')
                
        elif isinstance(node, FunctionCallNode):
            callee = self.func_symtab.get(node.name)
            if callee is None:
                raise Exception(f"Unknown function referenced: {node.name}")
            args = []
            # We assume printf handles varargs... wait, we need to handle that.
            is_vararg = callee.function_type.var_arg
            
            for i, arg in enumerate(node.args):
                val = self.generate_code(arg)
                if isinstance(arg, StringNode):
                    # string constants in LLVM are messy
                    # let's support basic escape sequences
                    s = arg.value.replace(r'\n', '\n').replace(r'\t', '\t')
                    fmt_bytes = bytearray(s.encode("utf8")) + b'\00'
                    c_fmt = ir.Constant(ir.ArrayType(ir.IntType(8), len(fmt_bytes)), fmt_bytes)
                    global_fmt = ir.GlobalVariable(self.module, c_fmt.type, name=f"str_{id(arg)}")
                    global_fmt.linkage = 'internal'
                    global_fmt.global_constant = True
                    global_fmt.initializer = c_fmt
                    # cast to i8*
                    val = self.builder.bitcast(global_fmt, ir.PointerType(ir.IntType(8)))
                elif not is_vararg and i < len(callee.args):
                    # Type casting if needed
                    expected_type = callee.args[i].type
                    if expected_type == ir.DoubleType() and val.type == ir.IntType(32):
                        val = self.builder.sitofp(val, ir.DoubleType(), 'casttmp')
                    elif expected_type == ir.IntType(32) and val.type == ir.DoubleType():
                        val = self.builder.fptosi(val, ir.IntType(32), 'casttmp')
                elif is_vararg and val.type == ir.IntType(32):
                    # C calling convention standard
                    # integer varargs are usually passed as 32-bit unchanged 
                    pass
                args.append(val)
                
            # for varargs we just pass extra arguments
            # Create a call instruction
            if callee.function_type.var_arg:
                 # In llvmlite, if we call a vararg function, the args list can be longer
                 pass

            return self.builder.call(callee, args, 'calltmp')
            
        elif isinstance(node, IdentifierNode):
            ptr = self.var_symtab.get(node.name)
            if ptr is None:
                raise Exception(f"Unknown variable: {node.name}")
            return self.builder.load(ptr, node.name)
            
        elif isinstance(node, NumberNode):
            if node.type_ == 'int':
                return ir.Constant(ir.IntType(32), int(node.value))
            else:
                return ir.Constant(ir.DoubleType(), float(node.value))
                
        elif isinstance(node, StringNode):
            return node # handled in functioncall
