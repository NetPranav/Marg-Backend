"""
WebSocket consumer for real-time dashboard updates.

Channel groups:
- factory_{organization_id}  → Factory managers
- warehouse_{warehouse_id}   → Warehouse managers
- driver_{driver_id}          → Individual drivers
"""
import json
from channels.generic.websocket import AsyncJsonWebSocketConsumer
from channels.db import database_sync_to_async
from common.enums import UserRole


class DashboardConsumer(AsyncJsonWebSocketConsumer):
    """
    General-purpose dashboard consumer.
    Clients connect and are automatically subscribed to the appropriate
    channel group based on their role and organization.
    """

    async def connect(self):
        self.user = self.scope.get('user')
        self.groups_joined = []

        if not self.user or self.user.is_anonymous:
            await self.close(code=4001)
            return

        # Determine which groups to join based on role
        role = await self._get_user_role()

        if role == UserRole.FACTORY_MANAGER:
            org_id = await self._get_org_id()
            if org_id:
                group = f'factory_{org_id}'
                await self.channel_layer.group_add(group, self.channel_name)
                self.groups_joined.append(group)

        elif role == UserRole.WAREHOUSE_MANAGER:
            org_id = await self._get_org_id()
            if org_id:
                group = f'warehouse_org_{org_id}'
                await self.channel_layer.group_add(group, self.channel_name)
                self.groups_joined.append(group)

        elif role == UserRole.DRIVER:
            driver_id = await self._get_driver_id()
            if driver_id:
                group = f'driver_{driver_id}'
                await self.channel_layer.group_add(group, self.channel_name)
                self.groups_joined.append(group)

        elif role == UserRole.SUPER_ADMIN:
            # Super admin receives all updates
            await self.channel_layer.group_add('admin_global', self.channel_name)
            self.groups_joined.append('admin_global')

        await self.accept()
        await self.send_json({
            'type': 'connection_established',
            'groups': self.groups_joined,
        })

    async def disconnect(self, close_code):
        for group in self.groups_joined:
            await self.channel_layer.group_discard(group, self.channel_name)

    async def receive_json(self, content, **kwargs):
        """Handle incoming messages from clients (e.g., ping)."""
        msg_type = content.get('type', '')
        if msg_type == 'ping':
            await self.send_json({'type': 'pong'})

    # ─── Event handlers (called when messages arrive on group channels) ──

    async def shipment_update(self, event):
        """Broadcast shipment status changes."""
        await self.send_json(event)

    async def telemetry_update(self, event):
        """Broadcast truck location updates."""
        await self.send_json(event)

    async def dock_recommendation(self, event):
        """Broadcast dock optimization recommendations."""
        await self.send_json(event)

    async def return_load_update(self, event):
        """Broadcast return-load match notifications."""
        await self.send_json(event)

    async def eta_update(self, event):
        """Broadcast ETA prediction updates."""
        await self.send_json(event)

    async def notification_push(self, event):
        """Push a real-time notification."""
        await self.send_json(event)

    # ─── Helper methods ──────────────────────────────────────────────────

    @database_sync_to_async
    def _get_user_role(self):
        return self.user.role

    @database_sync_to_async
    def _get_org_id(self):
        return self.user.organization_id

    @database_sync_to_async
    def _get_driver_id(self):
        profile = getattr(self.user, 'driver_profile', None)
        return profile.id if profile else None
