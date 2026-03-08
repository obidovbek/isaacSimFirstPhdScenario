---
stepsCompleted: [step-01-init, step-02-discovery, step-02b-vision, step-02c-executive-summary, step-03-success, step-04-journeys, step-05-domain, step-06-innovation, step-07-project-type, step-08-scoping, step-09-functional, step-10-nonfunctional, step-11-polish]
inputDocuments: [product-brief-UR3eTestCase-2026-03-05.md]
workflowType: 'prd'
documentCounts:
  briefs: 1
  research: 0
  brainstorming: 0
  projectDocs: 0
classification:
  projectType: iot_embedded
  domain: process_control
  complexity: high
  projectContext: greenfield
---

# Product Requirements Document - UR3eTestCase

**Author:** Bekzod
**Date:** 2026-03-07

## Executive Summary

UR3eTestCase is a neuro-symbolic framework for formally verified human-robot collaborative assembly. It targets the fundamental tension in collaborative robotics: ISO/TS 15066 safety compliance forces cobots to operate at 40-70% reduced capacity based on worst-case human movement assumptions. This research reframes excessive safety-induced deceleration as a detectable anomaly and uses AI to generate recovery strategies — optimized trajectories and speed adjustments — that are mathematically verified through Maude rewriting logic before execution. The framework combines computer vision-based operator observation, AI-driven anomaly detection and recovery, and formal verification into an integrated pipeline validated in NVIDIA Isaac Sim with a UR3e digital twin. The primary user is the PhD researcher (Bekzod) who develops, tests, and presents the framework. The target academic output is a peer-reviewed journal publication demonstrating the system achieves the safety-productivity Pareto point: 0% collisions with near-maximum throughput.

### What Makes This Special

The architecture separates AI creativity from safety certification entirely. The AI observes the workspace, detects anomalies (both efficiency losses and safety threats), and proposes recovery actions. Maude — a formal verification system based on rewriting logic — acts as an independent gatekeeper that mathematically proves each proposed action complies with physics, kinematics, and ISO/TS 15066 constraints. No AI-generated action reaches the robot without formal proof of safety. The safety function contains zero learned parameters, making it certifiable under IEC 62061 / ISO 13849 without solving the intractable neural network verification problem. This "AI proposes, Maude disposes" pattern is the core contribution: it enables the benefits of learning-based robotics while maintaining unconditional formal safety guarantees. The anomaly-as-inefficiency reframing — treating unnecessary slowdown as the anomaly to detect and recover from — is a novel academic contribution that unifies anomaly detection with productivity optimization.

## Project Classification

- **Project Type:** IoT/Embedded — Cyber-physical robotics system with sensors (overhead camera, torque sensors), real-time control requirements, and hardware interfaces (UR3e cobot via Isaac Sim and physical lab)
- **Domain:** Process Control / Industrial Automation — Collaborative manufacturing cell with functional safety requirements (ISO/TS 15066), formal verification, and real-time decision-making
- **Complexity:** High — Safety-critical system requiring ISO compliance, formal mathematical verification, multi-modal AI (vision + prediction + recovery generation), and hardware-in-the-loop validation
- **Project Context:** Greenfield — New research framework built from scratch as a PhD case study

## Success Criteria

### User Success

**Researcher (Bekzod):**
- End-to-end pipeline executes without manual intervention: anomaly detected → AI recovery proposed → Maude verifies → robot acts — in a single automated loop within Isaac Sim
- Experimental results are reproducible: running the same scenario twice produces statistically consistent metrics
- Maude specifications are readable and auditable: a formal methods reviewer can follow the verification logic without needing the AI code
- Results are compelling enough for journal peer review: clear quantitative evidence of the Pareto point improvement

**PhD Committee:**
- The core contribution is demonstrably novel: no existing system combines AI-generated recovery with formal verification in HRC
- Experimental methodology is rigorous: controlled three-way comparison with statistical significance
- The anomaly-as-inefficiency reframing is clearly argued and empirically supported

### Business Success

N/A for commercial metrics. Academic equivalents:

- **3-month milestone:** MVP pipeline operational in Isaac Sim with Task 1 (PCB assembly) — both anomaly types detected and recovered, Maude verifying all recovery actions
- **12-month milestone:** Journal paper submitted with full experimental results across multiple assembly tasks, three-way comparison data, and formal Maude specifications documented
- **PhD defense:** Committee accepts the framework as a valid and novel contribution to anomaly detection and recovery in safety-critical HRC

### Technical Success

- **Zero collision guarantee:** 0% collisions across all experimental runs when Maude verification is active, regardless of AI prediction accuracy
- **Throughput improvement:** Neuro-symbolic approach achieves >95% of maximum throughput (vs. ~60-66% for conservative ISO baseline)
- **Verification latency:** Maude verification completes within real-time constraints of the assembly task (target: <200ms per recovery proposal)
- **Anomaly detection accuracy:** Both Type A (efficiency) and Type B (safety) anomalies correctly identified at >90% rate across experimental cycles
- **Recovery generation rate:** AI produces at least one viable recovery strategy for >85% of detected anomalies
- **Per-operator adaptation:** AI achieves stable prediction accuracy within a reasonable number of assembly cycles per operator

### Measurable Outcomes

| Metric | Target | Measurement Method |
|---|---|---|
| Collisions (Maude active) | 0% | Isaac Sim collision detection across all runs |
| Throughput vs. maximum | >95% | Cycle time comparison against unconstrained baseline |
| Maude verification latency | <200ms | Timestamp logging per verification call |
| Anomaly detection accuracy | >90% | Ground-truth labeled scenarios vs. detections |
| Recovery generation success | >85% | Proposed recoveries per detected anomaly |
| Three-way comparison | Complete | All three approaches tested on identical scenarios |

*Exact targets to be refined through initial experimentation*

## Product Scope & Phased Development

### MVP Strategy & Philosophy

**MVP Approach:** Problem-Solving MVP — Demonstrate the core thesis that formal verification can enable safe AI-driven recovery in HRC without sacrificing throughput. The minimum that makes reviewers say "this works" is a single assembly task with both anomaly types detected, recovered, and formally verified.

**Resource Requirements:** Solo PhD researcher (Bekzod) with laptop (RTX 3060 6GB) for development, lab workstations available for intensive experiment runs.

### MVP Feature Set (Phase 1)

**Core User Journeys Supported:**
- Journey 1 (Development & Experimentation) — Full pipeline execution
- Journey 2 (Anomaly Recovery Demo) — Both anomaly types demonstrated

**Must-Have Capabilities:**

| Capability | Justification | Without It? |
|---|---|---|
| Isaac Sim UR3e digital twin with overhead camera | No experiment platform exists | Product fails — no way to run experiments |
| AI anomaly detection (Type A + Type B) | Core thesis requirement | Product fails — nothing to detect or recover |
| AI recovery generation (speed adjustment + trajectory replanning) | Core thesis requirement | Product fails — no recovery to verify |
| Maude formal verification of recovery proposals | Core thesis requirement | Product fails — no formal safety guarantee |
| Three-way comparison instrumentation | Required for journal paper | Paper rejected — no comparative evidence |
| Metrics logging (collision rate, throughput, latency) | Required for quantitative claims | Paper rejected — no measurable results |
| Task 1: PCB Component Insertion scenario | At least one task needed for experiments | No experimental data |
| Human avatar with scriptable trajectories | Reproducible experiments | Results not reproducible |

### Post-MVP Features

**Phase 2 (Growth — After MVP Validation):**

| Feature | Dependency | Value Added |
|---|---|---|
| Task 2: Sensor Housing Assembly | MVP pipeline working | Broader experimental validation |
| Task 3: ECU Cable Harness Integration | MVP pipeline working | Most complex task, strongest validation |
| Voice command via OpenVLA | MVP pipeline working | Novel interaction modality |
| Per-operator adaptation | Anomaly detection stable | Personalized safety optimization |
| Real UR3e lab validation | All simulation experiments complete | Sim-to-real transfer evidence |

**Phase 3 (Expansion — Post-PhD Vision):**

| Feature | Dependency | Value Added |
|---|---|---|
| Multi-cobot platform support (FANUC, KUKA, ABB) | Proven architecture | Generalizability evidence |
| Multi-robot/multi-human cells | Core framework validated | Scalability demonstration |
| ISO TC 299 standardization contribution | Published results | Industry impact |
| Industrial pilot with manufacturing partner | Published results + industry interest | Real-world validation |
| Open-source release | Published results | Community adoption |

### Risk Assessment

**Technical Risks:**

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Maude verification >200ms | Medium | High — degrades to conservative ISO | Profile early; simplify specs; pre-compute common cases |
| 6GB VRAM insufficient for Isaac Sim + AI | Medium | Medium — slows development | Run headless; use lab machines for training; keep models small |
| AI recovery quality too low | Medium | Medium — low throughput gains | Start with simple speed adjustments; use Maude feedback to improve |
| ROS2 bridge latency unpredictable | Low | Medium — adds verification delay | Measure and report; account in timing parameters |
| Isaac Sim UR3e model inaccurate | Low | High — sim results don't transfer to real hardware | Validate kinematic model against manufacturer specs; compare sim vs. real trajectories |
| Maude specification parameter errors | Medium | Medium — overly conservative or unsafe verification | Systematic parameter validation against UR3e datasheet; sensitivity analysis as part of experiments |
| Formal verification of dynamic properties intractable | Low | Medium — reduces verification scope | Reduce to static property verification (position/velocity bounds); argue this is still stronger than no verification |

**Academic & Market Risks:**

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Reviewers don't accept anomaly-as-inefficiency reframing | Low | High — paper rejected | Frame as complementary to safety anomalies; both types in scope; emphasize unification argument |
| Similar work published before submission | Low | High — novelty claim weakened | Monitor arxiv/conferences; emphasize specific Maude + AI combination |
| Committee wants more assembly tasks | Medium | Medium — extends timeline | Design modular pipeline so tasks are easy to add post-MVP |
| AI recovery proposals too poor for meaningful Maude approval rate | Medium | Medium — weak experimental results | Start with simplest recoveries (speed scaling) before trajectory replanning; use Maude rejection feedback to guide AI training |

**Resource Risks:**

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Laptop GPU fails or becomes insufficient | Low | High — no development platform | Lab workstations as backup; cloud GPU as last resort |
| Timeline extends beyond PhD schedule | Medium | High — degree completion | MVP-first approach; publish with Task 1 results if needed |
| Maude learning curve steeper than expected | Medium | Medium — delays formal specs | Start Maude specs early in parallel with AI development |

## User Journeys

### Journey 1: Development & Experimentation (Happy Path)

**Bekzod, PhD Researcher — Building and running the first successful experiment**

Bekzod opens his workstation and launches Isaac Sim. The UR3e digital twin loads in the collaborative assembly cell — overhead camera positioned, PCB fixture on the workbench, human avatar ready. He's been iterating on the Maude specifications for the past week, refining the safety envelope rules for minimum separation distance.

Today he runs the full pipeline for the first time. He triggers Task 1 programmatically: the robot picks up the PCB fixture and presents it at 30 degrees. He controls the human avatar to begin inserting a capacitor. The AI observation model tracks the avatar's hand positions and builds the movement pattern baseline.

After several cycles, the AI detects a Type A anomaly — the robot is waiting at full safety distance to reposition the PCB, but the avatar's hands are 0.35m away from the robot path. The AI proposes a recovery: accelerate the repositioning to 80% speed since the human is clear. The proposal goes to Maude. Bekzod watches the terminal — Maude checks the trajectory against ISO/TS 15066 separation distance, UR3e joint limits, and velocity constraints. Verification passes in 140ms. The robot repositions faster. Cycle time drops by 0.6 seconds.

He runs 50 cycles, exports the metrics CSV, and sees the first real data: 0 collisions, 94.2% throughput, all recoveries verified. He saves the Maude specification alongside the experiment log. This is the first data point for the journal paper.

**Capabilities revealed:** Isaac Sim integration, programmatic scenario triggering, AI observation pipeline, anomaly detection, recovery generation, Maude verification interface, metrics logging and export, experiment reproducibility.

### Journey 2: Anomaly Recovery Demo (Core Thesis Scenario)

**Bekzod — Demonstrating both anomaly types in a single experiment run**

Bekzod prepares the demo scenario he'll use for his PhD committee presentation. He configures Task 1 with scripted anomaly injections — after cycle 8, the human avatar will reach across the workspace unexpectedly (Type B safety anomaly), simulating a worker catching a dropped component.

The experiment runs. Cycles 1-7 proceed normally — the AI learns the pattern, starts proposing Type A efficiency recoveries that Maude approves. Throughput climbs from 62% (conservative ISO baseline) to 96%.

Cycle 8: the avatar's hand suddenly moves at 0.6 m/s toward the robot's planned path. The AI detects the trajectory deviation — this doesn't match the learned pattern. It flags a Type B safety anomaly and proposes a recovery: immediate protective hold, zero velocity. Maude receives the proposal and independently computes the worst-case reachable set: at the avatar's current velocity and maximum human acceleration (3.0 m/s^2, per ISO/TS 15066 section 5.5.4), the minimum separation distance will be violated within 180ms. Maude approves the hold. The robot stops. No collision.

The avatar's hand stabilizes. Maude detects: hand velocity < 0.1 m/s, distance to robot path > 0.25m. It transitions back to collaborative working. The robot resumes.

Bekzod captures the full trace: the AI was wrong about what the human would do, but Maude caught it. The safety guarantee held. This is the slide he'll present to the committee.

**Capabilities revealed:** Scripted anomaly injection, Type B safety detection, worst-case reachable set computation, Maude state transitions (Collaborative_Working to Human_Safety_Hold), full experiment trace capture for presentation.

### Journey 3: System Failure & Debugging (Edge Case)

**Bekzod — Diagnosing why Maude is rejecting valid recoveries**

Bekzod notices something wrong during experimentation: Maude is rejecting 40% of AI-proposed Type A recoveries that look reasonable. Throughput is only 78% instead of the expected >95%. The system is safe — zero collisions — but too conservative.

He examines the Maude verification logs. Each rejected recovery has a specific rejection reason: "workspace boundary constraint violated." He traces the issue — the UR3e workspace boundary in his Maude specification is defined 5cm tighter than the actual kinematic limits. The AI proposes trajectories that are physically valid for the UR3e but fall outside Maude's overly conservative boundary definition.

He updates the Maude specification with corrected workspace boundaries, re-verifies the safety properties, and reruns the experiment. Maude now approves 92% of Type A recoveries. Throughput jumps to 96.1%.

He documents the debugging process and the specification correction in his experiment log — this becomes a discussion point in the paper about the sensitivity of formal specifications to parameter accuracy.

**Capabilities revealed:** Maude verification logging with rejection reasons, specification debugging workflow, parameter sensitivity analysis, experiment comparison (before/after specification changes).

### Journey 4: PhD Committee Review (Secondary User)

**Professor reviewing experimental results and Maude specifications**

A committee member receives Bekzod's draft paper and supplementary materials. She opens the results section and sees the three-way comparison table: Pure ML achieved 100% throughput but had 7.7% collision trajectories. Conservative ISO had 0% collisions but only 63% throughput. The neuro-symbolic approach shows 0% collisions at 96.1% throughput.

She wants to verify the safety claim. She opens the Maude specification file — it's a self-contained algebraic specification defining the safety envelope, state transitions, and verification properties. She can read the rewriting rules: if minimum separation distance is violated by the proposed trajectory, the recovery is rejected. No neural network parameters appear anywhere in the safety function.

She checks the experiment logs — every single recovery action has a Maude verification timestamp and result (approved/rejected with reason). The trace is auditable. She's satisfied that the safety guarantee is independent of AI accuracy.

She notes in her review: the anomaly-as-inefficiency reframing is novel, the "AI proposes, Maude disposes" architecture is clean, and the quantitative Pareto point is well-supported.

**Capabilities revealed:** Results export for publication, auditable Maude specifications, per-action verification logs, three-way comparison data presentation.

### Journey Requirements Summary

| Capability Area | Revealed By Journey |
|---|---|
| Isaac Sim digital twin setup & control | Journey 1, 2 |
| Programmatic scenario triggering & anomaly injection | Journey 1, 2 |
| AI observation & pattern learning pipeline | Journey 1, 2 |
| Anomaly detection (Type A + Type B) | Journey 1, 2 |
| AI recovery generation | Journey 1, 2, 3 |
| Maude verification interface & state transitions | Journey 1, 2, 3 |
| Maude verification logging with rejection reasons | Journey 3, 4 |
| Metrics logging, export, and comparison | Journey 1, 2, 3, 4 |
| Experiment reproducibility & trace capture | Journey 1, 2, 4 |
| Maude specification debugging workflow | Journey 3 |
| Three-way comparison instrumentation | Journey 1, 4 |
| Auditable specification & verification logs for review | Journey 4 |

## Domain-Specific Requirements

### Compliance & Regulatory

**ISO/TS 15066:2016 — Robots and robotic devices: Collaborative robots**
- **Section 5.5.4 (Speed and separation monitoring):** Primary reference for safety distance computation. The Maude specification must implement the separation distance formula: S = v_h * T_r + 0.5 * a_h * T_r^2 + v_r * T_r + C (where v_h = human velocity, T_r = reaction time, a_h = maximum human acceleration, v_r = robot velocity, C = intrusion distance)
- **Maximum human hand acceleration:** 3.0 m/s^2 (used in worst-case reachable set computation)
- **Minimum protective separation distance:** Must be computed per-timestep based on actual sensor data, not fixed values

**ISO 13849-1 — Safety of machinery: Safety-related parts of control systems**
- Referenced to argue certifiability: the Maude safety function contains zero learned parameters and follows deterministic logic, making it amenable to PLd/PLe analysis
- The framework demonstrates compliance potential but does not produce formal certification documentation (out of scope for PhD)

**IEC 62061 — Functional safety of safety-related control systems**
- Referenced to contrast with neural network verification requirements: the standard requires deterministic failure mode analysis, which is feasible for the Maude specification but intractable for production-sized neural networks
- Used as the argument for why separating AI from the safety function is architecturally necessary

**Scope clarification:** The framework demonstrates that its safety function is certifiable in principle under these standards. Actual certification is not in scope for the PhD research.

## Innovation & Novel Patterns

### Detected Innovation Areas

**1. "AI Proposes, Maude Disposes" Architecture**
The separation of AI creativity from formal safety verification is a novel architectural pattern in collaborative robotics. No existing system uses a formal verification gatekeeper (Maude rewriting logic) to filter AI-generated robot actions in real-time. This sidesteps the intractable neural network verification problem entirely — instead of certifying the AI, you certify the verifier.

**2. Anomaly-as-Inefficiency Reframing**
Traditional anomaly detection in robotics focuses on detecting dangerous events (collisions, equipment failure). This research reframes the problem: the anomaly is the unnecessary productivity loss caused by overly conservative safety parameters. This unifies anomaly detection with productivity optimization under a single theoretical framework — a novel academic contribution.

**3. Neuro-Symbolic Integration for Safety-Critical Robotics**
While neuro-symbolic AI is an active research area, its application to safety-critical robot control with formal guarantees is unexplored. The specific combination — diffusion/vision models for perception and prediction, rewriting logic for verification — creates a new design pattern for certifiable AI-driven robotics.

**4. Quantified Safety-Productivity Pareto Frontier**
No existing work has empirically measured the exact cost of formal safety guarantees in terms of HRC throughput. This research produces the first data point on this frontier, providing concrete evidence for the standards community (ISO TC 299) about the feasibility of AI-enhanced cobot safety.

### Market Context & Competitive Landscape

**Academic landscape:**
- Runtime verification for robotics exists (e.g., ROSMonitoring, Temporal Logic monitors) but focuses on post-hoc checking, not real-time AI recovery verification
- Learning-based intent prediction for HRC exists (e.g., anticipatory planning) but without formal safety guarantees
- Formal methods for robot safety exist (e.g., model checking of safety controllers) but without AI-generated recovery strategies
- No published work combines all three: AI anomaly detection + AI recovery generation + formal verification in HRC

**Industry landscape:**
- Universal Robots provides safety-rated monitored stop and speed/separation monitoring, but based on fixed parameters
- No commercial cobot system uses learning-based safety optimization with formal guarantees
- ISO/TS 15066 compliance is achieved through conservative fixed parameters, not adaptive verification

### Validation Approach

- **Three-way experimental comparison** validates the innovation quantitatively: same scenarios, three approaches, clear metrics
- **Formal proof of safety independence:** Demonstrate that Maude's verification result is identical regardless of AI accuracy — the safety function is provably independent of the learned components
- **Ablation study potential:** Remove Maude (Pure ML baseline) to show what happens without the innovation; remove AI (Conservative ISO baseline) to show what happens without the other innovation
- **Reproducibility:** All experiments in Isaac Sim with scripted scenarios ensure any reviewer can reproduce results

## Technical Architecture & Integration

### System Overview

Cyber-physical robotics research framework where the UR3e cobot controller and sensor interfaces connect through ROS2 to an AI pipeline and formal verification system. Runs primarily in simulation (Isaac Sim) with Phase 2 targeting real hardware. All software components written in Python with ROS2 as communication middleware.

### System Integration Architecture

```
Isaac Sim (UR3e + Camera + Human Avatar)
    | ROS2 Bridge
AI Pipeline (Observation -> Anomaly Detection -> Recovery Generation)
    | ROS2 Service
Maude Verification System
    | Verified command
Isaac Sim (Robot Controller)
```

**Data Flows:**
- Camera frames -> AI observation model (hand position, velocity extraction)
- Robot state (joint positions, velocities) -> AI + Maude
- AI recovery proposal (trajectory waypoints + velocities) -> Maude
- Maude verification result (approved/rejected + reason) -> Robot controller
- All data points -> Metrics logger (CSV/JSON export)

### Hardware Requirements

**Primary Development Workstation (Laptop):**
- CPU: AMD Ryzen 7 6800HS (8 cores, 16 threads, 45W)
- RAM: 16 GB DDR5 @ 4800 MT/s
- GPU: NVIDIA RTX 3060 Laptop (6 GB VRAM, 80W)
- Sufficient for: Isaac Sim (basic scenes), AI model training (small models), Maude verification, ROS2 nodes
- Limitation: 6 GB VRAM constrains Isaac Sim scene complexity and AI model size simultaneously

**Lab Workstation (Available if needed):**
- Higher-spec machines for compute-intensive tasks (large-scale experiments, AI training with larger batch sizes, complex Isaac Sim scenes)

**Phase 2 Hardware (Real UR3e Lab):**
- UR3e cobot with teach pendant and control box
- Overhead camera (model TBD) for hand tracking
- Torque sensors (integrated in UR3e joints)
- Lab PC connected to UR3e via RTDE (Ethernet, 500Hz)

### Technology Stack

**Programming Language:** Python (all components)

**Communication Middleware:** ROS2
- All components communicate via ROS2 topics, services, and actions
- Isaac Sim connects via ROS2 bridge (isaac_ros_bridge)
- Maude called from Python via subprocess or socket wrapper

**Component Breakdown:**

| Component | Technology | ROS2 Interface |
|---|---|---|
| Isaac Sim (simulation) | NVIDIA Isaac Sim + isaac_ros_bridge | Publishes: camera frames, robot state. Subscribes: joint commands |
| AI Observation | Python + OpenCV / computer vision model | Subscribes: camera frames. Publishes: hand position, velocity |
| Anomaly Detection | Python + ML model (TBD: PyTorch or similar) | Subscribes: hand data, robot state. Publishes: anomaly events |
| Recovery Generation | Python + ML model | Subscribes: anomaly events, current state. Publishes: recovery proposals |
| Maude Verification | Maude 3.x (called from Python wrapper) | ROS2 service: receives proposal, returns verified/rejected |
| Robot Controller | Python ROS2 node | Subscribes: verified commands. Publishes: joint commands to Isaac Sim |
| Metrics Logger | Python | Subscribes: all topics. Writes: CSV/JSON logs |

**Phase 2 additions:**
- OpenVLA for voice command processing (Python)
- Real UR3e driver via ur_robot_driver ROS2 package (replaces Isaac Sim interface)

### Implementation Considerations

**Isaac Sim + ROS2 Integration:**
- Use NVIDIA's official isaac_ros packages for ROS2 bridge
- UR3e model loaded as USD asset with accurate collision meshes and joint limits
- Simulated camera publishes sensor_msgs/Image on ROS2 topic
- Robot controlled via JointState or trajectory_msgs

**Maude Integration Pattern:**
- Python wrapper class that serializes recovery proposals to Maude input format
- Calls Maude via subprocess (simplest) or persistent socket connection (faster)
- Parses Maude output for verification result and rejection reason
- Exposed as a ROS2 service for clean integration with the pipeline

**Development Workflow:**
- Each component developed and tested as an independent ROS2 node
- Integration tested via ROS2 launch files that start the full pipeline
- Experiment configurations stored as YAML/JSON files for reproducibility
- Metrics collected via ROS2 bag recording + custom CSV logger

**VRAM Management (6 GB constraint):**
- Isaac Sim basic scene: ~2-3 GB VRAM
- AI models (observation + anomaly detection + recovery): ~1-2 GB VRAM
- Keep AI models lightweight for laptop; use lab machines for training larger variants
- If VRAM constrained: run Isaac Sim headless (no GUI rendering) to save ~1 GB

## Functional Requirements

### Simulation Environment & Digital Twin

- **FR1:** Researcher can load a UR3e collaborative assembly cell in Isaac Sim with overhead camera, workbench, and human avatar
- **FR2:** Researcher can configure assembly task scenarios (workpiece type, fixture position, task sequence) via configuration files
- **FR3:** Researcher can script human avatar trajectories and anomaly injection events for reproducible experiments
- **FR4:** Researcher can control the human avatar interactively during development and testing
- **FR5:** System can publish simulated camera frames and robot state to the AI pipeline via ROS2

### AI Observation & Anomaly Detection

- **FR6:** System can extract human hand position and velocity from overhead camera frames in real-time
- **FR7:** System can build a baseline movement pattern model from observed assembly cycles
- **FR8:** System can detect Type A anomalies (efficiency loss from unnecessary safety-induced deceleration)
- **FR9:** System can detect Type B anomalies (safety threat from unexpected human motion toward robot path)
- **FR10:** System can classify detected anomalies by type and publish anomaly events with contextual data (hand position, velocity, robot state)

### AI Recovery Generation

- **FR11:** System can generate speed adjustment recovery proposals for Type A anomalies
- **FR12:** System can generate trajectory replanning recovery proposals for Type A anomalies
- **FR13:** System can generate protective hold proposals for Type B anomalies
- **FR14:** System can generate path replanning proposals to resume operation after Type B anomalies
- **FR15:** System can format recovery proposals as structured data (trajectory waypoints, velocities, timestamps) for verification

### Formal Verification (Maude)

- **FR16:** System can send recovery proposals to Maude for formal verification and receive approved/rejected results with rejection reasons
- **FR17:** Maude specification can verify ISO/TS 15066 separation distance compliance for proposed trajectories
- **FR18:** Maude specification can verify UR3e kinematic feasibility (joint limits, velocity limits, workspace boundaries)
- **FR19:** Maude specification can verify force and speed limits per ISO/TS 15066 section 5.5.4
- **FR20:** System can perform verification statelessly (each proposal verified independently)
- **FR21:** Researcher can edit and update Maude specifications from within the framework and reload them without restarting the pipeline
- **FR22:** System can log every verification decision with timestamp, proposal details, result, and rejection reason

### Robot Control & Safety State Management

- **FR23:** System can execute only Maude-verified recovery commands on the robot
- **FR24:** System can transition between safety states (Collaborative Working, Human Safety Hold, Recovery Execution)
- **FR25:** System can fall back to conservative ISO behavior when Maude verification is unavailable or times out
- **FR26:** System can resume collaborative operation after a Type B safety hold when safe conditions are restored

### Experiment Management & Comparison

- **FR27:** Researcher can run the full pipeline end-to-end without manual intervention (detect, recover, verify, execute loop)
- **FR28:** Researcher can configure and run three-way comparison experiments (Pure ML, Conservative ISO, Neuro-Symbolic) on identical scenarios
- **FR29:** Researcher can run batch experiments with multiple cycles and collect aggregated metrics
- **FR30:** Researcher can reproduce any experiment by reloading its configuration and scenario files
- **FR31:** Researcher can define multiple assembly task scenarios (PCB insertion, sensor housing, cable harness) as modular configurations

### Monitoring & Dashboard

- **FR32:** Researcher can view a real-time dashboard showing current anomaly count, throughput percentage, and Maude verification decisions during experiments
- **FR33:** Researcher can view live safety state transitions and current separation distance on the dashboard
- **FR34:** Researcher can view Maude verification latency per decision on the dashboard

### Data, Metrics & Reporting

- **FR35:** System can log all measurable outcomes (collision rate, throughput, verification latency, anomaly detection accuracy, recovery success rate) per experiment run
- **FR36:** Researcher can export experiment results as CSV/JSON for analysis and publication
- **FR37:** Researcher can capture full experiment traces (every anomaly event, recovery proposal, Maude decision, robot action) for audit
- **FR38:** Researcher can compare metrics across experiment runs and across the three comparison approaches
- **FR39:** System can record ROS2 bag files for full experiment replay

## Non-Functional Requirements

### Performance

- **NFR1:** Maude verification completes within 200ms per recovery proposal under normal conditions
- **NFR2:** Maude verification hard timeout at 500ms; system falls back to conservative ISO if exceeded
- **NFR3:** Camera frame processing (hand position/velocity extraction) completes within 33ms (30fps real-time)
- **NFR4:** End-to-end pipeline latency from anomaly detection to verified robot command does not exceed 800ms
- **NFR5:** Dashboard updates at minimum 5Hz during active experiments
- **NFR6:** Isaac Sim physics simulation maintains stable 60Hz timestep during experiments

### Reliability & Safety

- **NFR7:** System maintains zero collision guarantee regardless of AI component failures — any AI failure triggers conservative ISO fallback
- **NFR8:** If any ROS2 node crashes during an experiment, the robot defaults to protective stop (safe state)
- **NFR9:** Maude verification service unavailability triggers automatic fallback to conservative ISO behavior, not system halt
- **NFR10:** All experiment data is flushed to disk at minimum every 5 seconds to prevent data loss on crash
- **NFR11:** Safety state transitions (Collaborative Working to Human Safety Hold) complete within one control cycle

### Integration

- **NFR12:** All inter-component communication uses standard ROS2 message types where available (sensor_msgs, trajectory_msgs, std_msgs)
- **NFR13:** Maude integration wrapper handles Maude process crashes gracefully with automatic restart and fallback
- **NFR14:** Isaac Sim ROS2 bridge maintains stable connection for minimum 1000 continuous assembly cycles without requiring restart
- **NFR15:** System operates within 6GB VRAM budget (Isaac Sim + AI models combined) on the development laptop

### Reproducibility

- **NFR16:** Scripted experiments with identical configuration and fixed random seeds produce identical results across runs
- **NFR17:** All experiment configurations (scenario, parameters, model versions, Maude spec version) are captured in metadata for exact reproduction
- **NFR18:** ROS2 bag recordings contain sufficient data to replay and verify any experiment offline
- **NFR19:** Three-way comparison experiments run on identical scenario configurations with only the control strategy changed
