
<div align="center">

#  Multicore Processor & Shared Memory Simulator

### See how CPU cores compete for shared memory — and how scheduling rules affect performance.

[![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white)](https://www.python.org/)
[![Architecture](https://img.shields.io/badge/Domain-Multicore%20%26%20Performance-6f42c1)](#project-overview)
[![Status](https://img.shields.io/badge/Tests-5%20scenarios%20passed-brightgreen)](#test-results)

</div>

---

##  What is this project?

Imagine **three CPU cores** trying to use the same road to reach shared memory. There is only one shared bus, so only one core can send a memory request at a time. When multiple requests arrive together, some must wait. This is known as **bus contention**.

This project is a simulator that demonstrates this situation. It runs the same set of memory requests using three different scheduling rules, then compares how long the work takes and how waiting time is shared between the cores.

> **In simple terms:** the simulator helps show how the rule used to decide “who goes next?” can affect the experience of each CPU core.

##  At a glance

| What it models | What it compares | What it measures |
|---|---|---|
| 3 CPU cores sharing memory | FCFS, Fixed Priority, Round Robin | Total cycles |
| A single shared bus | Different request schedules | Throughput |
| Requests that may need to wait | Waiting-time distribution | Average waiting time |

##  Table of contents

- [Project overview](#-project-overview)
- [Project objective](#-project-objective)
- [How the system works](#-how-the-system-works)
- [What is a transaction packet?](#-what-is-a-transaction-packet)
- [Simulation settings](#-simulation-settings)
- [Scheduling algorithms](#-scheduling-algorithms)
- [Sample workload](#-sample-workload)
- [Results and observations](#-results-and-observations)
- [Effect of bus settings](#-effect-of-bus-settings)
- [Test results](#-test-results)
- [Visualisations](#-visualisations)
- [Limitations](#-limitations)
- [How to run](#-how-to-run)
- [Project folder structure](#-project-folder-structure)
- [Conclusion](#-conclusion)
- [Project information](#-project-information)

---

##  Project overview

The simulator models three CPU cores that send memory requests to shared memory through one shared bus. Because the bus can handle only one request at a time, requests may have to wait.

The same workload is simulated using three bus-arbitration algorithms:

- **First Come, First Served (FCFS):** the request that arrives earliest is selected first.
- **Fixed Priority:** the request from the lowest-numbered core is selected first — Core 0, then Core 1, then Core 2.
- **Round Robin:** eligible cores are selected one after another in cyclic order.

##  Project objective

To model two or more CPU cores accessing shared memory and compare their execution schedules using different arbitration policies.

The project measures:

- **Total execution cycles** — how many cycles are needed to complete the workload.
- **Throughput** — how many bytes are transferred per cycle.
- **Waiting time** — how long requests wait before using the bus.

##  How the system works

The three cores generate memory requests. The arbiter chooses one eligible request, and that request uses the shared bus to access shared memory. Other requests wait until the bus becomes available.

```text
 Core 0 ─┐
 Core 1 ─┼──> Arbiter ──> Shared Bus ──> Shared Memory
 Core 2 ─┘                    |
                              └──> Performance calculations
                                   and Gantt charts
```

**A quick way to understand the flow:**

1. A CPU core creates a memory request.
2. The request reaches the arbiter.
3. The arbiter applies the selected scheduling rule.
4. The chosen request uses the shared bus.
5. The simulator records the schedule and calculates performance.

##  What is a transaction packet?

Every memory request is represented as a packet. The packet stores the information the simulator needs to schedule and process that request.

| Field | What it means |
|---|---|
| `core_id` | ID of the CPU core making the request |
| `kind` | Request type: `READ` or `WRITE` |
| `address` | Memory address being accessed |
| `size_bytes` | Size of the request, in bytes |
| `arrival` | Cycle at which the request arrives |

##  Simulation settings

The baseline simulation uses these settings:

| Parameter | Value | Meaning |
|---|---:|---|
| `NUM_CORES` | 3 | Number of CPU cores |
| `LANE_WIDTH_BITS` | 32 | Width of the shared bus lane |
| `RATE` | 1 | Transfers per cycle |
| `ARB_OVERHEAD` | 1 | Extra cycles used for arbitration |

### How are the timings calculated?

The simulator uses the following calculations:

| Measurement | Calculation |
|---|---|
| Bytes per cycle | (Lane width in bits ÷ 8) × rate |
| Transfer cycles | Ceiling(request size in bytes ÷ bytes per cycle) |
| Start cycle | Bus-available cycle + arbitration overhead |
| End cycle | Start cycle + transfer cycles |
| Waiting time | Start cycle − arrival cycle |
| Throughput | Total bytes transferred ÷ total cycles |

For the baseline configuration, the bus transfers **4 bytes per cycle**.

##  Scheduling algorithms

The arbiter is the part of the simulator that decides which core gets to use the shared bus next. This project compares three ways of making that decision.

### 1. First Come, First Served (FCFS)

The request with the earliest arrival cycle is selected first.

**Think of it as:** a queue where the request that arrives first gets served first.

### 2. Fixed Priority

The arbiter always gives preference to the lowest-numbered core:

1. Core 0 — highest priority
2. Core 1
3. Core 2

**Think of it as:** a queue where some cores are always given preference over others.

### 3. Round Robin

The arbiter cycles through the cores in order, giving each eligible core an opportunity to use the bus.

**Think of it as:** taking turns, so eligible cores get opportunities in a repeating order.

##  Sample workload

The simulator uses the following sample workload. Each row represents one memory request.

| Core | Request type | Address | Size (bytes) | Arrival cycle |
|---:|---|---:|---:|---:|
| 0 | READ | `0x00` | 16 | 0 |
| 0 | WRITE | `0x10` | 16 | 4 |
| 0 | READ | `0x20` | 8 | 8 |
| 1 | READ | `0x40` | 16 | 0 |
| 1 | WRITE | `0x50` | 8 | 2 |
| 1 | READ | `0x60` | 16 | 6 |
| 2 | READ | `0x80` | 32 | 0 |
| 2 | WRITE | `0x90` | 8 | 5 |
| 2 | READ | `0xA0` | 16 | 10 |

##  Results and observations

### Overall performance

All three algorithms complete the sample workload in **43 cycles** and achieve the same throughput.

| Scheduling rule | Total cycles | Throughput (bytes/cycle) | Average wait |
|---|---:|---:|---:|
| FCFS | 43 | 3.16 | 17.78 |
| Fixed Priority | 43 | 3.16 | 15.56 |
| Round Robin | 43 | 3.16 | 17.78 |

### Average waiting time for each core

| Scheduling rule | Core 0 | Core 1 | Core 2 |
|---|---:|---:|---:|
| FCFS | 16.00 | 16.33 | 21.00 |
| Fixed Priority | 2.00 | 15.67 | 29.00 |
| Round Robin | 13.33 | 19.00 | 21.00 |

### What do these results tell us?

- All three algorithms finish in **43 cycles** and produce **3.16 bytes/cycle** of throughput for this workload.
- This happens because the total amount of work and the bus settings remain the same.
- The scheduling rule changes **how waiting time is distributed** among the cores.
- **Fixed Priority** gives Core 0 a much shorter average wait, but Core 2 experiences a much longer wait.
- **Round Robin** distributes access more evenly than Fixed Priority for this workload.
- **FCFS** has the smallest difference between the highest and lowest per-core average waiting times in the reported results.

> **Key takeaway:** the fastest overall completion time is the same in these three runs, but the scheduling policy changes which cores wait longer.

##  Effect of bus settings

The simulator also tests how changing bus settings affects performance.

| Configuration | Total cycles | Throughput (bytes/cycle) |
|---|---:|---:|
| 16-bit lane | 77 | 1.77 |
| 32-bit lane (baseline) | 43 | 3.16 |
| 64-bit lane | 26 | 5.23 |
| Rate 2 with 32-bit lane | 26 | 5.23 |
| Arbitration overhead 0 | 34 | 4.00 |
| Arbitration overhead 2 | 52 | 2.62 |

### What changes?

- A **wider bus** increases throughput in the tested configurations.
- A **higher transfer rate** also increases throughput in the tested configuration.
- Increasing **arbitration overhead** increases total execution time and reduces throughput.

##  Test results

The project includes five test scenarios. Expected schedules were calculated and compared with the simulator output.

| Test | Algorithm | Scenario | Result |
|---|---|---|---|
| 1 | FCFS | Two 16-byte requests arrive at cycle 0 | ✅ PASS |
| 2 | FCFS | One 16-byte request arrives at cycle 5 while the bus is idle | ✅ PASS |
| 3 | Fixed Priority | Two requests from Core 0 and one from Core 1 arrive at cycle 0 | ✅ PASS |
| 3 | Round Robin | Same workload as Test 3, using Round Robin | ✅ PASS |
| 4 | FCFS | 16-byte and 8-byte requests arrive at cycle 0 | ✅ PASS |
| 5 | Round Robin | One 16-byte request from each of the three cores arrives at cycle 0 | ✅ PASS |

##  Visualisations

The project includes Gantt charts for all three scheduling algorithms:

- FCFS
- Fixed Priority
- Round Robin

The Gantt charts show **which core uses the bus and when**. Different colours identify the three cores, while the grey section represents arbitration overhead.

The project also includes supplementary visualisations:

- **3D visualisation** — demonstrates the cores, arbiter, shared bus, shared memory and scheduling behaviour.
- **Interactive HTML visualisation** — provides an additional browser-based demonstration of the system.

##  Limitations

This simulator focuses on shared-bus scheduling. It does not attempt to model every detail of a real processor or memory system.

- Shared memory is represented as a single shared-bus queue; actual memory contents are not modelled.
- Address and `READ`/`WRITE` type are recorded but do not change transfer timing.
- `READ` and `WRITE` requests use the same timing model.
- Cache memories and cache coherence are not included.
- Detailed DRAM features such as banks and refresh are not modelled.
- The workload is fixed in advance; cores do not generate dependent requests based on returned data.
- Arbitration overhead is a fixed number of cycles per decision.
- `NUM_CORES` must match the core IDs used in the workload.

##  How to run

### 1. Install the required library

The simulator uses Matplotlib for its charts. Install it with:

```bash
python -m pip install matplotlib
```

### 2. Run the main simulator

From the project directory, run:

```bash
python sim.py
```

The program prints:

- Request schedules
- Total execution cycles
- Throughput
- Average waiting times
- Test results

It then displays the Gantt charts. **Close each chart window to proceed to the next chart.**

### 3. Run the supplementary 3D visualiser

Run this separately:

```bash
python viz3d.py
```

### 4. Open the interactive visualisation

The interactive HTML visualisation can be opened directly in a web browser.

##  Project folder structure

The suggested repository structure is:

```text
multicore-processor-simulator/
├── sim.py
├── viz3d.py
├── index.html
├── README.md
├── block_diagram.png
├── screenshots/
│   ├── terminal_output.png
│   ├── fcfs_gantt.png
│   ├── fixed_priority_gantt.png
│   └── round_robin_gantt.png
└── report/
    └── Multicore_Processor_Project_Report.pdf
```

##  Conclusion

The simulator demonstrates how multiple CPU cores compete for access to shared memory through a shared bus. It compares FCFS, Fixed Priority and Round Robin using the same workload.

The results show that:

- The **scheduling policy** affects how waiting time is distributed among cores and the fairness of access.
- The **bus width**, **transfer rate** and **arbitration overhead** affect overall throughput and completion time.

Together, the simulations and visualisations provide a practical way to understand shared-memory access, bus contention and arbitration in a multicore processor system.

---

##  Project information

| Detail | Information |
|---|---|
| **Project domain** | E – Multicore, GPU & Performance Architecture |
| **Student name** | Vinushree Shetty |
| **Programme** | MSc DFIS |
| **Department** | Forensic Science |
| **Register number** | `26MSDFR034` |

<div align="center">


</div>
