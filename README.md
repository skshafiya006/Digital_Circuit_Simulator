# Digital Circuit Simulation in Python

This project implements a **digital combinational circuit simulator** in Python.  
It reads a circuit description from a `.net` file, evaluates logic gates over time using given input stimuli, and generates a **WaveDrom-compatible JSON** file for waveform visualization.

---

## 📌 Objective

- Simulate combinational digital circuits defined in a netlist file  
- Evaluate logic gates based on time-varying input stimulus  
- Generate waveform outputs suitable for visualization using WaveDrom  

---

## 🧠 Overview

- Parses circuit structure including **inputs, outputs, gates, and stimulus**
- Ensures correct evaluation order using **topological sorting**
- Supports common logic gates: AND, OR, NOT, XOR
- Produces accurate signal waveforms over time
- Includes extensive validation to detect errors in circuit definition

---

## 🧩 Functions Implemented

### 1. `parse_netlist(file_path)`
- Reads and parses the `.net` file  
- Extracts:
  - Inputs and outputs
  - Gate definitions
  - Stimulus (time, input values)
- Validates section presence, gate formats, and stimulus correctness

### 2. `topo_sort_gates(gates, input_names)`
- Orders gates so that dependencies are evaluated first  
- Detects cyclic or undefined dependencies and raises errors

### 3. `eval_gate(gate_type, inputs)`
- Evaluates logic gate output  
- Supported gates: AND, OR, NOT, XOR  
- Raises error for unsupported gate types

### 4. `simulate(inputs, outputs, gates, stimulus)`
- Simulates circuit behavior across all stimulus time points  
- Assigns input values, evaluates gates, and records signal waveforms

### 5. `write_wavedrom_json(waveforms, out_path)`
- Converts waveforms into WaveDrom-compatible JSON format  
- Saves output to file for visualization

### 6. `main()`
- Handles command-line arguments  
- Executes parsing, simulation, and waveform generation  
- Prints completion status

---

## ✅ Validations Performed

- All required sections (`INPUTS`, `OUTPUTS`, `GATES`, `STIMULUS`) must exist and be non-empty  
- Correct number of inputs for each gate (NOT must have exactly one input)  
- Valid gate types and formats  
- Stimulus times must be strictly increasing  
- Detects cyclic or undefined gate dependencies  
- Ignores comment lines starting with `#`  
- Raises errors for invalid or misplaced lines

---

## 🛠️ Technologies Used

- Python
- Data Structures (lists, dictionaries)
- Graph-based topological sorting
- Digital logic simulation concepts

---

## 👤 Author

**Shaik Shafiya Tabassum**  
B.Tech – Electrical Engineering  
Indian Institute of Technology Madras  

---

## 📄 License

This project is intended for academic and educational use.
