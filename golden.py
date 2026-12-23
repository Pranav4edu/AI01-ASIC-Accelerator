"""Exact signed INT8 reference for the AI-01 attention-score primitive."""

VECTOR_LEN = 16
ACC_BITS = 20


def dot16(q, k):
    """Return Q·K for exactly 16 signed INT8 operand pairs."""
    if len(q) != VECTOR_LEN or len(k) != VECTOR_LEN:
        raise ValueError("Both vectors must have 16 elements")
    if any(type(x) is not int or not -128 <= x <= 127 for x in (*q, *k)):
        raise ValueError("Operands must be signed INT8 integers")
    result = sum(a * b for a, b in zip(q, k))
    assert -(1 << (ACC_BITS - 1)) <= result < (1 << (ACC_BITS - 1))
    return result


if __name__ == "__main__":
    q = [3, -2, 4, 1] + [0] * 12
    k = [2, 5, -1, 3] + [0] * 12
    print("Q·K =", dot16(q, k))
