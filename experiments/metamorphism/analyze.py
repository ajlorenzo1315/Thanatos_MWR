import dis
import hashlib
import inspect

from variants import (
    variant_a,
    variant_b,
    variant_c,
    variant_d
)

variants = [
    variant_a,
    variant_b,
    variant_c,
    variant_d
]

for function in variants:

    source = inspect.getsource(function)

    digest = hashlib.sha256(
        source.encode()
    ).hexdigest()

    print("\n" + "=" * 50)
    print("Function:", function.__name__)
    print("SHA256:", digest)
    print("Result:", function(25))

    print("\nBytecode:")
    dis.dis(function)
    