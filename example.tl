extern printf(format: i8*, val: int) -> int;

def main() -> int {
    let a: int = 10;
    let b: int = 20;
    let result: int = a + b * 2;
    
    printf("Result is: %d\n", result);
    return 0;
}
