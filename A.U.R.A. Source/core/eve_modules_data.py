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
Canonical EVE Online Dogma Module Database for A.U.R.A.
Populated directly from the official CCP Static Data Export (data/eve_dogma.sqlite)
covering all 4,000+ published modules, rigs, and subsystems with exact CCP Dogma
attributes and zero estimated values.
"""
from typing import Dict, Any

_SLOT_DISPLAY = {
    "high": "High",
    "mid": "Mid",
    "low": "Low",
    "rig": "Rig",
    "sub": "Subsystem",
}


def _load_canonical_modules() -> Dict[str, Dict[str, Any]]:
    from core.sde_store import (
        ATTR_CAP_NEED,
        ATTR_CPU,
        ATTR_DURATION,
        ATTR_POWER,
        ATTR_SPEED,
        ATTR_UPGRADE_COST,
        get_sde_store,
    )

    store = get_sde_store()
    g = store.get_attr_value
    modules: Dict[str, Dict[str, Any]] = {}
    for mt in store.list_fittable_modules():
        tid = mt.type_id
        slot_key = store.get_slot_type(tid)
        if not slot_key:
            continue
        dur_ms = g(tid, ATTR_DURATION, 0.0) or g(tid, ATTR_SPEED, 0.0)
        modules[mt.name] = {
            "name": mt.name,
            "type_id": tid,
            "slot": _SLOT_DISPLAY.get(slot_key, "High"),
            "category": store.get_group_name(mt.group_id),
            "cpu": float(g(tid, ATTR_CPU, 0.0)),
            "powergrid": float(g(tid, ATTR_POWER, 0.0)),
            "calibration": float(g(tid, ATTR_UPGRADE_COST, 0.0)),
            "cap_need": float(g(tid, ATTR_CAP_NEED, 0.0)),
            "duration": float(dur_ms / 1000.0),
            "is_active": store.is_active_module(tid),
            "description": mt.description,
        }
    return modules


CANONICAL_MODULES: Dict[str, Dict[str, Any]] = _load_canonical_modules()
