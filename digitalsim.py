#!/usr/bin/env python3
"""
Tiny Combinational Logic Simulator (without regex)

Usage:
  python digitalsim.py path/to/circuit.net [--out out.json]

Reads a .net file describing a combinational circuit, simulates it for each
stimulus time point, and produces a WaveDrom-compatible JSON file.
"""

import sys
import argparse
import json
from pathlib import Path

def parse_netlist(file_path: Path):
    """Parse the input .net file into structured sections."""
    with open(file_path) as f:
        lines = [line.strip() for line in f if line.strip() and not line.strip().startswith("#")]

    section = None
    inputs, outputs, gates, stimulus = [], [], [], []
    for line in lines:
        if line.startswith("INPUTS:"):
            section = "inputs"
            inputs = line.split(":")[1].strip().split()
        elif line.startswith("OUTPUTS:"):
            section = "outputs"
            outputs = line.split(":")[1].strip().split()
        elif line.startswith("GATES:"):
            section = "gates"
        elif line.startswith("STIMULUS:"):
            section = "stimulus"
        else:
            if section == "gates":
                # Example: Y = AND(A, B)
                if "=" not in line or "(" not in line or ")" not in line:
                    raise ValueError(f"Invalid gate line: {line}")
                left, right = line.split("=")
                out_name = left.strip()
                gate_type, in_str = right.strip().split("(", 1)
                gate_type = gate_type.strip()
                in_list = [x.strip() for x in in_str.strip(")").split(",")]
                if gate_type == "NOT" and len(in_list) != 1:
                    raise ValueError(f"Gate {out_name}: NOT must have exactly 1 input.")
                gates.append((out_name, gate_type, in_list))
            elif section == "stimulus":
                parts = line.split()
                time = int(parts[0])
                values = [int(x) for x in parts[1:]]
                stimulus.append((time, values))
            else:
                raise ValueError(f"Line outside of section: {line}")

    if not inputs:
        raise ValueError("No INPUTS section found or it is empty.")
    if not outputs:
        raise ValueError("No OUTPUTS section found or it is empty.")
    if not gates:
        raise ValueError("No GATES section found or it is empty.")
    if not stimulus:
        raise ValueError("No STIMULUS section found or it is empty.")

    # Check for strictly increasing times
    times = [t for t, _ in stimulus]
    if any(times[i] >= times[i + 1] for i in range(len(times) - 1)):
        raise ValueError("Stimulus times must be strictly increasing and unique.")

    return inputs, outputs, gates, stimulus


# ----------------------------------------------------------------------
#  Topological sorting for gate evaluation order
# ----------------------------------------------------------------------

def topo_sort_gates(gates, input_names):
    """
    Determine a safe evaluation order so that all input dependencies
    are computed before their dependent gates.
    """
    known_signals = set(input_names)
    ordered = []
    remaining = list(gates)

    while remaining:
        progress = False
        for gate in remaining[:]:
            out_name, gate_type, in_list = gate
            if all(inp in known_signals for inp in in_list):
                ordered.append(gate)
                known_signals.add(out_name)
                remaining.remove(gate)
                progress = True
        if not progress:
            raise ValueError("Undefined or cyclic dependencies in gate connections.")

    return ordered


# ----------------------------------------------------------------------
#  Gate logic
# ----------------------------------------------------------------------

def eval_gate(gate_type, inputs):
    """Return the output of a gate given its type and input values."""
    if gate_type == "AND":
        return int(inputs[0] and inputs[1])
    elif gate_type == "OR":
        return int(inputs[0] or inputs[1])
    elif gate_type == "NOT":
        return int(not inputs[0])
    elif gate_type == "XOR":
        return int(inputs[0] ^ inputs[1])
    else:
        raise ValueError(f"Unknown gate: {gate_type}")


# ----------------------------------------------------------------------
#  Simulation
# ----------------------------------------------------------------------

def simulate(inputs, outputs, gates, stimulus):
    """Run the simulation for each stimulus time point."""
    ordered_gates = topo_sort_gates(gates, inputs)

    waveforms = {sig: "" for sig in inputs + outputs}

    for _, values in stimulus:
        # Assign input values
        signals = dict(zip(inputs, values))

        # Evaluate gates in order
        for out_name, gate_type, in_list in ordered_gates:
            in_vals = [signals[inp] for inp in in_list]
            signals[out_name] = eval_gate(gate_type, in_vals)

        # Record waveforms
        for sig in waveforms:
            waveforms[sig] += str(signals[sig])

    return waveforms


# ----------------------------------------------------------------------
#  Write output JSON
# ----------------------------------------------------------------------

def write_wavedrom_json(waveforms, out_path: Path):
    """Write WaveDrom-compatible JSON file."""
    data = {"signal": [{"name": k, "wave": v} for k, v in waveforms.items()]}
    with open(out_path, "w") as f:
        json.dump(data, f, indent=2)


# ----------------------------------------------------------------------
#  Main entry point
# ----------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("netlist", help=".net file path")
    parser.add_argument("--out", "-o", help="output JSON path")
    args = parser.parse_args()


    net_path = Path(args.netlist)
    out_path = Path(args.out) if args.out else net_path.with_suffix(".json")

    inputs, outputs, gates, stimulus = parse_netlist(net_path)
    waveforms = simulate(inputs, outputs, gates, stimulus)
    write_wavedrom_json(waveforms, out_path)

    print(f"Simulation complete. Output written to: {out_path}")


if __name__ == "__main__":
    main()
