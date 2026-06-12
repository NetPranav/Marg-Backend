"""
Shipment State Machine — validates and enforces status transitions.

This is the single source of truth for what transitions are allowed.
All operations MUST go through this module to change shipment status.
"""
from common.enums import ShipmentStatus


# Map of current_status → set of valid next statuses
TRANSITION_MAP = {
    ShipmentStatus.CREATED: {
        ShipmentStatus.READY_FOR_ASSIGNMENT,
        ShipmentStatus.CANCELLED,
    },
    ShipmentStatus.READY_FOR_ASSIGNMENT: {
        ShipmentStatus.TRUCK_ASSIGNED,
        ShipmentStatus.CANCELLED,
    },
    ShipmentStatus.TRUCK_ASSIGNED: {
        ShipmentStatus.DRIVER_ASSIGNED,
        ShipmentStatus.READY_FOR_ASSIGNMENT,  # Unassign truck
        ShipmentStatus.CANCELLED,
    },
    ShipmentStatus.DRIVER_ASSIGNED: {
        ShipmentStatus.DOCK_RESERVED,
        ShipmentStatus.TRUCK_ASSIGNED,  # Unassign driver
        ShipmentStatus.CANCELLED,
    },
    ShipmentStatus.DOCK_RESERVED: {
        ShipmentStatus.READY_FOR_DISPATCH,
        ShipmentStatus.DRIVER_ASSIGNED,  # Release dock
        ShipmentStatus.CANCELLED,
    },
    ShipmentStatus.READY_FOR_DISPATCH: {
        ShipmentStatus.DISPATCHED,
        ShipmentStatus.CANCELLED,
    },
    ShipmentStatus.DISPATCHED: {
        ShipmentStatus.IN_TRANSIT,
        ShipmentStatus.FAILED,
    },
    ShipmentStatus.IN_TRANSIT: {
        ShipmentStatus.ARRIVED_AT_WAREHOUSE,
        ShipmentStatus.FAILED,
    },
    ShipmentStatus.ARRIVED_AT_WAREHOUSE: {
        ShipmentStatus.WAITING_FOR_DOCK,
        ShipmentStatus.DOCK_ASSIGNED,  # Direct dock assignment if available
        ShipmentStatus.FAILED,
    },
    ShipmentStatus.WAITING_FOR_DOCK: {
        ShipmentStatus.DOCK_ASSIGNED,
        ShipmentStatus.FAILED,
    },
    ShipmentStatus.DOCK_ASSIGNED: {
        ShipmentStatus.UNLOADING,
        ShipmentStatus.FAILED,
    },
    ShipmentStatus.UNLOADING: {
        ShipmentStatus.COMPLETED,
        ShipmentStatus.FAILED,
    },
    # Terminal states — no transitions out
    ShipmentStatus.COMPLETED: set(),
    ShipmentStatus.CANCELLED: set(),
    ShipmentStatus.FAILED: set(),
}


class InvalidTransitionError(Exception):
    """Raised when an invalid state transition is attempted."""
    def __init__(self, current_status, target_status):
        self.current_status = current_status
        self.target_status = target_status
        super().__init__(
            f"Invalid transition: {current_status} → {target_status}"
        )


def validate_transition(current_status: str, target_status: str) -> bool:
    """
    Check if transitioning from current_status to target_status is allowed.
    Returns True if valid, raises InvalidTransitionError otherwise.
    """
    valid_targets = TRANSITION_MAP.get(current_status, set())
    if target_status not in valid_targets:
        raise InvalidTransitionError(current_status, target_status)
    return True


def transition_shipment(shipment, target_status: str) -> str:
    """
    Validate and apply a status transition to a shipment.
    Returns the previous status for audit logging.
    """
    previous_status = shipment.status
    validate_transition(previous_status, target_status)
    shipment.status = target_status
    shipment.save(update_fields=['status', 'updated_at'])
    return previous_status


def get_valid_transitions(current_status: str) -> list:
    """Return a list of valid target statuses for the given current status."""
    return list(TRANSITION_MAP.get(current_status, set()))
