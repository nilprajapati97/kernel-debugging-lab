# Kernel debugging lab

Three small investigations for a Linux development workstation. Each uses synthetic evidence so you can reproduce the reasoning without a board, a crash dump or privileged access.

```sh
python3 -m unittest -v
python3 trace.py probe.csv deferred.csv
python3 trace.py resume.csv slow.csv
sh resolve.sh
```

Requires Python 3.9+, a C compiler, awk and GNU binutils. Run from the repository root.

## 01 / The device never reaches its ID read

**Observation.** The healthy trace reaches chip_id at 5 ms. The failing trace ends after the clock request. The comparator prints `clock: expected ready, saw -517`.

**Interpretation.** Here −517 represents Linux's internal deferred probe return. The driver cannot yet acquire its supplier. No bus transaction appears, so replacing the sensor would be premature.

**Change to test.** Verify the clock provider, clock index and firmware description. Preserve the supplier error with dev_err_probe rather than converting all failures to a missing device. In a controlled test, initialize the provider later and verify that a subsequent probe reads the chip ID exactly once. Also test a permanently absent provider.

## 02 / A blank display after wake

| Milestone | Reference (ms) | Slow run (ms) | Extra time in step (ms) |
| --- | ---: | ---: | ---: |
| Wake | 0 | 0 | 0 |
| Power ready | 8 | 8 | 0 |
| Bridge locked | 14 | 55 | 41 |
| First present | 30 | 71 | 0 |

**Finding.** The first present is 41 ms late. Its own interval still takes 16 ms. [trace.py](trace.py) subtracts adjacent timestamps before comparing the two runs. That isolates the extra wait between power ready and link lock.

**Next experiment.** Capture reset release, reference clock stability and the first lock indication on one time base. Change one factor at a time and compare repeated wake cycles. Keep a bounded timeout and record unsuccessful locks separately. The fixture alone cannot identify a defective component.

**Scope.** Normalize each stream to ordered milestones relative to one trigger. The default tolerance is 10 ms per interval. Missing or unexpected events stop the comparison. Arbitrarily interleaved kernel logs require filtering and correlation first.

## 03 / Mapping a fault location to source

[resolve.sh](resolve.sh) builds a harmless executable with debug symbols and looks up the start of apply_mode. You should see the function name and a location in [example.c](example.c). Add blank lines above the function and rerun. The source line should move even if the symbol address stays the same.

For a kernel incident, preserve the exact unstripped vmlinux, module debug objects, build ID and trace. Resolve a reported function plus offset with the matching kernel tree's scripts/faddr2line. Account for relocation before using a raw PC. A plausible line from another build can send the investigation in the wrong direction. Inspect callers, object lifetime and the faulting instruction before concluding what failed.

[Display timing lab](https://github.com/nilprajapati97/automotive-display-stack) · [Driver lab](https://github.com/nilprajapati97/linux-driver-lab)
