---
stepsCompleted: [1, 2, 3, 4, 5]
inputDocuments: []
date: 2026-03-05
author: Bekzod
---

# Product Brief: UR3eTestCase

## Executive Summary

UR3eTestCase is a neuro-symbolic framework for formally verified human-robot collaborative assembly, developed as a PhD case study in AI-driven anomaly detection and recovery. The system addresses a fundamental tension in collaborative robotics: ISO/TS 15066 safety compliance forces cobots to operate 40-70% below their productive capacity, treating every human movement as worst-case. This research reframes that excessive conservatism as a detectable anomaly and proposes AI-generated recovery strategies — optimized trajectories and speeds — that are formally verified through Maude rewriting logic before execution. The framework combines voice-driven interaction (via OpenVLA), computer vision-based operator learning, AI recovery generation, and formal verification into an integrated pipeline. Validated in Isaac Sim with a UR3e digital twin and real-lab hardware, the system targets the uncharted Pareto point: 0% safety violations at 99.4% throughput — proving that the cost of formal safety guarantees can be reduced to just 0.6% productivity loss.

---

## Core Vision

### Problem Statement

In shared human-robot workspaces, safety standards (ISO/TS 15066) force collaborative robots to compute separation distances based on worst-case assumptions about human movement. This results in 40-70% productivity loss — robots move slowly even when the human operator is nowhere near the collision zone. Meanwhile, pure machine learning approaches can optimize speed but offer no certifiable safety guarantees. No certification pathway exists for neural-network-based safety functions under IEC 62061 / ISO 13849, which require deterministic failure mode analysis. The field is stuck between two extremes: certifiably safe but slow, or fast but uncertifiable.

### Problem Impact

- **Industrial productivity:** Collaborative manufacturing cells operate at a fraction of their potential throughput, undermining the economic case for cobots
- **Certification deadlock:** Learning-based robotics cannot enter safety-critical applications because no verification pathway exists for neural networks at production scale
- **Research gap:** The Safety-vs-Productivity Pareto frontier for HRI remains uncharted — no system has quantified the exact cost of formal safety guarantees in terms of throughput
- **Adoption barrier:** Manufacturers hesitate to deploy cobots in shared workspaces when the productivity penalty is so severe

### Why Existing Solutions Fall Short

- **Conservative ISO compliance systems** guarantee safety but accept massive throughput penalties (66% of maximum) as unavoidable cost
- **Pure ML approaches** achieve near-optimal throughput but generate unsafe trajectories when predictions are wrong (7.7% collision risk in adversarial scenarios)
- **No existing system separates the AI efficiency function from the safety function** — they either trust the neural network for everything or don't use learning at all
- **Neural network verification** is 3-4 orders of magnitude away from being tractable for production-sized models, making direct certification of learned safety functions infeasible
- **No per-operator adaptation** — existing systems use fixed safety parameters regardless of the specific worker's movement patterns and habits

### Proposed Solution

A neuro-symbolic framework combining four integrated components:

1. **Interactive task initiation** — Human operators issue natural voice commands processed through OpenVLA (Vision-Language-Action model), enabling intuitive robot instruction (e.g., "Hold the chassis at 15 degrees")
2. **AI observation and anomaly detection** — Computer vision monitors the collaborative workspace, learns per-operator movement patterns over repeated assembly cycles, and detects two anomaly types: (A) efficiency anomalies where the robot is slower than safely possible given the human's actual state, and (B) safety anomalies where unexpected human motion creates potential collision scenarios
3. **AI recovery generation** — For detected anomalies, the AI proposes recovery strategies: optimized trajectories and safe speed increases for efficiency anomalies; protective holds and path replanning for safety anomalies
4. **Formal verification via Maude** — All AI-proposed recovery actions pass through rewriting logic verification that mathematically proves compliance with physics, kinematics, and ISO/TS 15066 constraints before any command reaches the robot. The safety function contains zero learned parameters and is fully certifiable

The pipeline is validated through an Isaac Sim digital twin of a UR3e collaborative assembly cell, with subsequent real-hardware testing in the lab.

### Key Differentiators

- **"AI proposes, Maude disposes"** — The neural network is creative (generates recovery strategies), the formal system is the gatekeeper (only physically valid, safe recoveries execute). This sidesteps the entire neural network verification problem
- **Anomaly-as-inefficiency reframing** — Treating safety-induced slowdown as the anomaly to detect and recover from is a novel academic contribution that unifies anomaly detection with productivity optimization
- **Per-operator adaptation** — The system learns individual worker movement patterns rather than relying on worst-case population assumptions, enabling personalized safety envelopes
- **Quantified Pareto point** — The system targets and measures the exact cost of formal safety: 0% collisions at 0.6% throughput cost, providing the first empirical data point on the safety-productivity frontier
- **Certifiable by design** — Unlike approaches that try to verify neural networks, this architecture is inherently certifiable because the safety-critical path is purely algebraic/formal
- **Multi-modal integration** — Voice (operator commands) + Vision (workspace monitoring) + Action (OpenVLA) + Formal methods (Maude) in a single coherent pipeline

---

## Target Users

### Primary Users

**Persona: Bekzod — PhD Researcher & Framework Developer**

- **Role:** PhD candidate researching AI-driven anomaly detection and recovery in human-robot collaboration
- **Environment:** University lab with UR3e cobot, Isaac Sim workstation, Maude development environment
- **Goals:** Develop, validate, and defend a neuro-symbolic framework that demonstrates formally verified anomaly recovery in collaborative assembly
- **Day-to-day interaction:** Writing Maude formal specifications, training AI models for anomaly detection and recovery generation, configuring and running Isaac Sim experiments, acting as the human operator during simulation and lab trials, collecting throughput/safety metrics, and preparing academic publications and defense presentations
- **Key need:** A cohesive framework where all components (OpenVLA, AI anomaly detection, AI recovery generation, Maude verification, Isaac Sim) integrate reliably enough to produce reproducible experimental results
- **Success moment:** Demonstrating to the PhD committee that when an anomaly occurs, the AI generates a recovery strategy and Maude formally proves it is safe — with zero collisions and near-maximum throughput across hundreds of experimental cycles

### Secondary Users

**PhD Committee & Academic Reviewers**
- **Role:** Evaluators of the research contribution
- **Interaction:** Reviewing papers, attending defense presentations, examining experimental results
- **Key need:** Clear evidence that the "AI proposes, Maude disposes" architecture produces novel, rigorous results — specifically that AI-generated recovery solutions pass formal verification and that the system achieves the claimed Pareto point (0% collisions, 99.4% throughput)
- **Success moment:** Recognizing the anomaly-as-inefficiency reframing and the separation of AI creativity from formal safety as genuine contributions to the field

**Robotics / Formal Methods Researchers**
- **Role:** Potential future builders on this work
- **Interaction:** Reading published papers, potentially reproducing experiments
- **Key need:** Clear methodology, well-documented architecture, and reproducible results that they could extend to other cobot platforms or assembly scenarios
- **Success moment:** Citing or building upon this framework in their own research

**Safety Engineers & Standards Bodies (ISO TC 299)**
- **Role:** Stakeholders interested in certification implications
- **Interaction:** Reviewing publications for relevance to ISO/TS 15066 compliance pathways
- **Key need:** Evidence that formal verification of the safety function (without certifying the neural network) is a viable pathway for cobot certification
- **Success moment:** Recognizing this architecture as a potential model for future safety certification standards

### User Journey

**Bekzod's Research Journey:**
1. **Setup** — Configure Isaac Sim digital twin of UR3e collaborative assembly cell, define assembly task scenarios, establish Maude specification foundations
2. **Development cycle** — Iteratively build: voice command processing (OpenVLA) → AI observation model → anomaly detection → recovery generation → Maude verification rules. Test each component, then integrate
3. **Experimentation** — Run assembly scenarios as the human operator, introduce both anomaly types (efficiency anomalies and safety anomalies), collect metrics across hundreds of cycles
4. **Validation** — Demonstrate the Pareto point: compare pure ML, conservative ISO, and neuro-symbolic approaches side-by-side with quantitative results
5. **Presentation** — Package results for papers and PhD defense, emphasizing the core contribution: AI-generated recovery verified by formal methods

---

## Success Metrics

### Research Validation Criteria

**Core Contribution — Anomaly Detection & Verified Recovery:**
- **Anomaly detection accuracy:** Percentage of both anomaly types (efficiency and safety) correctly identified across experimental cycles
- **Recovery generation rate:** Percentage of detected anomalies for which the AI successfully proposes at least one recovery strategy
- **Maude verification pass rate:** Percentage of AI-proposed recoveries that pass formal verification (physically/mathematically valid)
- **Maude verification latency:** Time from AI recovery proposal to Maude verification decision — must be within real-time constraints for the assembly task
- **Zero collision guarantee:** 0% collisions across all experimental cycles when Maude verification is active, regardless of AI prediction accuracy
- **Throughput preservation:** Percentage of maximum throughput retained compared to conservative ISO baseline and pure ML approaches

**Three-Way Comparison Benchmark:**

| Metric | Pure ML (no Maude) | Conservative ISO/TS 15066 | Neuro-Symbolic (Proposed) |
|---|---|---|---|
| Safety violations | Measured | 0% | 0% |
| Throughput vs. maximum | ~100% | ~60-66% | Target: >95% |
| Certifiable | No | Yes | Yes |
| Collisions on wrong predictions | Measured | 0 | 0 |

*Exact target values to be determined through experimentation*

**Per-Operator Adaptation:**
- Learning convergence: Number of assembly cycles required for the AI to achieve stable prediction accuracy for a given operator
- Adaptation improvement: Throughput gain after adaptation vs. first-cycle performance

### Business Objectives

N/A — This is a PhD research framework. The equivalent "business objectives" are:

- **Journal publication:** Submit and publish results in a peer-reviewed robotics or formal methods journal
- **PhD defense:** Successfully demonstrate the framework's core contribution — AI-generated recovery solutions formally verified by Maude — to the committee
- **Reproducibility:** Experimental methodology and results documented clearly enough for independent reproduction

### Key Performance Indicators

**System-Level KPIs:**
- End-to-end pipeline operational: Voice command → OpenVLA action → AI observation → anomaly detection → recovery generation → Maude verification → robot execution (in Isaac Sim and lab)
- Experimental dataset: Minimum number of assembly cycles completed with full metric collection (target TBD)
- Three-way comparison completed with statistically meaningful results

**Academic KPIs:**
- Journal paper submitted with experimental results
- PhD committee approval of the framework as a valid case study for anomaly detection and recovery
- Formal Maude specifications documented and verifiable independently

---

## MVP Scope

### Core Features

**Phase 1 — Minimum Viable Prototype (Core Thesis Proof):**

The MVP must demonstrate the complete anomaly detection → AI recovery → Maude verification pipeline in simulation. This is the minimum needed for a publishable result.

1. **Isaac Sim digital twin** — UR3e collaborative assembly cell with overhead camera simulation, human operator avatar, and shared workpiece
2. **AI anomaly detection** — Detection of both anomaly types:
   - Type A (efficiency): Robot operating slower than necessary given actual human state
   - Type B (safety): Unexpected human motion entering robot's planned path
3. **AI recovery generation** — For each detected anomaly, AI proposes at least one recovery strategy:
   - Type A recovery: Optimized trajectory or safe speed increase
   - Type B recovery: Protective hold, path replanning, or safe deceleration
4. **Maude formal verification** — Rewriting logic specifications that verify each AI-proposed recovery against:
   - Collision-free trajectory (minimum separation distance per ISO/TS 15066)
   - Force/speed limits within safe thresholds
   - Workspace boundary constraints
   - Physical feasibility (kinematic constraints of UR3e)
5. **Three-way comparison framework** — Instrumentation to run and compare Pure ML, Conservative ISO, and Neuro-Symbolic approaches on identical scenarios
6. **Metrics collection** — Automated logging of all success metrics (collision count, throughput, verification latency, detection accuracy)

**Phase 2 — Enhanced Prototype (Full Pipeline):**

7. **Voice command integration via OpenVLA** — Human operator issues voice commands to initiate and modify assembly tasks
8. **Per-operator adaptation** — AI learns individual operator movement patterns over repeated cycles and personalizes predictions
9. **Real UR3e lab validation** — Transfer simulation results to physical hardware with real camera and sensors

### Assembly Task Progression

Three real-world manufacturing tasks of increasing complexity, each addressing documented HRC productivity problems. MVP starts with Task 1; Tasks 2-3 extend experimental validation.

**Task 1 — PCB Component Insertion & Securing (MVP)**
- **Real-world context:** Electronics manufacturing — through-hole component insertion on printed circuit boards. One of the most common UR3e applications in industry.
- **Setup:** Robot holds a PCB fixture at a precise angle. Human inserts through-hole components (capacitors, connectors, heatsinks) and secures them.
- **Workflow:** Robot presents PCB → human inserts component → human solders/fastens → robot rotates PCB to next insertion zone
- **Why it's real:** Through-hole insertion remains manual in many factories because components vary in size and require tactile feedback. The robot holding and repositioning the PCB eliminates awkward hand positions and speeds up the process.
- **Anomaly scenarios:**
  - Type A: Robot waits at full safety distance to reposition between zones while human's hands are clearly away from the board
  - Type B: Human reaches across the board unexpectedly to catch a dropped component or adjust a previously placed part

**Task 2 — Sensor Housing Assembly**
- **Real-world context:** Industrial sensor or small electromechanical device manufacturing — assembling components into a housing. Common in automotive sensor production and IoT device assembly.
- **Setup:** Robot holds the sensor housing in a precision fixture and positions it at required angles. Human installs internal components: wiring harness, sensing element, gasket/seal, and cover plate with screws.
- **Workflow:** Robot presents housing → human installs wiring harness → robot tilts to access angle → human places sensing element → robot holds for screw driving → human drives 4 mounting screws → robot presents for gasket → human applies gasket and cover
- **Why it's real:** Sensor housings require precise orientation during assembly, and the internal components (especially wiring and seals) require human dexterity. Multi-step interleaved task where robot repositioning speed directly impacts cycle time.
- **Anomaly scenarios:**
  - Type A: Robot delays repositioning between assembly steps when human is ready and hands are clear
  - Type B: Human moves unexpectedly during screw driving (e.g., stripped screw requires repositioning, or human needs to re-route a wire that didn't seat correctly)

**Task 3 — Cable Harness Integration into Electronic Control Unit**
- **Real-world context:** Automotive/aerospace cable harness assembly into electronic control units (ECUs). A known manufacturing bottleneck — cable routing is too dexterous for full automation but the heavy ECU housing needs robotic support.
- **Setup:** Robot holds an ECU chassis and repositions it for cable routing access. Human routes cable bundles through channels, connects flex circuits to board connectors, applies strain relief clips, and performs continuity check.
- **Workflow:** Robot presents chassis at routing angle → human routes primary cable bundle → robot adjusts angle for connector access → human connects flex circuits → robot holds for clip insertion → human applies strain relief clips → robot presents for inspection → human performs visual/electrical check
- **Why it's real:** ECU assembly is a major HRC application area. Cable routing requires complex hand movements near the robot's grip points, creating frequent safety-distance violations with conservative ISO approaches. This is where the 40-70% productivity loss is most documented in industry.
- **Anomaly scenarios:**
  - Type A: Robot operates at minimum speed throughout cable routing even when human hands are in a different section of the chassis
  - Type B: Human pulls a cable back unexpectedly (incorrect routing discovered), rapid hand movement toward robot grip area

### Out of Scope for MVP

- **Real UR3e lab testing** — deferred to Phase 2 after simulation validation
- **Voice command / OpenVLA integration** — deferred to Phase 2; MVP uses programmatic task initiation
- **Per-operator adaptation experiments** — deferred to Phase 2; MVP uses a single operator profile
- **Full ISO certification documentation** — the framework demonstrates certifiability but does not produce actual certification packages
- **Multi-robot scenarios** — single UR3e only
- **Complex multi-product assemblies** — one product type per task scenario
- **Real-time production deployment** — this is a research prototype, not production-ready software

### MVP Success Criteria

The MVP is successful when:
1. **End-to-end pipeline works:** An anomaly is detected → AI generates recovery → Maude verifies → robot executes (or rejects) the recovery — all in Isaac Sim
2. **Both anomaly types demonstrated:** At least one efficiency anomaly and one safety anomaly correctly detected and recovered from in Task 1
3. **Zero collisions with Maude active:** Across all experimental runs, Maude never approves an unsafe recovery
4. **Throughput improvement measured:** Neuro-symbolic approach shows measurable throughput gain over conservative ISO baseline
5. **Three-way comparison data collected:** Quantitative results for all three approaches on identical scenarios
6. **Maude specifications documented:** Formal specifications are readable, auditable, and independently verifiable

### Future Vision

If the MVP and Phase 2 succeed, the framework could extend to:
- **Other cobot platforms** — Extending beyond UR3e to FANUC, KUKA, ABB collaborative robots
- **Multi-robot collaborative cells** — Formal verification of multiple robots and multiple humans in shared workspaces
- **Standardization contribution** — Providing evidence to ISO TC 299 for a formal verification-based certification pathway
- **Industrial pilot** — Partnering with a manufacturer to test the framework in a real production line
- **Open-source research tool** — Releasing the Maude specifications and AI pipeline as a reusable framework for HRC research
- **Continuous learning** — The system improves its anomaly detection and recovery strategies over time across many operators and assembly scenarios
