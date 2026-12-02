# -*- coding: utf-8 -*-
# ==============================================================================
# Adaptive Underworld Recon Array (A.U.R.A.)
# Copyright (C) 2026 JeffTheNerdDev96
#
# SPDX-License-Identifier: AGPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 JeffTheNerdDev96
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
# ==============================================================================
"""
A.U.R.A. Wormhole Mapping Subsystem Service Layer.
Owns the Anoikis chain graph, signature tracker, and EventBus wormhole events.
"""

from typing import Any, override
import uuid
import time
from core.base_subsystem import BaseSubsystem
from core.events import (
    WormholeSystemAddedEvent,
    WormholeConnectionUpdatedEvent,
    CosmicSignatureUpdatedEvent,
    WormholeChainUpdatedEvent,
)
from .models import (
    WormholeNode,
    WormholeConnection,
    WormholeChain,
    CosmicSignature,
    WormholeClass,
    MassState,
    LifetimeState,
)


class WormholeSubsystem(BaseSubsystem):
    """
    Subsystem Service Layer for Wormhole Chain Mapping & Signature Tracking.
    Encapsulates chain graph topology, state tracking, and cross-subsystem event dispatch.
    """

    def __init__(self):
        super().__init__(name="WormholeSubsystem")
        self.active_chain: WormholeChain | None = None

    @override
    def initialize(self) -> bool:
        """Seed an empty chain so systems can be linked before any signature scan."""
        self.active_chain = WormholeChain(
            chain_id=str(uuid.uuid4()),
            home_system="",
        )
        return True

    @override
    def start(self) -> bool:
        """Marks the wormhole subsystem as running."""
        return super().start()

    @override
    def stop(self) -> bool:
        """Clears the active chain and stops the subsystem."""
        self.active_chain = None
        return super().stop()

    def set_home_system(self, system_name: str, system_class: WormholeClass = WormholeClass.UNKNOWN) -> WormholeNode:
        """Sets the root/home solar system of the current wormhole chain."""
        if self.active_chain is None:
            self.initialize()

        node = self.active_chain.nodes.get(system_name)
        if node is None:
            node = WormholeNode(
                system_name=system_name,
                system_class=system_class,
                custom_name="Home",
                x=0.0,
                y=0.0,
            )
            self.active_chain.nodes[system_name] = node
        else:
            # Keep scanned signatures and links when an existing system becomes (or stays) home.
            node.system_class = system_class
            node.custom_name = "Home"
        self.active_chain.home_system = system_name
        self.active_chain.updated_at = time.time()

        self.event_bus.publish(
            WormholeSystemAddedEvent(
                chain_id=self.active_chain.chain_id,
                system_name=system_name,
                system_class=system_class.value,
                is_home=True,
            )
        )
        self._emit_chain_updated()
        return node

    def add_system(
        self,
        system_name: str,
        parent_system: str | None = None,
        wormhole_type: str = "",
        system_class: WormholeClass = WormholeClass.UNKNOWN,
        mass_state: MassState = MassState.FRESH,
        lifetime_state: LifetimeState = LifetimeState.STABLE,
        lifetime_duration_hours: float | None = 24.0,
    ) -> WormholeNode | None:
        """Adds a discovered wormhole system and optional connection link with expiration timer."""
        if self.active_chain is None:
            self.initialize()

        if system_name in self.active_chain.nodes:
            return self.active_chain.nodes[system_name]

        node = WormholeNode(
            system_name=system_name,
            system_class=system_class,
        )
        self.active_chain.nodes[system_name] = node

        if parent_system and parent_system in self.active_chain.nodes:
            now = time.time()
            expires_at = (now + lifetime_duration_hours * 3600.0) if lifetime_duration_hours and lifetime_duration_hours > 0 else None
            conn = WormholeConnection(
                connection_id=str(uuid.uuid4()),
                source_system=parent_system,
                target_system=system_name,
                wormhole_type=wormhole_type,
                mass_state=mass_state,
                lifetime_state=lifetime_state,
                created_at=now,
                expires_at=expires_at,
            )
            self.active_chain.connections.append(conn)

            self.event_bus.publish(
                WormholeConnectionUpdatedEvent(
                    chain_id=self.active_chain.chain_id,
                    connection_id=conn.connection_id,
                    source_system=parent_system,
                    target_system=system_name,
                    wormhole_type=wormhole_type,
                    mass_state=conn.mass_state.value,
                    lifetime_state=conn.lifetime_state.value,
                )
            )

        self.active_chain.updated_at = time.time()
        self.event_bus.publish(
            WormholeSystemAddedEvent(
                chain_id=self.active_chain.chain_id,
                system_name=system_name,
                system_class=system_class.value,
                parent_system=parent_system or "",
            )
        )
        self._emit_chain_updated()
        return node

    def _cleanup_orphans(self) -> None:
        """Removes connections without valid endpoints, and cascades removal of orphaned nodes."""
        if not self.active_chain:
            return
        home = self.active_chain.home_system
        if home and home in self.active_chain.nodes:
            # Determine all systems reachable from home system; wormholes can be jumped both ways.
            reachable = {home}
            changed = True
            while changed:
                changed = False
                for c in self.active_chain.connections:
                    for a, b in ((c.source_system, c.target_system), (c.target_system, c.source_system)):
                        if a in reachable and b not in reachable and b in self.active_chain.nodes:
                            reachable.add(b)
                            changed = True

            # Prune unreachable nodes (cascading orphan removal)
            for node_name in list(self.active_chain.nodes.keys()):
                if node_name not in reachable:
                    del self.active_chain.nodes[node_name]

            # Purge connections referencing pruned nodes
            self.active_chain.connections = [
                c for c in self.active_chain.connections
                if c.source_system in reachable and c.target_system in reachable
            ]
        else:
            # No home system: drop connections with missing endpoints
            valid_nodes = set(self.active_chain.nodes.keys())
            self.active_chain.connections = [
                c for c in self.active_chain.connections
                if c.source_system in valid_nodes and c.target_system in valid_nodes
            ]

    def remove_connection(self, source_system: str, target_system: str) -> bool:
        """Removes an active connection link between two systems and cleans up orphaned subtrees."""
        if not self.active_chain:
            return False
        before = len(self.active_chain.connections)
        self.active_chain.connections = [
            c for c in self.active_chain.connections
            if not (c.source_system == source_system and c.target_system == target_system)
        ]
        if len(self.active_chain.connections) < before:
            self._cleanup_orphans()
            self.active_chain.updated_at = time.time()
            self._emit_chain_updated()
            return True
        return False

    def remove_system(self, system_name: str) -> bool:
        """Removes a solar system and cascades removal of orphaned downstream connections."""
        if not self.active_chain or system_name not in self.active_chain.nodes:
            return False
        if system_name == self.active_chain.home_system:
            self.initialize()
            self._emit_chain_updated()
            return True

        del self.active_chain.nodes[system_name]
        self.active_chain.connections = [
            c for c in self.active_chain.connections
            if c.source_system != system_name and c.target_system != system_name
        ]
        self._cleanup_orphans()
        self.active_chain.updated_at = time.time()
        self._emit_chain_updated()
        return True

    def update_connection_timers(self) -> tuple[list[str], list[str]]:
        """
        Updates lifetime states based on expires_at countdown.
        Returns (eol_connection_ids, expired_connection_ids).
        """
        if not self.active_chain:
            return [], []
        now = time.time()
        eol_ids: list[str] = []
        expired_ids: list[str] = []

        for conn in self.active_chain.connections:
            if conn.expires_at is None:
                continue
            rem = conn.expires_at - now
            if rem <= 0:
                conn.lifetime_state = LifetimeState.CRITICAL
                expired_ids.append(conn.connection_id)
            elif rem <= 4 * 3600:
                conn.lifetime_state = LifetimeState.END_OF_LIFE
                eol_ids.append(conn.connection_id)
            else:
                conn.lifetime_state = LifetimeState.STABLE

        if eol_ids or expired_ids:
            self._emit_chain_updated()
        return eol_ids, expired_ids

    def clear_expired_connections(self) -> int:
        """Removes all connections that have exceeded their lifetime timer and cascades orphan cleanup."""
        if not self.active_chain:
            return 0
        now = time.time()
        expired = [c for c in self.active_chain.connections if c.expires_at and c.expires_at <= now]
        if not expired:
            return 0
        self.active_chain.connections = [
            c for c in self.active_chain.connections
            if not (c.expires_at and c.expires_at <= now)
        ]
        self._cleanup_orphans()
        self.active_chain.updated_at = now
        self._emit_chain_updated()
        return len(expired)

    def add_or_update_signature(
        self,
        system_name: str,
        sig_id: str,
        signature: CosmicSignature,
    ) -> bool:
        """Adds or updates a cosmic signature in a specific solar system."""
        if not self.active_chain or system_name not in self.active_chain.nodes:
            return False

        node = self.active_chain.nodes[system_name]
        node.signatures[sig_id] = signature
        self.active_chain.updated_at = time.time()

        self.event_bus.publish(
            CosmicSignatureUpdatedEvent(
                chain_id=self.active_chain.chain_id,
                system_name=system_name,
                sig_id=sig_id,
                sig_group=signature.group.value,
                sig_name=signature.name,
                signal_strength=signature.signal_strength,
            )
        )
        self._emit_chain_updated()
        return True

    def _emit_chain_updated(self) -> None:
        if not self.active_chain:
            return
        self.event_bus.publish(
            WormholeChainUpdatedEvent(
                chain_id=self.active_chain.chain_id,
                home_system=self.active_chain.home_system,
                total_nodes=len(self.active_chain.nodes),
                total_connections=len(self.active_chain.connections),
            )
        )

    def get_chain_summary(self) -> dict[str, Any]:
        """Returns diagnostic/state summary of the current chain."""
        if not self.active_chain:
            return {"status": "inactive", "nodes": 0, "connections": 0}

        return {
            "chain_id": self.active_chain.chain_id,
            "home_system": self.active_chain.home_system,
            "nodes_count": len(self.active_chain.nodes),
            "connections_count": len(self.active_chain.connections),
            "updated_at": self.active_chain.updated_at,
        }

    @staticmethod
    def lookup_system_details(system_name: str) -> dict[str, Any]:
        """Looks up wormhole class, static exits, and environmental weather."""
        from core.eve_wormhole_data import lookup_wormhole_system, get_weather_effects
        data = lookup_wormhole_system(system_name)
        if not data:
            return {"class": 0, "statics": [], "weather": None, "effects": {}}
        wh_class = data.get("class", 0)
        weather = data.get("weather")
        effects = get_weather_effects(weather, wh_class) if weather else {}
        return {
            "class": wh_class,
            "statics": data.get("statics", []),
            "weather": weather,
            "effects": effects,
        }

    @staticmethod
    def lookup_statics(system_name: str) -> list[str]:
        """Returns static wormhole exit codes for a given J-system."""
        details = WormholeSubsystem.lookup_system_details(system_name)
        return details.get("statics", [])

    @staticmethod
    def lookup_weather(system_name: str) -> tuple[str | None, int, dict[str, float]]:
        """Returns (weather_name, wh_class, effects_multiplier_dict)."""
        details = WormholeSubsystem.lookup_system_details(system_name)
        return details.get("weather"), details.get("class", 0), details.get("effects", {})

    @staticmethod
    def lookup_wormhole_type(code: str) -> dict[str, Any] | None:
        """Returns canonical properties (dest, max mass, jump mass, lifetime) for a wormhole type."""
        from core.eve_wormhole_data import WORMHOLE_TYPES
        return WORMHOLE_TYPES.get(code.strip().upper())

