"""Run with cocotb 2.x and Icarus; tests use explicit clock cycles."""
import random
import cocotb
from cocotb.triggers import Timer
from golden import dot16


async def cycle(dut, valid=0, q=0, k=0, ready=0):
    dut.clk.value = 0
    dut.in_valid.value = valid
    dut.q.value = q & 0xFF
    dut.k.value = k & 0xFF
    dut.out_ready.value = ready
    await Timer(5, unit="ns")
    dut.clk.value = 1
    await Timer(5, unit="ns")
    dut.clk.value = 0
    await Timer(1, unit="ns")


def result(dut):
    raw = int(dut.score.value) & 0xFFFFFF
    return raw - (1 << 20) if raw & (1 << 19) else raw


async def reset(dut):
    dut.rst_n.value = 0
    await cycle(dut)
    assert int(dut.out_valid.value) == 0
    assert int(dut.in_ready.value) == 0
    dut.rst_n.value = 1
    await Timer(1, unit="ns")
    assert int(dut.in_ready.value) == 1


async def transaction(dut, q, k, rng):
    assert int(dut.in_ready.value) == 1
    for i, (a, b) in enumerate(zip(q, k)):
        for _ in range(rng.randrange(3)):
            await cycle(dut, q=127, k=-128)
            assert int(dut.out_valid.value) == 0
        await cycle(dut, valid=1, q=a, k=b)
        assert int(dut.out_valid.value) == int(i == 15)
    expected = dot16(q, k)
    assert result(dut) == expected
    # Hold the result while the consumer stalls, even with input asserted.
    for _ in range(rng.randrange(1, 5)):
        assert int(dut.in_ready.value) == 0
        await cycle(dut, valid=1, q=127, k=127)
        assert int(dut.out_valid.value) == 1
        assert result(dut) == expected
    await cycle(dut, ready=1, valid=1, q=127, k=127)
    assert int(dut.out_valid.value) == 0
    assert int(dut.in_ready.value) == 1


@cocotb.test()
async def golden_comparison(dut):
    await reset(dut)
    rng = random.Random(2026)
    cases = [
        ([0] * 16, [0] * 16),
        ([-128] * 16, [-128] * 16),
        ([-128] * 16, [127] * 16),
        ([127] * 16, [127] * 16),
        ([3, -2, 4, 1] + [0] * 12, [2, 5, -1, 3] + [0] * 12),
    ]
    for _ in range(100):
        cases.append(([rng.randrange(-128, 128) for _ in range(16)],
                      [rng.randrange(-128, 128) for _ in range(16)]))
    for q, k in cases:
        await transaction(dut, q, k, rng)


@cocotb.test()
async def reset_aborts_partial_transaction(dut):
    await reset(dut)
    for _ in range(7):
        await cycle(dut, valid=1, q=127, k=127)
    await reset(dut)
    await transaction(dut, [-3] * 16, [7] * 16, random.Random(42))
    # Also abort a completed result before the consumer accepts it.
    for _ in range(16):
        await cycle(dut, valid=1, q=1, k=2)
    assert int(dut.out_valid.value) == 1
    await reset(dut)
    await transaction(dut, [2] * 16, [3] * 16, random.Random(43))
