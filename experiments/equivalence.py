"""Independent, fixed benign arithmetic examples."""
import dis
def a(x): return x * 2
def b(x): return x + x
def c(x): return x * 3 - x
for variant in (a, b, c):
    assert all(variant(x) == 2*x for x in range(-1000, 1001))
    print(variant.__name__, "2001 inputs passed")
    dis.dis(variant)
