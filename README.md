# AI-01 — first attention-score accelerator

**Milestone 0 / draft RTL.** This is a fixed-length signed INT8 dot-product
engine, the Q·K primitive in attention. It is not a full attention accelerator:
there is no softmax, scaling, V multiplication, quantization scale, or memory
controller yet. This isn't fabricated silicon or a timing-closed ASIC.

## Architecture
- 16 signed 8-bit query values and 16 signed 8-bit key values.
- One pair accepted on each rising edge with in_valid && in_ready.
- One signed 8×8 multiplier, 24-bit accumulator and 4-bit sample counter.
- The 16th accepted pair generates a signed 24-bit dot product and out_valid.
- Controller holds result and blocks new input until out_ready accepts it.
- Active-low synchronous reset aborts partial or pending transactions.
- Signed 16-bit product range: -16256 to 16384; signed 16-term sum range:
  -260096 to 262144. 20 bits suffice; 24 bits were chosen for byte packing and
  future growth. No internal overflow for this fixed-length workload.
- With no stalls, a dot product is produced after 16 input-accepting cycles.
  A separate result-consumption cycle is needed before starting the next vector.

Example: Q=[3,-2,4,1,0,...], K=[2,5,-1,3,0,...] gives -5.

## Roofline starting point
With no operand reuse and a packed 3-byte result, a dot product transfers
16×2 + 3 = 35 bytes and performs 32 operations if one MAC counts as two.
Intensity = 32/35 = 0.914 operations/byte. For clock f, arithmetic peak is 2f
ops/s during input streaming; actual end-to-end ceiling with result handshake
is 32f/17 ops/s. The roofline is min(peak compute, bandwidth × intensity).
A memory/host interface and measured sustained bandwidth are required before
classifying the implementation as memory-bound or compute-bound. Numbers are
architectural estimates, not measured PPA.

## Run locally (Mac)
Install Icarus Verilog (11+) if not present:
```sh
brew install icarus-verilog
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python golden.py
python -m unittest discover -s tests -p 'test_golden.py' -v
make SIM=icarus
```

Golden model tests use Python's standard library. The cocotb suite checks
105 vectors against the Python golden model, input bubbles, output stalls and
reset during partial and completed transactions. The golden model tests were
executed in the design workspace. The RTL tests were authored but not executed
there because Icarus and cocotb were unavailable.

## Physical chip milestones
1. Run cocotb and inspect waveforms (make SIM=icarus WAVES=1).
2. Synthesize the core, measure cell area, and inspect inferred multiplier.
3. Choose an actual 130 nm PDK/shuttle and design a pin-limited wrapper
   (e.g. serialize operand bytes and score bytes for Tiny Tapeout).
4. Compare a matched INT8/FP8/LNS design, quantization and accumulation policy.
5. Run ASIC place-and-route, verify static timing, DRC and LVS, and assess power.
6. Only after passing shuttle-specific requirements, consider submission.

References: https://docs.cocotb.org/en/stable/first_steps.html
https://www.tinytapeout.com/hdl/templates/
https://openlane2.readthedocs.io/en/latest/reference/flows.html
