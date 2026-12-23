import csv
import dis
import math
import hashlib
import platform
import timeit

from pathlib import Path
from collections import Counter

import variant_a
import variant_b
import variant_c
import variant_d


BASE = Path(__file__).resolve().parent

EVIDENCE = (
    BASE.parent.parent
    / "evidence"
    / "metamorphism"
)

EVIDENCE.mkdir(
    parents=True,
    exist_ok=True
)


VARIANTS = [
    variant_a,
    variant_b,
    variant_c,
    variant_d
]


def entropy(data):

    if not data:
        return 0.0

    frequencies = Counter(data)

    return -sum(
        (count / len(data)) *
        math.log2(count / len(data))
        for count in frequencies.values()
    )


def analyze(module):

    function = module.calculate

    source = Path(module.__file__).read_bytes()

    instructions = list(
        dis.get_instructions(function)
    )

    inputs = range(-1000, 1001)

    successes = sum(
        function(x) == x * 2
        for x in inputs
    )

    measurements = timeit.repeat(
        lambda: function(25),
        number=100000,
        repeat=5
    )

    row = {
        "variant": module.__name__,
        "python_version": platform.python_version(),
        "sha256": hashlib.sha256(
            source
        ).hexdigest(),
        "source_bytes": len(source),
        "bytecode_bytes": len(
            function.__code__.co_code
        ),
        "instructions": len(instructions),
        "source_entropy": round(
            entropy(source), 4
        ),
        "equivalence_percent": round(
            successes / len(inputs) * 100,
            2
        ),
        "best_time_ns": round(
            min(measurements) / 100000 * 1e9,
            2
        )
    }

    output = EVIDENCE / (
        module.__name__ + "_bytecode.txt"
    )

    with output.open(
        "w",
        encoding="utf-8"
    ) as file:

        dis.dis(function, file=file)

    return row


def main():

    results = [
        analyze(module)
        for module in VARIANTS
    ]

    output = EVIDENCE / "results.csv"

    with output.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )

        writer.writeheader()
        writer.writerows(results)

    for result in results:

        print("\n" + "=" * 50)

        for key, value in result.items():
            print(f"{key}: {value}")

    print("\nResults saved:", output)


if __name__ == "__main__":
    main()

