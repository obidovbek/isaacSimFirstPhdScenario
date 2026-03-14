"""
Unit tests for ur3e_msgs message and service type contracts.

Validates message fields (AC #1-#5 Story 1.2) and service Request/Response
(AC #1-#2 Story 1.3).

Run manually: from ur3e_ws,
  source install/setup.bash && pytest src/ur3e_msgs/test/test_message_types.py -v
Run via colcon: colcon test --packages-select ur3e_msgs
"""
from ur3e_msgs.msg import (
    HandState,
    AnomalyEvent,
    RecoveryProposal,
    SafetyState,
    MetricEvent,
)
from ur3e_msgs.srv import VerifyRecovery, ExperimentControl


class TestHandState:
    """Test HandState.msg fields and types (AC #1)."""

    def test_hand_state_has_required_fields(self):
        msg = HandState()
        assert hasattr(msg, "position")
        assert hasattr(msg, "velocity")
        assert hasattr(msg, "timestamp")

    def test_hand_state_fixed_array_lengths(self):
        msg = HandState()
        assert len(msg.position) == 3
        assert len(msg.velocity) == 3

    def test_hand_state_set_and_read_back(self):
        msg = HandState()
        msg.position = [1.0, 2.0, 3.0]
        msg.velocity = [0.1, 0.2, 0.3]
        assert list(msg.position) == [1.0, 2.0, 3.0]
        assert list(msg.velocity) == [0.1, 0.2, 0.3]


class TestAnomalyEvent:
    """Test AnomalyEvent.msg fields, types, and constants (AC #2)."""

    def test_anomaly_event_constants(self):
        assert AnomalyEvent.TYPE_A == 0
        assert AnomalyEvent.TYPE_B == 1

    def test_anomaly_event_has_required_fields(self):
        msg = AnomalyEvent()
        assert hasattr(msg, "type")
        assert hasattr(msg, "severity")
        assert hasattr(msg, "hand_state")
        assert hasattr(msg, "robot_joint_positions")
        assert hasattr(msg, "timestamp")

    def test_anomaly_event_robot_joint_positions_length(self):
        msg = AnomalyEvent()
        assert len(msg.robot_joint_positions) == 6

    def test_anomaly_event_set_and_read_back(self):
        msg = AnomalyEvent()
        msg.type = AnomalyEvent.TYPE_B
        msg.severity = 0.95
        msg.robot_joint_positions = [0.0] * 6
        assert msg.type == AnomalyEvent.TYPE_B
        assert msg.severity == 0.95

    def test_anomaly_event_nested_hand_state(self):
        msg = AnomalyEvent()
        hand = HandState()
        hand.position = [0.1, 0.2, 0.3]
        hand.velocity = [0.01, 0.02, 0.03]
        msg.hand_state = hand
        assert list(msg.hand_state.position) == [0.1, 0.2, 0.3]
        assert list(msg.hand_state.velocity) == [0.01, 0.02, 0.03]


class TestRecoveryProposal:
    """Test RecoveryProposal.msg fields and types (AC #3)."""

    def test_recovery_proposal_has_required_fields(self):
        msg = RecoveryProposal()
        assert hasattr(msg, "waypoints")
        assert hasattr(msg, "velocities")
        assert hasattr(msg, "timestamps")
        assert hasattr(msg, "anomaly_ref")
        assert hasattr(msg, "proposal_id")

    def test_recovery_proposal_dynamic_arrays(self):
        msg = RecoveryProposal()
        msg.waypoints = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
        msg.velocities = [0.5, 0.5]
        msg.timestamps = [0.0, 1.0]
        msg.anomaly_ref = 42
        msg.proposal_id = "prop-001"
        assert len(msg.waypoints) == 6
        assert msg.anomaly_ref == 42
        assert msg.proposal_id == "prop-001"


class TestSafetyState:
    """Test SafetyState.msg fields and constants (AC #4)."""

    def test_safety_state_constants(self):
        assert SafetyState.COLLABORATIVE == 0
        assert SafetyState.HOLD == 1
        assert SafetyState.RECOVERY == 2
        assert SafetyState.FALLBACK == 3

    def test_safety_state_has_required_fields(self):
        msg = SafetyState()
        assert hasattr(msg, "state")
        assert hasattr(msg, "reason")
        assert hasattr(msg, "timestamp")

    def test_safety_state_set_and_read_back(self):
        msg = SafetyState()
        msg.state = SafetyState.HOLD
        msg.reason = "anomaly detected"
        assert msg.state == SafetyState.HOLD
        assert msg.reason == "anomaly detected"


class TestMetricEvent:
    """Test MetricEvent.msg fields (AC #5)."""

    def test_metric_event_has_required_fields(self):
        msg = MetricEvent()
        assert hasattr(msg, "metric_name")
        assert hasattr(msg, "value")
        assert hasattr(msg, "component_source")
        assert hasattr(msg, "timestamp")

    def test_metric_event_set_and_read_back(self):
        msg = MetricEvent()
        msg.metric_name = "verification_latency_ms"
        msg.value = 42.5
        msg.component_source = "ur3e_maude"
        assert msg.metric_name == "verification_latency_ms"
        assert msg.value == 42.5
        assert msg.component_source == "ur3e_maude"


class TestVerifyRecoveryService:
    """Test VerifyRecovery.srv Request and Response (AC #1)."""

    def test_verify_recovery_request_has_proposal(self):
        req = VerifyRecovery.Request()
        assert hasattr(req, "proposal")
        req.proposal = RecoveryProposal()
        assert isinstance(req.proposal, RecoveryProposal)
        req.proposal.proposal_id = "test_001"
        assert req.proposal.proposal_id == "test_001"

    def test_verify_recovery_response_fields(self):
        resp = VerifyRecovery.Response()
        assert hasattr(resp, "approved")
        assert hasattr(resp, "reason")
        assert hasattr(resp, "latency_ms")
        resp.approved = True
        resp.reason = "Safe trajectory"
        resp.latency_ms = 45.2
        assert resp.approved is True
        assert resp.reason == "Safe trajectory"
        assert abs(resp.latency_ms - 45.2) < 1e-9


class TestExperimentControlService:
    """Test ExperimentControl.srv Request and Response (AC #2)."""

    def test_experiment_control_request_fields(self):
        req = ExperimentControl.Request()
        assert hasattr(req, "command")
        assert hasattr(req, "config_path")
        req.command = "START"
        req.config_path = "experiments/configs/test.yaml"
        assert req.command == "START"
        assert req.config_path == "experiments/configs/test.yaml"

    def test_experiment_control_command_values_documented(self):
        """Valid commands per .srv comment: START, STOP, CONFIGURE."""
        req = ExperimentControl.Request()
        for cmd in ("START", "STOP", "CONFIGURE"):
            req.command = cmd
            assert req.command == cmd

    def test_experiment_control_response_fields(self):
        resp = ExperimentControl.Response()
        assert hasattr(resp, "success")
        assert hasattr(resp, "message")
        resp.success = False
        resp.message = "Config file not found"
        assert resp.success is False
        assert resp.message == "Config file not found"
