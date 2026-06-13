from django.db import models


class UserRole(models.TextChoices):
    """Roles available across the LogiMind platform."""
    SUPER_ADMIN = 'SUPER_ADMIN', 'Super Admin'
    FACTORY_MANAGER = 'FACTORY_MANAGER', 'Factory Manager'
    WAREHOUSE_MANAGER = 'WAREHOUSE_MANAGER', 'Warehouse Manager'
    DRIVER = 'DRIVER', 'Driver'


class OrganizationType(models.TextChoices):
    """Types of organizations operating on the LogiMind platform."""
    FACTORY = 'FACTORY', 'Factory'
    WAREHOUSE = 'WAREHOUSE', 'Warehouse'
    LOGISTICS_PROVIDER = 'LOGISTICS_PROVIDER', 'Logistics Provider'


class WarehouseType(models.TextChoices):
    """Categorization of warehouses."""
    DESTINATION_WAREHOUSE = 'DESTINATION_WAREHOUSE', 'Destination Warehouse'
    TRANSIT_WAREHOUSE = 'TRANSIT_WAREHOUSE', 'Transit Warehouse'
    DISTRIBUTION_CENTER = 'DISTRIBUTION_CENTER', 'Distribution Center'



class DockStatus(models.TextChoices):
    """Operational status of a warehouse dock bay."""
    AVAILABLE = 'AVAILABLE', 'Available'
    OCCUPIED = 'OCCUPIED', 'Occupied'
    MAINTENANCE = 'MAINTENANCE', 'Maintenance'
    RESERVED = 'RESERVED', 'Reserved'


class DockType(models.TextChoices):
    """Type of operations a dock bay supports."""
    LOADING = 'LOADING', 'Loading'
    UNLOADING = 'UNLOADING', 'Unloading'
    BOTH = 'BOTH', 'Both'


class TruckStatus(models.TextChoices):
    """Current operational status of a truck."""
    AVAILABLE = 'AVAILABLE', 'Available'
    IN_TRANSIT = 'IN_TRANSIT', 'In Transit'
    UNDER_MAINTENANCE = 'UNDER_MAINTENANCE', 'Under Maintenance'
    OFFLINE = 'OFFLINE', 'Offline'


class ShipmentType(models.TextChoices):
    """Category of goods being shipped."""
    RAW_MATERIAL = 'RAW_MATERIAL', 'Raw Material'
    FINISHED_GOODS = 'FINISHED_GOODS', 'Finished Goods'
    RETURN_LOAD = 'RETURN_LOAD', 'Return Load'


class ShipmentPriority(models.TextChoices):
    """Urgency level of a shipment."""
    LOW = 'LOW', 'Low'
    MEDIUM = 'MEDIUM', 'Medium'
    HIGH = 'HIGH', 'High'
    CRITICAL = 'CRITICAL', 'Critical'


class ShipmentStatus(models.TextChoices):
    """Full lifecycle status of a shipment (15 states)."""
    CREATED = 'CREATED', 'Created'
    READY_FOR_ASSIGNMENT = 'READY_FOR_ASSIGNMENT', 'Ready for Assignment'
    TRUCK_ASSIGNED = 'TRUCK_ASSIGNED', 'Truck Assigned'
    DRIVER_ASSIGNED = 'DRIVER_ASSIGNED', 'Driver Assigned'
    DOCK_RESERVED = 'DOCK_RESERVED', 'Dock Reserved'
    READY_FOR_DISPATCH = 'READY_FOR_DISPATCH', 'Ready for Dispatch'
    DISPATCHED = 'DISPATCHED', 'Dispatched'
    IN_TRANSIT = 'IN_TRANSIT', 'In Transit'
    ARRIVED_AT_WAREHOUSE = 'ARRIVED_AT_WAREHOUSE', 'Arrived at Warehouse'
    WAITING_FOR_DOCK = 'WAITING_FOR_DOCK', 'Waiting for Dock'
    DOCK_ASSIGNED = 'DOCK_ASSIGNED', 'Dock Assigned'
    UNLOADING = 'UNLOADING', 'Unloading'
    COMPLETED = 'COMPLETED', 'Completed'
    CANCELLED = 'CANCELLED', 'Cancelled'
    FAILED = 'FAILED', 'Failed'


# ─── Phase 2 Enums ──────────────────────────────────────────────────────────


class ShipmentEventType(models.TextChoices):
    """Types of events recorded in the shipment timeline."""
    SHIPMENT_CREATED = 'SHIPMENT_CREATED', 'Shipment Created'
    TRUCK_ASSIGNED = 'TRUCK_ASSIGNED', 'Truck Assigned'
    TRUCK_UNASSIGNED = 'TRUCK_UNASSIGNED', 'Truck Unassigned'
    DRIVER_ASSIGNED = 'DRIVER_ASSIGNED', 'Driver Assigned'
    DRIVER_UNASSIGNED = 'DRIVER_UNASSIGNED', 'Driver Unassigned'
    DOCK_RESERVED = 'DOCK_RESERVED', 'Dock Reserved'
    DISPATCHED = 'DISPATCHED', 'Dispatched'
    ARRIVED = 'ARRIVED', 'Arrived'
    DOCK_ENTERED = 'DOCK_ENTERED', 'Dock Entered'
    UNLOADING_STARTED = 'UNLOADING_STARTED', 'Unloading Started'
    UNLOADING_COMPLETED = 'UNLOADING_COMPLETED', 'Unloading Completed'
    SHIPMENT_COMPLETED = 'SHIPMENT_COMPLETED', 'Shipment Completed'
    CANCELLED = 'CANCELLED', 'Cancelled'
    STATUS_CHANGED = 'STATUS_CHANGED', 'Status Changed'
    # Phase 3 additions
    GEOFENCE_ENTERED = 'GEOFENCE_ENTERED', 'Geofence Entered'
    GEOFENCE_EXITED = 'GEOFENCE_EXITED', 'Geofence Exited'
    ETA_UPDATED = 'ETA_UPDATED', 'ETA Updated'
    RETURN_LOAD_MATCHED = 'RETURN_LOAD_MATCHED', 'Return Load Matched'
    RETURN_LOAD_ACCEPTED = 'RETURN_LOAD_ACCEPTED', 'Return Load Accepted'
    DELAY_DETECTED = 'DELAY_DETECTED', 'Delay Detected'


class ReservationStatus(models.TextChoices):
    """Status of a dock reservation."""
    ACTIVE = 'ACTIVE', 'Active'
    EXPIRED = 'EXPIRED', 'Expired'
    CANCELLED = 'CANCELLED', 'Cancelled'
    COMPLETED = 'COMPLETED', 'Completed'


class NotificationType(models.TextChoices):
    """Categories of notifications."""
    SHIPMENT = 'SHIPMENT', 'Shipment'
    ASSIGNMENT = 'ASSIGNMENT', 'Assignment'
    DOCK = 'DOCK', 'Dock'
    SYSTEM = 'SYSTEM', 'System'
    ALERT = 'ALERT', 'Alert'
    # Phase 3 additions
    TELEMETRY = 'TELEMETRY', 'Telemetry'
    GEOFENCE = 'GEOFENCE', 'Geofence'
    RETURN_LOAD = 'RETURN_LOAD', 'Return Load'


class AuditAction(models.TextChoices):
    """Actions that are recorded in the audit trail."""
    SHIPMENT_CREATED = 'SHIPMENT_CREATED', 'Shipment Created'
    SHIPMENT_UPDATED = 'SHIPMENT_UPDATED', 'Shipment Updated'
    TRUCK_ASSIGNED = 'TRUCK_ASSIGNED', 'Truck Assigned'
    TRUCK_UNASSIGNED = 'TRUCK_UNASSIGNED', 'Truck Unassigned'
    DRIVER_ASSIGNED = 'DRIVER_ASSIGNED', 'Driver Assigned'
    DRIVER_UNASSIGNED = 'DRIVER_UNASSIGNED', 'Driver Unassigned'
    DOCK_RESERVED = 'DOCK_RESERVED', 'Dock Reserved'
    DOCK_RELEASED = 'DOCK_RELEASED', 'Dock Released'
    DISPATCH_APPROVED = 'DISPATCH_APPROVED', 'Dispatch Approved'
    SHIPMENT_ARRIVED = 'SHIPMENT_ARRIVED', 'Shipment Arrived'
    UNLOADING_STARTED = 'UNLOADING_STARTED', 'Unloading Started'
    SHIPMENT_COMPLETED = 'SHIPMENT_COMPLETED', 'Shipment Completed'
    SHIPMENT_CANCELLED = 'SHIPMENT_CANCELLED', 'Shipment Cancelled'
    # Phase 3 additions
    TELEMETRY_RECEIVED = 'TELEMETRY_RECEIVED', 'Telemetry Received'
    GEOFENCE_TRIGGERED = 'GEOFENCE_TRIGGERED', 'Geofence Triggered'
    RETURN_LOAD_ACCEPTED = 'RETURN_LOAD_ACCEPTED', 'Return Load Accepted'
    DOCK_SWAP_APPROVED = 'DOCK_SWAP_APPROVED', 'Dock Swap Approved'


# ─── Phase 3 Enums ──────────────────────────────────────────────────────────


class ReturnLoadStatus(models.TextChoices):
    """Status of a return-load match."""
    SUGGESTED = 'SUGGESTED', 'Suggested'
    ACCEPTED = 'ACCEPTED', 'Accepted'
    DECLINED = 'DECLINED', 'Declined'
    COMPLETED = 'COMPLETED', 'Completed'


class RecommendationType(models.TextChoices):
    """Types of dock optimization recommendations."""
    DOCK_SWAP = 'DOCK_SWAP', 'Dock Swap'
    DOCK_ASSIGNMENT = 'DOCK_ASSIGNMENT', 'Dock Assignment'
    DELAY_ALERT = 'DELAY_ALERT', 'Delay Alert'


class RecommendationStatus(models.TextChoices):
    """Status of a dock recommendation."""
    PENDING = 'PENDING', 'Pending'
    APPROVED = 'APPROVED', 'Approved'
    REJECTED = 'REJECTED', 'Rejected'


# ─── Phase 7 Enums ──────────────────────────────────────────────────────────


class ParcelStatus(models.TextChoices):
    """Lifecycle status of a parcel in warehouse storage."""
    PENDING = 'PENDING', 'Pending'
    STORED = 'STORED', 'Stored'
    DISPATCHED = 'DISPATCHED', 'Dispatched'


class ParcelPriority(models.TextChoices):
    """Priority level for parcel dispatch."""
    LOW = 'LOW', 'Low'
    MEDIUM = 'MEDIUM', 'Medium'
    HIGH = 'HIGH', 'High'
    CRITICAL = 'CRITICAL', 'Critical'


# ─── Phase 8: Lot & Logistics Enums ─────────────────────────────────────────


class LotStatus(models.TextChoices):
    """Lifecycle status of a Lot."""
    DRAFT = 'DRAFT', 'Draft'
    UNDER_REVIEW = 'UNDER_REVIEW', 'Under Review'
    SHARED = 'SHARED', 'Shared with Logistics'
    ACCEPTED = 'ACCEPTED', 'Accepted Quote'
    SHIPMENT_GENERATED = 'SHIPMENT_GENERATED', 'Shipment Generated'
    COMPLETED = 'COMPLETED', 'Completed'


class QuoteStatus(models.TextChoices):
    """Lifecycle status of a logistics quote."""
    PENDING = 'PENDING', 'Pending'
    ACCEPTED = 'ACCEPTED', 'Accepted'
    REJECTED = 'REJECTED', 'Rejected'
    REVISION_REQUESTED = 'REVISION_REQUESTED', 'Revision Requested'

