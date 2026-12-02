# -*- coding: utf-8 -*-
# ==============================================================================
# Adaptive Underworld Recon Array (A.U.R.A.)
# Copyright (C) 2026 JeffTheNerdDev96
#
# SPDX-License-Identifier: AGPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 JeffTheNerdDev96
# ==============================================================================
"""
Thread-safe, fast read-only loader for the official CCP EVE Online Dogma SDE
SQLite database (A.U.R.A. Source/data/eve_dogma.sqlite).

Provides O(1) lookups for all published EVE Online ships, modules, rigs,
subsystems, charges/ammo, drones, implants, boosters, fighters, and skills,
along with their exact Dogma attributes and modifier graphs.
"""
from __future__ import annotations

import json
import os
import re
import sqlite3
import threading
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from core.paths import get_app_root

# EVE Online Category IDs
CAT_SHIP = 6
CAT_MODULE = 7
CAT_CHARGE = 8
CAT_SKILL = 16
CAT_DRONE = 18
CAT_IMPLANT = 20
CAT_SUBSYSTEM = 32
CAT_FIGHTER = 87

# Core Slot / Hardpoint Effect IDs
EFF_LO_POWER = 11
EFF_HI_POWER = 12
EFF_MED_POWER = 13
EFF_ONLINE = 16
EFF_LAUNCHER_FITTED = 40
EFF_TURRET_FITTED = 42
EFF_RIG_SLOT = 2663
EFF_SUBSYSTEM = 3772

# Core Dogma Attribute IDs
ATTR_MASS = 4
ATTR_CAP_NEED = 6
ATTR_HP = 9
ATTR_POWER_OUTPUT = 11
ATTR_LOW_SLOTS = 12
ATTR_MED_SLOTS = 13
ATTR_HI_SLOTS = 14
ATTR_SPEED_FACTOR = 20
ATTR_POWER = 30
ATTR_MAX_VELOCITY = 37
ATTR_CPU_OUTPUT = 48
ATTR_CPU = 50
ATTR_SPEED = 51
ATTR_MAX_RANGE = 54
ATTR_RECHARGE_RATE = 55
ATTR_DAMAGE_MULT = 64
ATTR_SHIELD_BONUS = 68
ATTR_AGILITY = 70
ATTR_DURATION = 73
ATTR_MAX_TARGET_RANGE = 76
ATTR_ARMOR_DAMAGE_AMOUNT = 84
ATTR_TURRET_SLOTS = 102
ATTR_LAUNCHER_SLOTS = 101
ATTR_EM_DMG = 114
ATTR_EXP_DMG = 116
ATTR_KIN_DMG = 117
ATTR_THM_DMG = 118
ATTR_CHARGE_SIZE = 128
ATTR_FALLOFF = 158
ATTR_TRACKING_SPEED = 160
ATTR_REQUIRED_SKILL_1 = 182
ATTR_REQUIRED_SKILL_2 = 183
ATTR_REQUIRED_SKILL_3 = 184
ATTR_REQUIRED_SKILL_4 = 1285
ATTR_REQUIRED_SKILL_5 = 1289
ATTR_REQUIRED_SKILL_6 = 1290
ATTR_MAX_LOCKED_TARGETS = 192
ATTR_SCAN_RADAR = 208
ATTR_SCAN_LADAR = 209
ATTR_SCAN_MAGNETOMETRIC = 210
ATTR_SCAN_GRAVIMETRIC = 211
ATTR_SHIELD_CAPACITY = 263
ATTR_ARMOR_HP = 265
ATTR_ARMOR_EM_RES = 267
ATTR_ARMOR_EXP_RES = 268
ATTR_ARMOR_KIN_RES = 269
ATTR_ARMOR_THM_RES = 270
ATTR_SHIELD_EM_RES = 271
ATTR_SHIELD_EXP_RES = 272
ATTR_SHIELD_KIN_RES = 273
ATTR_SHIELD_THM_RES = 274
ATTR_SKILL_LEVEL = 280
ATTR_DRONE_CAPACITY = 283
ATTR_EXPLOSION_DELAY = 281
ATTR_SHIELD_RECHARGE_RATE = 479
ATTR_CAP_CAPACITY = 482
ATTR_SIG_RADIUS = 552
ATTR_SCAN_RESOLUTION = 564
ATTR_SPEED_BOOST_FACTOR = 567
ATTR_WARP_SPEED_MULT = 600
ATTR_CHARGE_GROUP_1 = 604
ATTR_CHARGE_GROUP_2 = 605
ATTR_CHARGE_GROUP_3 = 606
ATTR_CHARGE_GROUP_4 = 609
ATTR_CHARGE_GROUP_5 = 610
ATTR_BASE_WARP_SPEED = 1281
ATTR_RIG_SLOTS = 1137
ATTR_UPGRADE_CAPACITY = 1132
ATTR_UPGRADE_COST = 1153
ATTR_RIG_SIZE = 1547
ATTR_MAX_GROUP_FITTED = 1544
ATTR_MAX_GROUP_ONLINE = 978
ATTR_MAX_GROUP_ACTIVE = 763
ATTR_DRONE_BANDWIDTH = 1271
ATTR_DRONE_BANDWIDTH_USED = 1272
ATTR_HULL_EM_RES = 113
ATTR_HULL_EXP_RES = 111
ATTR_HULL_KIN_RES = 109
ATTR_HULL_THM_RES = 110
ATTR_SUBSYSTEM_SLOTS = 1367
ATTR_DMG_MULT_BONUS_MAX = 2734

REQUIRED_SKILL_ATTRS = (
    ATTR_REQUIRED_SKILL_1,
    ATTR_REQUIRED_SKILL_2,
    ATTR_REQUIRED_SKILL_3,
    ATTR_REQUIRED_SKILL_4,
    ATTR_REQUIRED_SKILL_5,
    ATTR_REQUIRED_SKILL_6,
)

CHARGE_GROUP_ATTRS = (
    ATTR_CHARGE_GROUP_1,
    ATTR_CHARGE_GROUP_2,
    ATTR_CHARGE_GROUP_3,
    ATTR_CHARGE_GROUP_4,
    ATTR_CHARGE_GROUP_5,
)

_RE_ALNUM = re.compile(r"[^a-z0-9]+")


@dataclass(frozen=True, slots=True)
class DogmaAttributeDef:
    attr_id: int
    name: str
    default_value: float
    high_is_good: bool
    stackable: bool  # True = freely stackable (no penalty), False = stacking penalized
    unit_id: int


@dataclass(frozen=True, slots=True)
class DogmaEffectDef:
    effect_id: int
    name: str
    effect_category: int
    duration_attr_id: Optional[int]
    discharge_attr_id: Optional[int]
    range_attr_id: Optional[int]
    falloff_attr_id: Optional[int]
    tracking_attr_id: Optional[int]
    is_offensive: bool
    is_assistance: bool
    modifiers: Tuple[Dict[str, Any], ...]


@dataclass(frozen=True, slots=True)
class EveType:
    type_id: int
    name: str
    group_id: int
    category_id: int
    mass: float
    volume: float
    capacity: float
    race_id: int
    market_group_id: int
    meta_group_id: int
    description: str = ""


class DogmaSDEStore:
    """In-memory indexed store backed by A.U.R.A. Source/data/eve_dogma.sqlite."""

    def __init__(self, db_path: Optional[str] = None) -> None:
        self.db_path = db_path or os.path.join(get_app_root(), "data", "eve_dogma.sqlite")
        self._lock = threading.RLock()
        self._loaded = False

        self.meta: Dict[str, str] = {}
        self.categories: Dict[int, str] = {}
        self.groups: Dict[int, Tuple[int, str]] = {}  # group_id -> (category_id, name)
        self.attributes: Dict[int, DogmaAttributeDef] = {}
        self.attr_name_to_id: Dict[str, int] = {}
        self.effects: Dict[int, DogmaEffectDef] = {}
        self.types: Dict[int, EveType] = {}
        self.name_to_id: Dict[str, int] = {}
        self.norm_to_id: Dict[str, int] = {}
        self.type_attrs: Dict[int, Dict[int, float]] = {}
        self.type_effects: Dict[int, Tuple[int, ...]] = {}
        self.type_default_effect: Dict[int, Optional[int]] = {}
        self.types_by_cat: Dict[int, List[int]] = {}
        self.types_by_group: Dict[int, List[int]] = {}
        self._skill_ids: Tuple[int, ...] = ()

    def ensure_loaded(self) -> None:
        if self._loaded:
            return
        with self._lock:
            if self._loaded:
                return
            self._load()
            self._loaded = True

    def _load(self) -> None:
        if not os.path.isfile(self.db_path):
            raise FileNotFoundError(
                f"EVE Dogma SDE database not found at '{self.db_path}'. "
                "Run tools/build_dogma_sde.py to generate it."
            )
        conn = sqlite3.connect(f"file:{self.db_path}?mode=ro", uri=True)
        try:
            cur = conn.cursor()

            for k, v in cur.execute("SELECT key, value FROM meta"):
                self.meta[k] = v

            for cid, name in cur.execute("SELECT category_id, name FROM categories"):
                self.categories[cid] = name

            for gid, cid, name in cur.execute("SELECT group_id, category_id, name FROM groups"):
                self.groups[gid] = (cid, name)

            for row in cur.execute(
                "SELECT attr_id, name, default_value, high_is_good, stackable, unit_id FROM dogma_attributes"
            ):
                ad = DogmaAttributeDef(
                    attr_id=row[0],
                    name=row[1],
                    default_value=float(row[2]),
                    high_is_good=bool(row[3]),
                    stackable=bool(row[4]),
                    unit_id=row[5],
                )
                self.attributes[row[0]] = ad
                if row[1]:
                    self.attr_name_to_id[row[1]] = row[0]

            for row in cur.execute(
                "SELECT effect_id, name, effect_category, duration_attr_id, discharge_attr_id, "
                "range_attr_id, falloff_attr_id, tracking_attr_id, is_offensive, is_assistance, modifiers_json "
                "FROM dogma_effects"
            ):
                mods = tuple(json.loads(row[10])) if row[10] else ()
                self.effects[row[0]] = DogmaEffectDef(
                    effect_id=row[0],
                    name=row[1],
                    effect_category=row[2],
                    duration_attr_id=row[3],
                    discharge_attr_id=row[4],
                    range_attr_id=row[5],
                    falloff_attr_id=row[6],
                    tracking_attr_id=row[7],
                    is_offensive=bool(row[8]),
                    is_assistance=bool(row[9]),
                    modifiers=mods,
                )

            for row in cur.execute(
                "SELECT type_id, name, name_lower, group_id, category_id, mass, volume, capacity, "
                "race_id, market_group_id, meta_group_id, description FROM types"
            ):
                tid = row[0]
                t = EveType(
                    type_id=tid,
                    name=row[1],
                    group_id=row[3],
                    category_id=row[4],
                    mass=float(row[5]),
                    volume=float(row[6]),
                    capacity=float(row[7]),
                    race_id=row[8],
                    market_group_id=row[9],
                    meta_group_id=row[10],
                    description=str(row[11] or ""),
                )
                self.types[tid] = t
                self.name_to_id[row[2]] = tid
                norm = _RE_ALNUM.sub("", row[2])
                if norm and norm not in self.norm_to_id:
                    self.norm_to_id[norm] = tid
                self.types_by_cat.setdefault(row[4], []).append(tid)
                self.types_by_group.setdefault(row[3], []).append(tid)

            # Type attributes
            ta: Dict[int, Dict[int, float]] = {}
            for tid, aid, val in cur.execute("SELECT type_id, attr_id, value FROM type_attributes"):
                d = ta.get(tid)
                if d is None:
                    d = {}
                    ta[tid] = d
                d[aid] = float(val)
            # Ensure mass (attr 4) is always synced from types.mass when positive
            for tid, t in self.types.items():
                if t.mass > 0.0:
                    d = ta.get(tid)
                    if d is None:
                        d = {}
                        ta[tid] = d
                    if ATTR_MASS not in d or d[ATTR_MASS] <= 0.0:
                        d[ATTR_MASS] = t.mass
            self.type_attrs = ta

            # Type effects
            te_lists: Dict[int, List[int]] = {}
            for tid, eid, is_def in cur.execute("SELECT type_id, effect_id, is_default FROM type_effects"):
                te_lists.setdefault(tid, []).append(eid)
                if is_def:
                    self.type_default_effect[tid] = eid
            self.type_effects = {tid: tuple(eids) for tid, eids in te_lists.items()}
            self._skill_ids = tuple(self.types_by_cat.get(CAT_SKILL, ()))
        finally:
            conn.close()

    def get_type(self, type_id: int) -> Optional[EveType]:
        self.ensure_loaded()
        return self.types.get(type_id)

    def resolve_type(self, name: str, category_id: Optional[int] = None) -> Optional[EveType]:
        """Resolve an EVE item by exact name (case-insensitive) or normalized alphanumeric name."""
        self.ensure_loaded()
        if not name or not name.strip():
            return None
        key = name.strip().lower()
        tid = self.name_to_id.get(key)
        if tid is not None:
            t = self.types[tid]
            if category_id is None or t.category_id == category_id:
                return t
        norm = _RE_ALNUM.sub("", key)
        tid = self.norm_to_id.get(norm)
        if tid is not None:
            t = self.types[tid]
            if category_id is None or t.category_id == category_id:
                return t
        return None

    def get_attrs(self, type_id: int) -> Dict[int, float]:
        self.ensure_loaded()
        return self.type_attrs.get(type_id, {})

    def get_attr_value(self, type_id: int, attr_id: int, default: Optional[float] = None) -> float:
        self.ensure_loaded()
        d = self.type_attrs.get(type_id)
        if d is not None and attr_id in d:
            return d[attr_id]
        if default is not None:
            return default
        ad = self.attributes.get(attr_id)
        return ad.default_value if ad else 0.0

    def get_effects(self, type_id: int) -> Tuple[int, ...]:
        self.ensure_loaded()
        return self.type_effects.get(type_id, ())

    def get_group_name(self, group_id: int) -> str:
        self.ensure_loaded()
        g = self.groups.get(group_id)
        return g[1] if g else ""

    def get_slot_type(self, type_id: int) -> Optional[str]:
        """Return 'high', 'mid', 'low', 'rig', 'sub', or None from exact Dogma effects."""
        effs = self.get_effects(type_id)
        if EFF_HI_POWER in effs:
            return "high"
        if EFF_MED_POWER in effs:
            return "mid"
        if EFF_LO_POWER in effs:
            return "low"
        if EFF_RIG_SLOT in effs:
            return "rig"
        if EFF_SUBSYSTEM in effs:
            return "sub"
        return None

    def is_turret(self, type_id: int) -> bool:
        return EFF_TURRET_FITTED in self.get_effects(type_id)

    def is_launcher(self, type_id: int) -> bool:
        return EFF_LAUNCHER_FITTED in self.get_effects(type_id)

    def is_active_module(self, type_id: int) -> bool:
        for eid in self.get_effects(type_id):
            if eid == EFF_ONLINE:
                continue
            ed = self.effects.get(eid)
            if ed and ed.effect_category in (1, 2, 3):  # 1=Activation, 2=Target, 3=Area
                return True
        return False

    def compatible_charges(self, module_type_id: int) -> List[EveType]:
        """Return all published charges compatible with a module (matching chargeGroup1..5 and chargeSize)."""
        self.ensure_loaded()
        attrs = self.get_attrs(module_type_id)
        charge_groups = [int(attrs[a]) for a in CHARGE_GROUP_ATTRS if a in attrs and attrs[a] > 0]
        if not charge_groups:
            return []
        req_size = int(attrs.get(ATTR_CHARGE_SIZE, 0))
        mod_cap = self.types[module_type_id].capacity if module_type_id in self.types else 0.0
        out: List[EveType] = []
        for gid in charge_groups:
            for tid in self.types_by_group.get(gid, ()):
                ct = self.types[tid]
                if ct.category_id != CAT_CHARGE:
                    continue
                if req_size > 0:
                    c_size = int(self.get_attr_value(tid, ATTR_CHARGE_SIZE, 0))
                    if c_size > 0 and c_size != req_size:
                        continue
                if mod_cap > 0 and ct.volume > mod_cap:
                    continue
                out.append(ct)
        out.sort(key=lambda x: x.name)
        return out

    def list_ships(self) -> List[EveType]:
        self.ensure_loaded()
        ships = [self.types[tid] for tid in self.types_by_cat.get(CAT_SHIP, ())]
        ships.sort(key=lambda t: t.name)
        return ships

    def list_fittable_modules(self) -> List[EveType]:
        """Return all published modules, rigs, and subsystems that occupy a ship slot."""
        self.ensure_loaded()
        out: List[EveType] = []
        for cat in (CAT_MODULE, CAT_SUBSYSTEM):
            for tid in self.types_by_cat.get(cat, ()):
                if self.get_slot_type(tid) is not None:
                    out.append(self.types[tid])
        out.sort(key=lambda t: t.name)
        return out

    def list_drones(self) -> List[EveType]:
        self.ensure_loaded()
        out = [self.types[tid] for tid in self.types_by_cat.get(CAT_DRONE, ())]
        out.sort(key=lambda t: t.name)
        return out

    def list_implants(self) -> List[EveType]:
        self.ensure_loaded()
        out = []
        for tid in self.types_by_cat.get(CAT_IMPLANT, ()):
            attrs = self.get_attrs(tid)
            if 331 in attrs:  # implantness (slots 1-10)
                out.append(self.types[tid])
        out.sort(key=lambda t: t.name)
        return out

    def list_boosters(self) -> List[EveType]:
        self.ensure_loaded()
        out = []
        for tid in self.types_by_cat.get(CAT_IMPLANT, ()):
            attrs = self.get_attrs(tid)
            if 1087 in attrs:  # boosterness (slots 1-4)
                out.append(self.types[tid])
        out.sort(key=lambda t: t.name)
        return out

    def get_ship_base_profile(self, name: str) -> Optional[Dict[str, Any]]:
        """Extract exact CCP SDE base attributes for any ship."""
        t = self.resolve_type(name, category_id=CAT_SHIP)
        if not t:
            return None
        tid = t.type_id
        g = self.get_attr_value
        base_warp = g(tid, ATTR_BASE_WARP_SPEED, 1.0) or 1.0
        warp_mult = g(tid, ATTR_WARP_SPEED_MULT, 1.0) or 1.0
        return {
            "type_id": tid,
            "canonical_name": t.name,
            "class": self.get_group_name(t.group_id),
            "high_slots": int(g(tid, ATTR_HI_SLOTS, 0)),
            "mid_slots": int(g(tid, ATTR_MED_SLOTS, 0)),
            "low_slots": int(g(tid, ATTR_LOW_SLOTS, 0)),
            "rig_slots": int(g(tid, ATTR_RIG_SLOTS, 0)),
            "subsystem_slots": int(g(tid, ATTR_SUBSYSTEM_SLOTS, 0)),
            "turret_hardpoints": int(g(tid, ATTR_TURRET_SLOTS, 0)),
            "launcher_hardpoints": int(g(tid, ATTR_LAUNCHER_SLOTS, 0)),
            "cpu": g(tid, ATTR_CPU_OUTPUT, 0.0),
            "powergrid": g(tid, ATTR_POWER_OUTPUT, 0.0),
            "calibration": g(tid, ATTR_UPGRADE_CAPACITY, 400.0),
            "capacitor": g(tid, ATTR_CAP_CAPACITY, 0.0),
            "cap_recharge": g(tid, ATTR_RECHARGE_RATE, 0.0) / 1000.0,
            "shield_hp": g(tid, ATTR_SHIELD_CAPACITY, 0.0),
            "shield_recharge": g(tid, ATTR_SHIELD_RECHARGE_RATE, 0.0) / 1000.0,
            "armor_hp": g(tid, ATTR_ARMOR_HP, 0.0),
            "hull_hp": g(tid, ATTR_HP, 0.0),
            "shield_resists": {
                "em": round(1.0 - g(tid, ATTR_SHIELD_EM_RES, 1.0), 6),
                "thermal": round(1.0 - g(tid, ATTR_SHIELD_THM_RES, 1.0), 6),
                "kinetic": round(1.0 - g(tid, ATTR_SHIELD_KIN_RES, 1.0), 6),
                "explosive": round(1.0 - g(tid, ATTR_SHIELD_EXP_RES, 1.0), 6),
            },
            "armor_resists": {
                "em": round(1.0 - g(tid, ATTR_ARMOR_EM_RES, 1.0), 6),
                "thermal": round(1.0 - g(tid, ATTR_ARMOR_THM_RES, 1.0), 6),
                "kinetic": round(1.0 - g(tid, ATTR_ARMOR_KIN_RES, 1.0), 6),
                "explosive": round(1.0 - g(tid, ATTR_ARMOR_EXP_RES, 1.0), 6),
            },
            "hull_resists": {
                "em": round(1.0 - g(tid, ATTR_HULL_EM_RES, 1.0), 6),
                "thermal": round(1.0 - g(tid, ATTR_HULL_THM_RES, 1.0), 6),
                "kinetic": round(1.0 - g(tid, ATTR_HULL_KIN_RES, 1.0), 6),
                "explosive": round(1.0 - g(tid, ATTR_HULL_EXP_RES, 1.0), 6),
            },
            "max_velocity": g(tid, ATTR_MAX_VELOCITY, 0.0),
            "mass": t.mass if t.mass > 0 else g(tid, ATTR_MASS, 0.0),
            "agility": g(tid, ATTR_AGILITY, 0.0),
            "signature_radius": g(tid, ATTR_SIG_RADIUS, 0.0),
            "warp_speed": base_warp * warp_mult,
            "lock_range": g(tid, ATTR_MAX_TARGET_RANGE, 0.0) / 1000.0,
            "scan_resolution": g(tid, ATTR_SCAN_RESOLUTION, 0.0),
            "max_locked_targets": int(g(tid, ATTR_MAX_LOCKED_TARGETS, 0)),
            "drone_bay": g(tid, ATTR_DRONE_CAPACITY, 0.0),
            "drone_bandwidth": g(tid, ATTR_DRONE_BANDWIDTH, 0.0),
            "rig_size": int(g(tid, ATTR_RIG_SIZE, 0)),
        }


_DEFAULT_STORE: Optional[DogmaSDEStore] = None
_STORE_LOCK = threading.Lock()


def get_sde_store() -> DogmaSDEStore:
    global _DEFAULT_STORE
    if _DEFAULT_STORE is None:
        with _STORE_LOCK:
            if _DEFAULT_STORE is None:
                _DEFAULT_STORE = DogmaSDEStore()
                _DEFAULT_STORE.ensure_loaded()
    return _DEFAULT_STORE
