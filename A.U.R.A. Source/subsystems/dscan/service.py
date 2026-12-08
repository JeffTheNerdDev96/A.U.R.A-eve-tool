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
Subsystem Service Layer for Directional Scan (D-Scan) Processing.
"""

from typing import override
from core.base_subsystem import BaseSubsystem
from core.events import DScanParsedEvent
from .parser import DScanParser
from .models import DScanAnalysis, DScanSnapshotDiff


class DScanSubsystem(BaseSubsystem):
    """D-Scan subsystem managing directional scan parsing, class aggregation, and threat analysis."""

    def __init__(self):
        super().__init__(name="DScanSubsystem")
        self.parser = DScanParser()
        self.last_analysis: DScanAnalysis | None = None

    @override
    def initialize(self) -> bool:
        self.last_analysis = None
        return True

    @override
    def start(self) -> bool:
        return super().start()

    @override
    def stop(self) -> bool:
        self.last_analysis = None
        return super().stop()

    def parse_dscan(self, dscan_text: str) -> DScanAnalysis:
        """Parses raw D-Scan text and returns structured class breakdowns."""
        analysis = self.parser.parse_dscan(dscan_text)
        self.last_analysis = analysis
        self.event_bus.publish(
            DScanParsedEvent(
                total_ships=analysis.total_ships,
                threat_level=analysis.threat_level,
                summary_text=analysis.summary_text,
                ship_counts=dict(analysis.ship_counts),
            )
        )
        return analysis

    def diff_snapshots(
        self,
        current: DScanAnalysis,
        previous: DScanAnalysis | None = None,
    ) -> DScanSnapshotDiff:
        """Computes incremental vessel arrivals and departures between two D-Scan sweeps."""
        prev = previous if previous is not None else self.last_analysis
        return self.parser.diff_snapshots(current, prev)
