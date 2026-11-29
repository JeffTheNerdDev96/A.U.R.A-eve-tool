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
A.U.R.A. XMPP Chat Subsystem Models & Data Contracts.
Provides strongly-typed data structures for New Eden alliance XMPP communication.
"""

from dataclasses import dataclass, field
from enum import StrEnum
import time
import uuid


class XMPPConnectionState(StrEnum):
    """Lifecycle states of the XMPP client session."""
    DISCONNECTED = "Disconnected"
    CONNECTING = "Connecting"
    AUTHENTICATING = "Authenticating"
    CONNECTED = "Connected"
    DISCONNECTING = "Disconnecting"
    ERROR = "Error"


class XMPPMessageType(StrEnum):
    """Categorization of received XMPP messages."""
    DIRECT = "Direct Message"
    GROUPCHAT = "Groupchat (MUC)"
    BROADCAST = "Alliance Broadcast"
    SYSTEM = "System Notice"


class XMPPBroadcastPriority(StrEnum):
    """Urgency level of alliance tactical pings."""
    INFO = "Info"
    FLEET_FORMUP = "Fleet Formup"
    STRATOP = "Strategic Operation (StratOp)"
    CTA = "Call to Arms (CTA)"
    STAND_DOWN = "Stand Down"


@dataclass(slots=True)
class XMPPAccountConfig:
    """
    In-memory account parameters for XMPP session authentication.
    OPERATIONAL SECURITY: This object is NEVER persisted to disk, registry, or config files.
    """
    jid: str = ""                         # e.g. "pilot@goonfleet.com" or "user@xmpp.pandemic-horde.org"
    password: str = ""                     # In-memory plain string, wiped on session termination
    host_override: str = ""                # Explicit server IP/hostname if SRV lookup is unavailable
    port: int = 5222                       # Default 5222 (STARTTLS) or 5223 (Direct TLS)
    use_tls: bool = True                   # Enforce TLS encryption
    direct_tls: bool | None = None      # None = auto (True only on port 5223); explicit bool overrides
    allow_self_signed_tls: bool = False    # Allow internal alliance / self-signed certificates
    nickname: str = ""                     # Custom MUC nickname or fallback to JID node
    resource: str = "AURA-Client"          # XMPP resource identifier
    auto_reconnect: bool = True            # Silently re-establish connection on transient drop
    auto_join_rooms: list[str] = field(default_factory=list)  # Default MUC rooms (e.g. broadcasts)

    @property
    def domain(self) -> str:
        if "@" in self.jid:
            return self.jid.split("@", 1)[1].split("/", 1)[0]
        return ""

    @property
    def username(self) -> str:
        if "@" in self.jid:
            return self.jid.split("@", 1)[0]
        return self.jid


@dataclass(slots=True)
class XMPPBroadcastPing:
    """Parsed New Eden fleet ping extracted from broadcast bot messages."""
    staging_system: str = ""
    doctrine_ships: list[str] = field(default_factory=list)
    fc_name: str = ""
    formup_timer: str = ""
    pap_link: str = ""
    mumble_channel: str = ""
    priority: XMPPBroadcastPriority = XMPPBroadcastPriority.INFO
    raw_body: str = ""
    target_system: str = ""

    def __post_init__(self):
        if not self.staging_system and self.target_system:
            self.staging_system = self.target_system
        elif not self.target_system and self.staging_system:
            self.target_system = self.staging_system


@dataclass(slots=True)
class XMPPMessage:
    """Represents an incoming or outgoing XMPP message."""
    msg_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    sender_jid: str = ""
    sender_nick: str = ""
    recipient_jid: str = ""                # Target JID for direct 1-on-1 messages
    room_jid: str = ""                    # Blank for direct 1-on-1 messages, room JID for groupchat
    body: str = ""
    msg_type: XMPPMessageType = XMPPMessageType.DIRECT
    is_broadcast: bool = False
    priority: XMPPBroadcastPriority = XMPPBroadcastPriority.INFO
    broadcast_ping: XMPPBroadcastPing | None = None
    timestamp: float = field(default_factory=time.time)


@dataclass(slots=True)
class XMPPMUCChannel:
    """Represents a Multi-User Chat room or broadcast channel."""
    room_jid: str = ""                    # e.g. "broadcasts@conference.goonfleet.com"
    name: str = ""                        # Friendly display name
    topic: str = ""
    auto_join: bool = True
    is_broadcast_channel: bool = False
    is_bookmarked: bool = False
    is_directory_room: bool = False
    unread_count: int = 0
    members: list[str] = field(default_factory=list)


@dataclass(slots=True)
class XMPPRosterContact:
    """Represents a contact pilot on the XMPP roster."""
    jid: str = ""
    name: str = ""
    group: str = "Pilots"                 # e.g. "Allies", "Corporation", "Fleet", "Pilots"
    subscription: str = "both"
    presence_show: str = "available"      # available, chat, away, dnd, xa, offline
    presence_status: str = ""
    is_direct_chat: bool = False
    unread_count: int = 0
