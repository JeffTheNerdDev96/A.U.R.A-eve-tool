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
Full EVE Online Dogma fitting calculations and validation backed exclusively by
official CCP Static Data Export (SDE) data (data/eve_dogma.sqlite).
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

from subsystems.fitting.engine import DogmaFitEngine, parse_module_and_charge
from subsystems.fitting.sde_store import (
    ATTR_CAP_NEED,
    ATTR_CPU,
    ATTR_DURATION,
    ATTR_HI_SLOTS,
    ATTR_LAUNCHER_SLOTS,
    ATTR_LOW_SLOTS,
    ATTR_MAX_GROUP_FITTED,
    ATTR_MED_SLOTS,
    ATTR_POWER,
    ATTR_RIG_SIZE,
    ATTR_RIG_SLOTS,
    ATTR_SPEED,
    ATTR_SUBSYSTEM_SLOTS,
    ATTR_TURRET_SLOTS,
    ATTR_UPGRADE_COST,
    CAT_MODULE,
    CAT_SHIP,
    CAT_SUBSYSTEM,
    get_sde_store,
)


def hull_resources(ship_info: Optional[Dict[str, Any]]) -> Dict[str, float]:
    """Return exact CCP SDE base resources for a ship hull."""
    store = get_sde_store()
    if ship_info:
        name = str(ship_info.get("canonical_name") or ship_info.get("name") or "")
        prof = store.get_ship_base_profile(name) if name else None
        if prof:
            return {
                "cpu": float(prof["cpu"]),
                "powergrid": float(prof["powergrid"]),
                "shield": float(prof["shield_hp"]),
                "armor": float(prof["armor_hp"]),
                "hull": float(prof["hull_hp"]),
                "calibration": float(prof["calibration"]),
            }
        return {
            "cpu": float(ship_info.get("cpu") or 0.0),
            "powergrid": float(ship_info.get("powergrid") or 0.0),
            "shield": float(ship_info.get("shield_hp") or 0.0),
            "armor": float(ship_info.get("armor_hp") or 0.0),
            "hull": float(ship_info.get("hull_hp") or 0.0),
            "calibration": float(ship_info.get("calibration") or 400.0),
        }
    return {"cpu": 0.0, "powergrid": 0.0, "shield": 0.0, "armor": 0.0, "hull": 0.0, "calibration": 0.0}


def module_load(name: str) -> Dict[str, Any]:
    """Return exact CCP SDE base Dogma fitting load for any EVE module, rig, or subsystem."""
    mod_name, chg_name = parse_module_and_charge(name)
    store = get_sde_store()
    t = store.resolve_type(mod_name, category_id=CAT_MODULE) or store.resolve_type(
        mod_name, category_id=CAT_SUBSYSTEM
    )
    if t is None:
        return {
            "name": name,
            "type_id": 0,
            "cpu": 0.0,
            "powergrid": 0.0,
            "calibration": 0.0,
            "cap_need": 0.0,
            "duration": 0.0,
            "is_active": False,
            "slot": "",
            "category": "",
            "charge": chg_name,
        }
    tid = t.type_id
    g = store.get_attr_value
    dur_ms = g(tid, ATTR_DURATION, 0.0) or g(tid, ATTR_SPEED, 0.0)
    return {
        "name": t.name,
        "type_id": tid,
        "cpu": float(g(tid, ATTR_CPU, 0.0)),
        "powergrid": float(g(tid, ATTR_POWER, 0.0)),
        "calibration": float(g(tid, ATTR_UPGRADE_COST, 0.0)),
        "cap_need": float(g(tid, ATTR_CAP_NEED, 0.0)),
        "duration": float(dur_ms / 1000.0),
        "is_active": store.is_active_module(tid),
        "slot": store.get_slot_type(tid) or "",
        "category": store.get_group_name(t.group_id),
        "charge": chg_name,
    }


def compute_fit(
    hull_name: str,
    fitted: Sequence[Any],
    *,
    drones: Sequence[Any] = (),
    implants: Sequence[str] = (),
    boosters: Sequence[str] = (),
    skill_level: int = 5,
    skill_overrides: Optional[Dict[str, int]] = None,
) -> Dict[str, Any]:
    """Run the full CCP SDE Dogma simulation for a ship fit."""
    store = get_sde_store()
    ship_type = store.resolve_type(hull_name, category_id=CAT_SHIP)
    if ship_type is None:
        return {
            "hull_name": hull_name,
            "ship_class": "",
            "error": f"Unknown EVE Online ship hull: '{hull_name}'",
            "cpu_output": 0.0,
            "cpu_used": 0.0,
            "cpu_pct": 0.0,
            "cpu_ok": True,
            "pg_output": 0.0,
            "pg_used": 0.0,
            "pg_pct": 0.0,
            "pg_ok": True,
            "cal_output": 0.0,
            "cal_used": 0.0,
            "cal_ok": True,
            "shield": 0.0,
            "armor": 0.0,
            "hull": 0.0,
            "shield_hp": 0.0,
            "armor_hp": 0.0,
            "hull_hp": 0.0,
            "shield_ehp": 0.0,
            "armor_ehp": 0.0,
            "hull_ehp": 0.0,
            "ehp": 0.0,
            "omni_ehp": 0.0,
            "lowest_ehp": 0.0,
            "shield_resists": {"em": 0.0, "thermal": 0.0, "kinetic": 0.0, "explosive": 0.0},
            "armor_resists": {"em": 0.0, "thermal": 0.0, "kinetic": 0.0, "explosive": 0.0},
            "hull_resists": {"em": 0.0, "thermal": 0.0, "kinetic": 0.0, "explosive": 0.0},
            "turret_dps": 0.0,
            "missile_dps": 0.0,
            "drone_dps": 0.0,
            "total_dps": 0.0,
            "total_volley": 0.0,
            "passive_shield_ehps": 0.0,
            "active_shield_ehps": 0.0,
            "active_armor_ehps": 0.0,
            "total_tank_ehps": 0.0,
            "capacitor": 0.0,
            "cap_recharge": 0.0,
            "cap_sim": {
                "cap_capacity": 0.0,
                "cap_recharge_time": 0.0,
                "peak_recharge_rate": 0.0,
                "continuous_drain": 0.0,
                "cap_injection": 0.0,
                "delta": 0.0,
                "is_stable": True,
                "equilibrium_pct": 100.0,
                "depletion_time_sec": None,
            },
            "cap_stable": True,
            "cap_time_sec": None,
            "mobility": {
                "total_mass": 0.0,
                "total_agility": 0.0,
                "align_time": 0.0,
                "cold_speed": 0.0,
                "max_speed": 0.0,
                "warp_speed": 0.0,
                "signature_radius": 0.0,
            },
            "align_time": 0.0,
            "cold_velocity": 0.0,
            "max_velocity": 0.0,
            "warp_speed": 0.0,
            "signature_radius": 0.0,
            "targeting": {
                "lock_range_km": 0.0,
                "scan_resolution": 0.0,
                "max_locked_targets": 0,
                "sensor_type": "",
                "sensor_strength": 0.0,
            },
            "modules": [],
        }

    engine = DogmaFitEngine(
        ship_type.name,
        fitted,
        drones=drones,
        implants=implants,
        boosters=boosters,
        skill_level=skill_level,
        skill_overrides=skill_overrides,
        store=store,
    )
    return engine.calculate()


def calculate_fit_stats(fit_dict: Dict[str, Any], skill_level: int = 5) -> Dict[str, Any]:
    """Compute complete Dogma statistics from a parsed fit dictionary."""
    ship_name = fit_dict.get("ship_name") or fit_dict.get("hull_name", "")
    all_modules = (
        list(fit_dict.get("high_slots_raw") or fit_dict.get("high_slots", []))
        + list(fit_dict.get("mid_slots_raw") or fit_dict.get("mid_slots", []))
        + list(fit_dict.get("low_slots_raw") or fit_dict.get("low_slots", []))
        + list(fit_dict.get("rig_slots", []))
        + list(fit_dict.get("subsystems", []))
    )
    drones = list(fit_dict.get("drones", []))
    implants = list(fit_dict.get("implants", []))
    boosters = list(fit_dict.get("boosters", []))

    res = compute_fit(
        ship_name,
        all_modules,
        drones=drones,
        implants=implants,
        boosters=boosters,
        skill_level=skill_level,
    )
    ehp = res.get("ehp", 0.0)
    return {
        "ehp": ehp,
        "omni_ehp": res.get("omni_ehp", ehp),
        "lowest_ehp": res.get("lowest_ehp", ehp),
        "total_dps": res.get("total_dps", 0.0),
        "total_volley": res.get("total_volley", 0.0),
        "turret_dps": res.get("turret_dps", 0.0),
        "missile_dps": res.get("missile_dps", 0.0),
        "drone_dps": res.get("drone_dps", 0.0),
        "total_tank_ehps": res.get("total_tank_ehps", 0.0),
        "cap_stable": res.get("cap_stable", True),
        "cap_time_sec": res.get("cap_time_sec", None),
        "cpu_pct": res.get("cpu_pct", 0.0),
        "pg_pct": res.get("pg_pct", 0.0),
        "shield_resists": res.get("shield_resists", {}),
        "armor_resists": res.get("armor_resists", {}),
        "hull_resists": res.get("hull_resists", {}),
        "mobility": res.get("mobility", {}),
        "targeting": res.get("targeting", {}),
        "align_time": res.get("align_time", 0.0),
        "max_velocity": res.get("max_velocity", 0.0),
        "warp_speed": res.get("warp_speed", 0.0),
        "signature_radius": res.get("signature_radius", 0.0),
        "compute_fit": res,
    }


def is_turret_module(name: str) -> bool:
    """Return True if the module consumes a turret hardpoint (exact CCP SDE effect 42)."""
    if not name:
        return False
    mod_name, _ = parse_module_and_charge(name)
    store = get_sde_store()
    t = store.resolve_type(mod_name, category_id=CAT_MODULE)
    return store.is_turret(t.type_id) if t else False


def is_launcher_module(name: str) -> bool:
    """Return True if the module consumes a launcher hardpoint (exact CCP SDE effect 40)."""
    if not name:
        return False
    mod_name, _ = parse_module_and_charge(name)
    store = get_sde_store()
    t = store.resolve_type(mod_name, category_id=CAT_MODULE)
    return store.is_launcher(t.type_id) if t else False


def get_single_fit_group(name: str) -> Optional[str]:
    """Return the group name if the module has maxGroupFitted == 1 in CCP SDE."""
    if not name:
        return None
    mod_name, _ = parse_module_and_charge(name)
    store = get_sde_store()
    t = store.resolve_type(mod_name, category_id=CAT_MODULE)
    if t is None:
        return None
    max_fitted = store.get_attr_value(t.type_id, ATTR_MAX_GROUP_FITTED, 0.0)
    if max_fitted == 1.0:
        return store.get_group_name(t.group_id)
    return None


def module_rack(name: str) -> Optional[str]:
    """Return 'high', 'mid', 'low', 'rig', 'sub', or None from exact CCP SDE slot effects."""
    if not name:
        return None
    mod_name, _ = parse_module_and_charge(name)
    store = get_sde_store()
    t = store.resolve_type(mod_name, category_id=CAT_MODULE) or store.resolve_type(
        mod_name, category_id=CAT_SUBSYSTEM
    )
    return store.get_slot_type(t.type_id) if t else None


_RACK_LIMITS = (
    ("high", ATTR_HI_SLOTS, "High"),
    ("mid", ATTR_MED_SLOTS, "Mid"),
    ("low", ATTR_LOW_SLOTS, "Low"),
    ("rig", ATTR_RIG_SLOTS, "Rig"),
    ("sub", ATTR_SUBSYSTEM_SLOTS, "Subsystem"),
)

_RIG_SIZE_LABELS = {1: "Small", 2: "Medium", 3: "Large", 4: "Capital"}


def validate_module_fit(hull_name: str, current_fitted: Sequence[Any], new_mod: str) -> Tuple[bool, str]:
    """
    Validate whether new_mod can legally be fitted to hull_name given current_fitted
    using exact CCP SDE hardpoint, slot, rig size, and maxGroupFitted rules.
    """
    if not new_mod:
        return True, ""

    store = get_sde_store()
    ship_type = store.resolve_type(hull_name, category_id=CAT_SHIP)
    if ship_type is None:
        return True, ""

    mod_name, _ = parse_module_and_charge(new_mod)
    mod_type = store.resolve_type(mod_name, category_id=CAT_MODULE) or store.resolve_type(
        mod_name, category_id=CAT_SUBSYSTEM
    )
    if mod_type is None:
        return False, f"'{mod_name}' is not a recognized EVE Online module, rig, or subsystem."

    # Normalize current fitted module names
    fitted_names: List[str] = []
    for item in current_fitted:
        if not item:
            continue
        if isinstance(item, dict):
            fitted_names.append(str(item.get("name", "")))
        else:
            fitted_names.append(str(item))

    # For T3Cs with subsystems fitted, evaluate dynamic slot/hardpoint limits through DogmaFitEngine
    has_subs = any(module_rack(m) == "sub" for m in fitted_names)
    if has_subs or store.get_attr_value(ship_type.type_id, ATTR_SUBSYSTEM_SLOTS, 0.0) > 0:
        eng = DogmaFitEngine(ship_type.name, fitted_names, skill_level=5, store=store)
        ship_ent = eng.ship
        get_ship_limit = lambda aid: int(round(ship_ent.get_attr(aid)))
    else:
        get_ship_limit = lambda aid: int(round(store.get_attr_value(ship_type.type_id, aid, 0.0)))

    # 1. Turret hardpoints check
    if store.is_turret(mod_type.type_id):
        max_turrets = get_ship_limit(ATTR_TURRET_SLOTS)
        current_turrets = sum(1 for m in fitted_names if is_turret_module(m))
        if current_turrets >= max_turrets:
            return False, f"Turret hardpoint limit reached ({current_turrets}/{max_turrets} occupied)."

    # 2. Launcher hardpoints check
    if store.is_launcher(mod_type.type_id):
        max_launchers = get_ship_limit(ATTR_LAUNCHER_SLOTS)
        current_launchers = sum(1 for m in fitted_names if is_launcher_module(m))
        if current_launchers >= max_launchers:
            return False, f"Launcher hardpoint limit reached ({current_launchers}/{max_launchers} occupied)."

    # 3. Rack slot capacity check
    rack = store.get_slot_type(mod_type.type_id)
    if rack:
        for rack_key, attr_id, label in _RACK_LIMITS:
            if rack == rack_key:
                limit = get_ship_limit(attr_id)
                used = sum(1 for m in fitted_names if module_rack(m) == rack_key)
                if used >= limit:
                    return False, f"{label} slot limit reached ({used}/{limit} occupied)."
                break

    # 4. Rig size compatibility check
    if rack == "rig":
        ship_rig_size = int(round(store.get_attr_value(ship_type.type_id, ATTR_RIG_SIZE, 0.0)))
        mod_rig_size = int(round(store.get_attr_value(mod_type.type_id, ATTR_RIG_SIZE, 0.0)))
        if ship_rig_size > 0 and mod_rig_size > 0 and ship_rig_size != mod_rig_size:
            s_lbl = _RIG_SIZE_LABELS.get(ship_rig_size, str(ship_rig_size))
            m_lbl = _RIG_SIZE_LABELS.get(mod_rig_size, str(mod_rig_size))
            return False, f"Rig size mismatch: {ship_type.name} requires {s_lbl} rigs (selected rig is {m_lbl})."

    # 5. Exact maxGroupFitted check from CCP SDE
    max_group = int(round(store.get_attr_value(mod_type.type_id, ATTR_MAX_GROUP_FITTED, 0.0)))
    if max_group > 0:
        same_group = 0
        for m in fitted_names:
            mn, _ = parse_module_and_charge(m)
            mt = store.resolve_type(mn, category_id=CAT_MODULE) or store.resolve_type(mn, category_id=CAT_SUBSYSTEM)
            if mt is not None and mt.group_id == mod_type.group_id:
                same_group += 1
        if same_group >= max_group:
            grp_name = store.get_group_name(mod_type.group_id)
            return False, f"Only {max_group} {grp_name} module(s) allowed per ship."

    return True, ""
