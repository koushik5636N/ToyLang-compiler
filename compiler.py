import sys
import llvmlite.binding as llvm
from lexer import Lexer
from parser import Parser
from codegen import CodeGen
import ctypes

def initialize_llvm():
    llvm.initialize_native_target()
    llvm.initialize_native_asmprinter()

def compile_and_run(source_code):
    try:
        print("--- Lexical Analysis ---")
        lexer = Lexer(source_code)
        tokens = lexer.get_tokens()
        
        print("--- Syntax Analysis ---")
        parser = Parser(tokens)
        ast = parser.parse()
        
        print("--- Code Generation ---")
        codegen = CodeGen()
        codegen.generate_code(ast)
        
        llvm_ir = str(codegen.module)
        
        # Patch the printf declaration to be vararg
        llvm_ir = llvm_ir.replace('declare i32 @"printf"(i8* %".1", i32 %".2")', 'declare i32 @"printf"(i8* %".1", ...)')
        
        print("--- LLVM IR Generated ---")
        print(llvm_ir)
        
        print("\n--- Compilation & JIT Execution ---")
        initialize_llvm()
        
        # Parse the generated IR into an LLVM module
        mod = llvm.parse_assembly(llvm_ir)
        mod.verify()
        
        # Create an execution engine
        target = llvm.Target.from_default_triple()
        target_machine = target.create_target_machine()
        backing_mod = llvm.parse_assembly("")
        engine = llvm.create_mcjit_compiler(backing_mod, target_machine)
        
        engine.add_module(mod)
        engine.finalize_object()
        engine.run_static_constructors()
        
        # Emit object code to a file
        obj_code = target_machine.emit_object(mod)
        with open("output.obj", "wb") as f:
            f.write(obj_code)
        print("--- Saved Native Object File to 'output.obj' ---")
        
        # For Windows, we might need to load msvcrt for printf
        try:
            llvm.load_library_permanently("msvcrt.dll")
        except:
            pass # ignore, might not be needed
        
        # Lookup and execute the main function
        func_ptr = engine.get_function_address("main")
        
        cfunc = ctypes.CFUNCTYPE(ctypes.c_int)(func_ptr)
        res = cfunc()
        print(f"\n--- Execution Finished with return code: {res} ---")
        
    except Exception as e:
        print(f"Compilation Failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <source_file>")
        sys.exit(1)
        
    with open(sys.argv[1], 'r') as f:
        source = f.read()
        
    compile_and_run(source)
