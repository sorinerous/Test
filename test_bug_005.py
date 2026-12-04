import importlib.util
import sys
import os

def test_generator_exhaustion():
    # Dynamically import the target file
    module_name = "target_module"
    file_path = "claude higher dificulty_blind.py"
    
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)

    ledger = ["1,10.00,paid", "2,5.50,pending", "3,4.50,paid"]
    result = module.summarize(ledger)
    
    print(f"Result: {result}")
    
    if result['row_count'] == 0:
        print("FAIL: row_count is 0 due to generator exhaustion")
        return True
    else:
        print(f"PASS: row_count is {result['row_count']}")
        return False

if __name__ == "__main__":
    if test_generator_exhaustion():
        sys.exit(1)
    else:
        sys.exit(0)
