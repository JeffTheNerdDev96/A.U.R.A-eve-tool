# -*- coding: utf-8 -*-
# ==============================================================================
# Adaptive Underworld Recon Array (A.U.R.A.)
# Copyright (C) 2026 JeffTheNerdDev96
#
# SPDX-License-Identifier: AGPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 JeffTheNerdDev96
# ==============================================================================
"""
Full EVE Online Dogma Calculation Engine backed by Official CCP SDE Data.

Evaluates 100% real CCP Static Data Export (SDE) attributes, effects, and
modifierInfo graphs across Character, Skills, Implants, Boosters, Ship,
Subsystems, Modules, Rigs, Charges, and Drones.

Key mechanics implemented:
  - Full EVE Dogma modifier graph: ItemModifier, LocationModifier,
    LocationGroupModifier, LocationRequiredSkillModifier,
    OwnerRequiredSkillModifier, and bidirectional otherID (module <-> charge).
  - Exact Dogma operator precedence:
      PreAssign (-1) -> PreMul (0) -> PreDiv (1) -> ModAdd (2) -> ModSub (3)
      -> PostMul (4) -> PostDiv (5) -> PostPercent (6) -> PostAssign (7)
  - Exact EVE stacking penalty curve S(n) = exp(-((n-1)/2.67)^2) applied only
    to non-stackable attributes (stackable == 0) from module/rig/charge/subsystem
    sources, with separate positive/negative chains and Damage Control / RAH
    exemptions.
  - Exact closed-form event-driven capacitor simulation.
  - Turret, missile, and drone DPS, volley, and range calculations.
  - Exact shield/armor/hull EHP, passive shield regen, and active rep EHP/s.
  - Exact sub-warp mobility (mass, agility, align time, cold/AB/MWD speed,
    MWD signature bloom, warp speed) and targeting telemetry.
"""
from __future__ import annotations

import heapq
import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from subsystems.fitting.sde_store import (
    ATTR_AGILITY,
    ATTR_ARMOR_DAMAGE_AMOUNT,
    ATTR_ARMOR_EM_RES,
    ATTR_ARMOR_EXP_RES,
    ATTR_ARMOR_HP,
    ATTR_ARMOR_KIN_RES,
    ATTR_ARMOR_THM_RES,
    ATTR_BASE_WARP_SPEED,
    ATTR_CAP_CAPACITY,
    ATTR_CAP_NEED,
    ATTR_CPU,
    ATTR_CPU_OUTPUT,
    ATTR_DAMAGE_MULT,
    ATTR_DMG_MULT_BONUS_MAX,
    ATTR_DRONE_BANDWIDTH,
    ATTR_DRONE_BANDWIDTH_USED,
    ATTR_DRONE_CAPACITY,
    ATTR_DURATION,
    ATTR_EM_DMG,
    ATTR_EXP_DMG,
    ATTR_EXPLOSION_DELAY,
    ATTR_FALLOFF,
    ATTR_HI_SLOTS,
    ATTR_HP,
    ATTR_HULL_EM_RES,
    ATTR_HULL_EXP_RES,
    ATTR_HULL_KIN_RES,
    ATTR_HULL_THM_RES,
    ATTR_KIN_DMG,
    ATTR_LAUNCHER_SLOTS,
    ATTR_LOW_SLOTS,
    ATTR_MASS,
    ATTR_MAX_LOCKED_TARGETS,
    ATTR_MAX_RANGE,
    ATTR_MAX_TARGET_RANGE,
    ATTR_MAX_VELOCITY,
    ATTR_MED_SLOTS,
    ATTR_POWER,
    ATTR_POWER_OUTPUT,
    ATTR_RECHARGE_RATE,
    ATTR_RIG_SIZE,
    ATTR_RIG_SLOTS,
    ATTR_SCAN_GRAVIMETRIC,
    ATTR_SCAN_LADAR,
    ATTR_SCAN_MAGNETOMETRIC,
    ATTR_SCAN_RADAR,
    ATTR_SCAN_RESOLUTION,
    ATTR_SHIELD_BONUS,
    ATTR_SHIELD_CAPACITY,
    ATTR_SHIELD_EM_RES,
    ATTR_SHIELD_EXP_RES,
    ATTR_SHIELD_KIN_RES,
    ATTR_SHIELD_RECHARGE_RATE,
    ATTR_SHIELD_THM_RES,
    ATTR_SIG_RADIUS,
    ATTR_SKILL_LEVEL,
    ATTR_SPEED,
    ATTR_SPEED_BOOST_FACTOR,
    ATTR_SPEED_FACTOR,
    ATTR_SUBSYSTEM_SLOTS,
    ATTR_THM_DMG,
    ATTR_TRACKING_SPEED,
    ATTR_TURRET_SLOTS,
    ATTR_UPGRADE_CAPACITY,
    ATTR_UPGRADE_COST,
    ATTR_WARP_SPEED_MULT,
    CAT_CHARGE,
    CAT_DRONE,
    CAT_IMPLANT,
    CAT_MODULE,
    CAT_SHIP,
    CAT_SKILL,
    CAT_SUBSYSTEM,
    EFF_ONLINE,
    REQUIRED_SKILL_ATTRS,
    DogmaSDEStore,
    EveType,
    get_sde_store,
)

# Built-in effect IDs with non-modifierInfo engine behavior
EFF_SKILL_EFFECT = 132
EFF_DAMAGE_CONTROL = 2302
EFF_ADAPTIVE_ARMOR_HARDENER = 4928
EFF_MWD = 6730
EFF_AB = 6731
EFF_SHIELD_BOOSTING = 4
EFF_ARMOR_REPAIR = 27
EFF_FUELED_SHIELD_BOOSTING = 4936
EFF_FUELED_ARMOR_REPAIR = 5275
EFF_POWER_BOOSTER = 48
EFF_HARDPOINT_MODIFIER = 3773
EFF_SLOT_MODIFIER = 3774

# Groups exempt from stacking penalties on resistance modifiers
_STACKING_EXEMPT_GROUPS = frozenset({60, 1150})  # Damage Control, Reactive Armor Hardener

# Dogma attribute IDs used by special built-in effects
ATTR_MASS_ADDITION = 796
ATTR_SIG_RADIUS_BONUS = 554
ATTR_CAP_BONUS = 67
ATTR_REACTIVATION_DELAY = 669
ATTR_RELOAD_TIME = 1795
ATTR_CHARGED_ARMOR_DMG_MULT = 1886
ATTR_MISSILE_DMG_MULT = 212

# Categories whose modifiers can be stacking penalized
_PENALIZED_SOURCE_CATS = frozenset({CAT_MODULE, CAT_CHARGE, CAT_SUBSYSTEM})

# Operator execution order (EVE Online canonical precedence)
_OP_PRE_ASSIGN = -1
_OP_PRE_MUL = 0
_OP_PRE_DIV = 1
_OP_MOD_ADD = 2
_OP_MOD_SUB = 3
_OP_POST_MUL = 4
_OP_POST_DIV = 5
_OP_POST_PERCENT = 6
_OP_POST_ASSIGN = 7


def _stacking_factor(rank: int) -> float:
    """EVE Online stacking penalty: S(n) = exp(-((n-1)/2.67)^2) = exp(-(n-1)^2 / 7.1289)."""
    if rank <= 1:
        return 1.0
    n = float(rank - 1)
    return math.exp(-(n * n) / 7.1289)


@dataclass(slots=True)
class ModifierEntry:
    source: "DogmaEntity"
    modifying_attr_id: int
    operation: int
    penalized: bool
    effect_id: int


class DogmaEntity:
    """Represents a single Dogma-addressable entity (Character, Ship, Module, Charge, Drone, Skill, Implant)."""

    __slots__ = (
        "uid",
        "eve_type",
        "category_id",
        "group_id",
        "base_attrs",
        "effects",
        "required_skills",
        "state",
        "other",
        "owner",
        "ship",
        "_cache",
        "_computing",
        "_engine",
    )

    def __init__(
        self,
        uid: int,
        eve_type: Optional[EveType],
        base_attrs: Dict[int, float],
        effects: Tuple[int, ...],
        engine: "DogmaFitEngine",
        *,
        category_id: int = 0,
        group_id: int = 0,
        state: str = "passive",
    ) -> None:
        self.uid = uid
        self.eve_type = eve_type
        self.category_id = eve_type.category_id if eve_type else category_id
        self.group_id = eve_type.group_id if eve_type else group_id
        self.base_attrs = dict(base_attrs)
        self.effects = effects
        self.required_skills: Set[int] = {
            int(base_attrs[a]) for a in REQUIRED_SKILL_ATTRS if a in base_attrs and base_attrs[a] > 0
        }
        self.state = state
        self.other: Optional[DogmaEntity] = None
        self.owner: Optional[DogmaEntity] = None
        self.ship: Optional[DogmaEntity] = None
        self._cache: Dict[int, float] = {}
        self._computing: Set[int] = set()
        self._engine = engine

    @property
    def name(self) -> str:
        return self.eve_type.name if self.eve_type else "Character"

    def get_base_attr(self, attr_id: int) -> float:
        if attr_id in self.base_attrs:
            return self.base_attrs[attr_id]
        ad = self._engine.store.attributes.get(attr_id)
        return ad.default_value if ad else 0.0

    def get_attr(self, attr_id: int) -> float:
        cached = self._cache.get(attr_id)
        if cached is not None:
            return cached
        if attr_id in self._computing:
            return self.get_base_attr(attr_id)
        self._computing.add(attr_id)
        try:
            val = self._engine.compute_attr(self, attr_id)
            self._cache[attr_id] = val
            return val
        finally:
            self._computing.discard(attr_id)

    def has_effect(self, effect_id: int) -> bool:
        return effect_id in self.effects


@dataclass
class ModuleSpec:
    name: str
    charge: Optional[str] = None
    state: Optional[str] = None  # None -> auto ('active' if active module else 'online'/'passive')


@dataclass
class DroneSpec:
    name: str
    count: int = 1
    active: Optional[int] = None


def parse_module_and_charge(raw: str) -> Tuple[str, Optional[str]]:
    """Parse EFT line 'Module Name, Charge Name' into (module_name, charge_name)."""
    if not raw:
        return "", None
    s = raw.strip()
    if "," in s:
        parts = s.split(",", 1)
        mod = parts[0].strip()
        chg = parts[1].strip()
        return mod, (chg if chg else None)
    return s, None


class DogmaFitEngine:
    """Evaluates a complete EVE Online ship fit using official CCP Dogma SDE data."""

    def __init__(
        self,
        ship_name: str,
        modules: Sequence[Any] = (),
        *,
        drones: Sequence[Any] = (),
        implants: Sequence[str] = (),
        boosters: Sequence[str] = (),
        skill_level: int = 5,
        skill_overrides: Optional[Dict[str, int]] = None,
        store: Optional[DogmaSDEStore] = None,
    ) -> None:
        self.store = store or get_sde_store()
        self.store.ensure_loaded()

        self._next_uid = 1
        self._modifiers: Dict[Tuple[int, int], List[ModifierEntry]] = {}
        self.unknown_items: List[str] = []

        # 1. Character entity (base EVE character attributes)
        self.character = DogmaEntity(
            uid=self._alloc_uid(),
            eve_type=None,
            base_attrs={
                ATTR_MAX_LOCKED_TARGETS: 2.0,  # Base before Targeting skill (+1 per level -> 7 at V)
                ATTR_MISSILE_DMG_MULT: 1.0,    # Modified by Ballistic Control Systems (PreMul, penalized)
                353: 0.0,  # maxActiveDrones (Drones skill adds +1 per level -> 5 at V)
                352: 20000.0,  # droneControlDistance (20 km base)
            },
            effects=(),
            engine=self,
            category_id=1,
            state="passive",
        )

        # 2. Ship entity
        ship_type = self.store.resolve_type(ship_name, category_id=CAT_SHIP)
        if ship_type is None:
            raise ValueError(f"Unknown EVE Online ship hull: '{ship_name}'")
        self.ship_type = ship_type
        ship_attrs = dict(self.store.get_attrs(ship_type.type_id))
        if ship_type.mass > 0:
            ship_attrs[ATTR_MASS] = ship_type.mass
        self.ship = DogmaEntity(
            uid=self._alloc_uid(),
            eve_type=ship_type,
            base_attrs=ship_attrs,
            effects=self.store.get_effects(ship_type.type_id),
            engine=self,
            state="passive",
        )
        self.ship.owner = self.character
        self.ship.ship = self.ship

        # 3. Skill entities (all published EVE skills)
        self.skills: List[DogmaEntity] = []
        overrides_lower = {k.strip().lower(): int(v) for k, v in (skill_overrides or {}).items()}
        clamped_default = max(0, min(5, int(skill_level)))
        for sid in self.store._skill_ids:
            st = self.store.types[sid]
            lvl = overrides_lower.get(st.name.lower(), clamped_default)
            s_attrs = dict(self.store.get_attrs(sid))
            s_attrs[ATTR_SKILL_LEVEL] = float(max(0, min(5, lvl)))
            ent = DogmaEntity(
                uid=self._alloc_uid(),
                eve_type=st,
                base_attrs=s_attrs,
                effects=self.store.get_effects(sid),
                engine=self,
                state="passive",
            )
            ent.owner = self.character
            ent.ship = self.ship
            self.skills.append(ent)

        # 4. Fitted modules, rigs, subsystems, and their loaded charges
        self.modules: List[DogmaEntity] = []
        self.charges: List[DogmaEntity] = []
        for item in modules:
            if not item:
                continue
            if isinstance(item, ModuleSpec):
                mod_name, chg_name, req_state = item.name, item.charge, item.state
            elif isinstance(item, dict):
                mod_name, chg_name = parse_module_and_charge(str(item.get("name", "")))
                if item.get("charge"):
                    chg_name = str(item["charge"])
                req_state = item.get("state")
            else:
                mod_name, chg_name = parse_module_and_charge(str(item))
                req_state = None
            if not mod_name:
                continue
            mt = self.store.resolve_type(mod_name, category_id=CAT_MODULE) or self.store.resolve_type(
                mod_name, category_id=CAT_SUBSYSTEM
            )
            if mt is None:
                self.unknown_items.append(mod_name)
                continue
            m_attrs = dict(self.store.get_attrs(mt.type_id))
            m_effs = self.store.get_effects(mt.type_id)
            if req_state is None:
                if mt.category_id == CAT_SUBSYSTEM or self.store.get_slot_type(mt.type_id) == "rig":
                    st_str = "passive"
                elif self.store.is_active_module(mt.type_id):
                    st_str = "active"
                else:
                    st_str = "online"
            else:
                st_str = req_state.lower()

            mod_ent = DogmaEntity(
                uid=self._alloc_uid(),
                eve_type=mt,
                base_attrs=m_attrs,
                effects=m_effs,
                engine=self,
                state=st_str,
            )
            mod_ent.owner = self.character
            mod_ent.ship = self.ship
            self.modules.append(mod_ent)

            if chg_name:
                ct = self.store.resolve_type(chg_name, category_id=CAT_CHARGE)
                if ct is not None:
                    c_ent = DogmaEntity(
                        uid=self._alloc_uid(),
                        eve_type=ct,
                        base_attrs=dict(self.store.get_attrs(ct.type_id)),
                        effects=self.store.get_effects(ct.type_id),
                        engine=self,
                        state="passive",
                    )
                    c_ent.owner = self.character
                    c_ent.ship = self.ship
                    c_ent.other = mod_ent
                    mod_ent.other = c_ent
                    self.charges.append(c_ent)

        # 5. Drones
        self.drones: List[Tuple[DogmaEntity, int, Optional[int]]] = []
        for d_item in drones:
            if not d_item:
                continue
            if isinstance(d_item, DroneSpec):
                d_name, d_cnt, d_act = d_item.name, d_item.count, d_item.active
            elif isinstance(d_item, dict):
                d_name = str(d_item.get("name", ""))
                d_cnt = int(d_item.get("count", 1))
                d_act = d_item.get("active")
            else:
                d_name, d_cnt = self._parse_stack_line(str(d_item))
                d_act = None
            dt = self.store.resolve_type(d_name, category_id=CAT_DRONE)
            if dt is None:
                continue
            d_ent = DogmaEntity(
                uid=self._alloc_uid(),
                eve_type=dt,
                base_attrs=dict(self.store.get_attrs(dt.type_id)),
                effects=self.store.get_effects(dt.type_id),
                engine=self,
                state="active",
            )
            d_ent.owner = self.character
            d_ent.ship = self.ship
            self.drones.append((d_ent, max(1, d_cnt), d_act))

        # 6. Implants & Boosters
        self.implants: List[DogmaEntity] = []
        for imp_name in list(implants) + list(boosters):
            if not imp_name:
                continue
            it = self.store.resolve_type(imp_name, category_id=CAT_IMPLANT)
            if it is None:
                continue
            i_ent = DogmaEntity(
                uid=self._alloc_uid(),
                eve_type=it,
                base_attrs=dict(self.store.get_attrs(it.type_id)),
                effects=self.store.get_effects(it.type_id),
                engine=self,
                state="passive",
            )
            i_ent.owner = self.character
            i_ent.ship = self.ship
            self.implants.append(i_ent)

        # 7. Build the complete Dogma modifier graph
        self._build_modifier_graph()

    def _alloc_uid(self) -> int:
        uid = self._next_uid
        self._next_uid += 1
        return uid

    @staticmethod
    def _parse_stack_line(line: str) -> Tuple[str, int]:
        s = line.strip()
        if " x" in s:
            left, right = s.rsplit(" x", 1)
            if right.isdigit():
                return left.strip(), int(right)
        return s, 1

    def _effect_is_active(self, entity: DogmaEntity, effect_cat: int) -> bool:
        if entity.state == "offline":
            return False
        if effect_cat == 0:  # Passive
            return True
        if effect_cat == 4:  # Online
            return entity.state in ("passive", "online", "active", "overheated")
        if effect_cat in (1, 2, 3):  # Active, Target, Area
            return entity.state in ("active", "overheated")
        if effect_cat == 5:  # Overload
            return entity.state == "overheated"
        return False

    def _all_ship_items(self) -> List[DogmaEntity]:
        return self.modules

    def _all_owned_items(self) -> List[DogmaEntity]:
        out: List[DogmaEntity] = [self.ship]
        out.extend(self.modules)
        out.extend(self.charges)
        out.extend(d[0] for d in self.drones)
        return out

    def _add_modifier(
        self,
        target: DogmaEntity,
        modified_attr_id: int,
        source: DogmaEntity,
        modifying_attr_id: int,
        operation: int,
        effect_id: int,
        penalized_override: Optional[bool] = None,
    ) -> None:
        if penalized_override is not None:
            penalized = penalized_override
        else:
            ad = self.store.attributes.get(modified_attr_id)
            attr_penalized = (ad is not None) and (not ad.stackable)
            src_penalized = (
                source.category_id in _PENALIZED_SOURCE_CATS
                and source.group_id not in _STACKING_EXEMPT_GROUPS
                and effect_id != EFF_DAMAGE_CONTROL
            )
            op_penalized = operation in (_OP_PRE_MUL, _OP_PRE_DIV, _OP_POST_MUL, _OP_POST_DIV, _OP_POST_PERCENT)
            penalized = attr_penalized and src_penalized and op_penalized

        key = (target.uid, modified_attr_id)
        lst = self._modifiers.get(key)
        if lst is None:
            lst = []
            self._modifiers[key] = lst
        lst.append(
            ModifierEntry(
                source=source,
                modifying_attr_id=modifying_attr_id,
                operation=operation,
                penalized=penalized,
                effect_id=effect_id,
            )
        )

    def _register_entity_effects(self, entity: DogmaEntity) -> None:
        ship_items = self._all_ship_items()
        owned_items = self._all_owned_items()

        for eid in entity.effects:
            if eid == EFF_SKILL_EFFECT or eid == EFF_ONLINE:
                continue
            ed = self.store.effects.get(eid)
            if ed is None:
                continue
            if not self._effect_is_active(entity, ed.effect_category):
                continue

            # Special built-in effects that lack modifierInfo in CCP SDE
            if eid == EFF_MWD:
                self._add_modifier(self.ship, ATTR_MASS, entity, ATTR_MASS_ADDITION, _OP_MOD_ADD, eid, False)
                self._add_modifier(self.ship, ATTR_SIG_RADIUS, entity, ATTR_SIG_RADIUS_BONUS, _OP_POST_PERCENT, eid, False)
                continue
            if eid == EFF_AB:
                self._add_modifier(self.ship, ATTR_MASS, entity, ATTR_MASS_ADDITION, _OP_MOD_ADD, eid, False)
                continue
            if eid == EFF_ADAPTIVE_ARMOR_HARDENER:
                for res_attr in (ATTR_ARMOR_EM_RES, ATTR_ARMOR_EXP_RES, ATTR_ARMOR_KIN_RES, ATTR_ARMOR_THM_RES):
                    self._add_modifier(self.ship, res_attr, entity, res_attr, _OP_PRE_MUL, eid, False)
                continue
            if eid == EFF_HARDPOINT_MODIFIER:
                self._add_modifier(self.ship, ATTR_TURRET_SLOTS, entity, 1368, _OP_MOD_ADD, eid, False)
                self._add_modifier(self.ship, ATTR_LAUNCHER_SLOTS, entity, 1369, _OP_MOD_ADD, eid, False)
                continue
            if eid == EFF_SLOT_MODIFIER:
                self._add_modifier(self.ship, ATTR_HI_SLOTS, entity, 1374, _OP_MOD_ADD, eid, False)
                self._add_modifier(self.ship, ATTR_MED_SLOTS, entity, 1375, _OP_MOD_ADD, eid, False)
                self._add_modifier(self.ship, ATTR_LOW_SLOTS, entity, 1376, _OP_MOD_ADD, eid, False)
                continue

            if not ed.modifiers:
                continue

            for m in ed.modifiers:
                func = m.get("func")
                op = m.get("operation")
                mod_aid = m.get("modifiedAttributeID")
                src_aid = m.get("modifyingAttributeID")
                domain = m.get("domain")
                if op is None or mod_aid is None or src_aid is None:
                    continue
                if domain in ("targetID", "target", "structureID"):
                    continue

                if func == "ItemModifier":
                    target: Optional[DogmaEntity] = None
                    if domain == "shipID":
                        target = self.ship
                    elif domain == "charID":
                        target = self.character
                    elif domain == "itemID":
                        target = entity
                    elif domain == "otherID":
                        target = entity.other
                    if target is not None:
                        self._add_modifier(target, mod_aid, entity, src_aid, op, eid)

                elif func == "LocationModifier":
                    if domain == "shipID":
                        for it in ship_items:
                            self._add_modifier(it, mod_aid, entity, src_aid, op, eid)

                elif func == "LocationGroupModifier":
                    gid = m.get("groupID")
                    if domain == "shipID" and gid is not None:
                        for it in ship_items:
                            if it.group_id == gid:
                                self._add_modifier(it, mod_aid, entity, src_aid, op, eid)

                elif func == "LocationRequiredSkillModifier":
                    req_sid = m.get("skillTypeID")
                    if domain == "shipID" and req_sid is not None:
                        for it in ship_items:
                            if req_sid in it.required_skills:
                                self._add_modifier(it, mod_aid, entity, src_aid, op, eid)

                elif func == "OwnerRequiredSkillModifier":
                    req_sid = m.get("skillTypeID")
                    if domain == "charID" and req_sid is not None:
                        for it in owned_items:
                            if req_sid in it.required_skills:
                                self._add_modifier(it, mod_aid, entity, src_aid, op, eid)

    def _build_modifier_graph(self) -> None:
        for s in self.skills:
            self._register_entity_effects(s)
        for imp in self.implants:
            self._register_entity_effects(imp)
        self._register_entity_effects(self.ship)
        for m in self.modules:
            self._register_entity_effects(m)
        for c in self.charges:
            self._register_entity_effects(c)
        for d, _, _ in self.drones:
            self._register_entity_effects(d)

    def compute_attr(self, entity: DogmaEntity, attr_id: int) -> float:
        val = entity.get_base_attr(attr_id)
        mods = self._modifiers.get((entity.uid, attr_id))
        if not mods:
            return val

        pre_assign: Optional[float] = None
        post_assign: Optional[float] = None
        mod_add = 0.0
        mod_sub = 0.0

        # Multiplicative buckets: unpenalized vs penalized (separate positive & negative)
        pre_mul_unpen: List[float] = []
        pre_mul_pen_pos: List[float] = []
        pre_mul_pen_neg: List[float] = []

        post_mul_unpen: List[float] = []
        post_mul_pen_pos: List[float] = []
        post_mul_pen_neg: List[float] = []

        for m in mods:
            mv = m.source.get_attr(m.modifying_attr_id)
            op = m.operation

            if op == _OP_PRE_ASSIGN:
                pre_assign = mv
            elif op == _OP_POST_ASSIGN:
                post_assign = mv
            elif op == _OP_MOD_ADD:
                mod_add += mv
            elif op == _OP_MOD_SUB:
                mod_sub += mv
            elif op in (_OP_PRE_MUL, _OP_PRE_DIV):
                mult = mv if op == _OP_PRE_MUL else (1.0 / mv if mv != 0.0 else 1.0)
                if mult == 1.0:
                    continue
                if m.penalized:
                    (pre_mul_pen_pos if mult > 1.0 else pre_mul_pen_neg).append(mult)
                else:
                    pre_mul_unpen.append(mult)
            elif op in (_OP_POST_MUL, _OP_POST_DIV, _OP_POST_PERCENT):
                if op == _OP_POST_MUL:
                    mult = mv
                elif op == _OP_POST_DIV:
                    mult = 1.0 / mv if mv != 0.0 else 1.0
                else:
                    mult = 1.0 + (mv / 100.0)
                if mult == 1.0:
                    continue
                if m.penalized:
                    (post_mul_pen_pos if mult > 1.0 else post_mul_pen_neg).append(mult)
                else:
                    post_mul_unpen.append(mult)

        if pre_assign is not None:
            val = pre_assign

        # Apply PreMul / PreDiv
        for mult in pre_mul_unpen:
            val *= mult
        for chain in (pre_mul_pen_pos, pre_mul_pen_neg):
            if chain:
                chain.sort(key=lambda x: abs(x - 1.0), reverse=True)
                for idx, mult in enumerate(chain, start=1):
                    val *= 1.0 + (mult - 1.0) * _stacking_factor(idx)

        # Apply ModAdd / ModSub
        val += mod_add - mod_sub

        # Apply PostMul / PostDiv / PostPercent
        for mult in post_mul_unpen:
            val *= mult
        for chain in (post_mul_pen_pos, post_mul_pen_neg):
            if chain:
                chain.sort(key=lambda x: abs(x - 1.0), reverse=True)
                for idx, mult in enumerate(chain, start=1):
                    val *= 1.0 + (mult - 1.0) * _stacking_factor(idx)

        if post_assign is not None:
            val = post_assign

        return val

    # ------------------------------------------------------------------
    # Event-driven Capacitor Simulator (exact closed-form ODE)
    # ------------------------------------------------------------------
    def _simulate_capacitor(self) -> Dict[str, Any]:
        cap_max = max(0.0, self.ship.get_attr(ATTR_CAP_CAPACITY))
        tau_sec = max(0.1, self.ship.get_attr(ATTR_RECHARGE_RATE) / 1000.0)
        peak_recharge = (2.5 * cap_max) / tau_sec if cap_max > 0 else 0.0

        # Collect active capacitor consumers & injectors: (period_sec, net_drain_gj)
        # Positive net_drain_gj drains cap; negative injects cap (e.g. Cap Booster)
        events_spec: List[Tuple[float, float]] = []
        continuous_drain = 0.0
        continuous_inject = 0.0

        for m in self.modules:
            if m.state not in ("active", "overheated"):
                continue

            # Cap Booster injection
            if m.has_effect(EFF_POWER_BOOSTER):
                dur_ms = m.get_attr(ATTR_DURATION)
                if dur_ms > 0 and m.other is not None:
                    inj = m.other.get_attr(ATTR_CAP_BONUS)
                    if inj > 0:
                        period = dur_ms / 1000.0
                        continuous_inject += inj / period
                        events_spec.append((period, -inj))
                continue

            # Find discharge & duration attributes from active/target/area effects
            cap_need = 0.0
            dur_ms = 0.0
            for eid in m.effects:
                if eid == EFF_ONLINE:
                    continue
                ed = self.store.effects.get(eid)
                if ed and ed.effect_category in (1, 2, 3):
                    if ed.discharge_attr_id is not None:
                        cn = m.get_attr(ed.discharge_attr_id)
                        if cn > cap_need:
                            cap_need = cn
                    if ed.duration_attr_id is not None:
                        dm = m.get_attr(ed.duration_attr_id)
                        if dm > dur_ms:
                            dur_ms = dm
            if cap_need <= 0.0:
                cap_need = m.get_attr(ATTR_CAP_NEED)
            if dur_ms <= 0.0:
                dur_ms = m.get_attr(ATTR_DURATION) or m.get_attr(ATTR_SPEED)
            if cap_need > 0.0 and dur_ms > 0.0:
                react = max(0.0, m.get_attr(ATTR_REACTIVATION_DELAY))
                period = (dur_ms + react) / 1000.0
                continuous_drain += cap_need / period
                events_spec.append((period, cap_need))

        net_drain = continuous_drain - continuous_inject
        delta = peak_recharge - net_drain

        if cap_max <= 0.0 or not events_spec:
            return {
                "cap_capacity": cap_max,
                "cap_recharge_time": tau_sec,
                "peak_recharge_rate": peak_recharge,
                "continuous_drain": continuous_drain,
                "cap_injection": continuous_inject,
                "delta": delta,
                "is_stable": True,
                "equilibrium_pct": 100.0,
                "depletion_time_sec": None,
            }

        # Discrete event-driven simulation using exact closed-form recharge between events:
        # C(t + dt) = C_max * (1 + (sqrt(C(t)/C_max) - 1) * exp(-5 * dt / tau))^2
        heap: List[Tuple[float, int, float, float]] = []
        for idx, (period, drain) in enumerate(events_spec):
            heapq.heappush(heap, (0.0, idx, period, drain))

        cap = cap_max
        t_cur = 0.0
        t_limit = 7200.0  # 2 hour simulation horizon
        min_cap_seen = cap_max
        stable_window_start = 600.0
        min_cap_after_window = cap_max
        depleted_at: Optional[float] = None
        max_steps = 100_000
        steps = 0

        while heap and steps < max_steps:
            t_next, idx, period, drain = heapq.heappop(heap)
            if t_next > t_limit:
                break
            dt = t_next - t_cur
            if dt > 0.0:
                u = math.sqrt(max(0.0, cap / cap_max))
                u_new = 1.0 + (u - 1.0) * math.exp(-5.0 * dt / tau_sec)
                cap = cap_max * (u_new * u_new)
                t_cur = t_next

            cap -= drain
            if cap > cap_max:
                cap = cap_max
            if cap < 0.0:
                depleted_at = t_cur
                break
            if cap < min_cap_seen:
                min_cap_seen = cap
            if t_cur >= stable_window_start and cap < min_cap_after_window:
                min_cap_after_window = cap

            heapq.heappush(heap, (t_next + period, idx, period, drain))
            steps += 1

        if depleted_at is not None:
            return {
                "cap_capacity": cap_max,
                "cap_recharge_time": tau_sec,
                "peak_recharge_rate": peak_recharge,
                "continuous_drain": continuous_drain,
                "cap_injection": continuous_inject,
                "delta": delta,
                "is_stable": False,
                "equilibrium_pct": 0.0,
                "depletion_time_sec": round(depleted_at, 2),
            }

        eq_pct = (min_cap_after_window / cap_max) * 100.0 if t_cur >= stable_window_start else (min_cap_seen / cap_max) * 100.0
        return {
            "cap_capacity": cap_max,
            "cap_recharge_time": tau_sec,
            "peak_recharge_rate": peak_recharge,
            "continuous_drain": continuous_drain,
            "cap_injection": continuous_inject,
            "delta": delta,
            "is_stable": True,
            "equilibrium_pct": round(max(0.0, min(100.0, eq_pct)), 1),
            "depletion_time_sec": None,
        }

    # ------------------------------------------------------------------
    # Complete Fit Evaluation
    # ------------------------------------------------------------------
    def calculate(self) -> Dict[str, Any]:
        ship = self.ship

        # --- Engineering & Resources ---
        cpu_output = ship.get_attr(ATTR_CPU_OUTPUT)
        pg_output = ship.get_attr(ATTR_POWER_OUTPUT)
        cal_output = ship.get_attr(ATTR_UPGRADE_CAPACITY)

        cpu_used = 0.0
        pg_used = 0.0
        cal_used = 0.0
        turret_used = 0
        launcher_used = 0

        for m in self.modules:
            if m.state != "offline":
                cpu_used += m.get_attr(ATTR_CPU)
                pg_used += m.get_attr(ATTR_POWER)
            cal_used += m.get_attr(ATTR_UPGRADE_COST)
            if m.eve_type and self.store.is_turret(m.eve_type.type_id):
                turret_used += 1
            if m.eve_type and self.store.is_launcher(m.eve_type.type_id):
                launcher_used += 1

        turret_max = int(round(ship.get_attr(ATTR_TURRET_SLOTS)))
        launcher_max = int(round(ship.get_attr(ATTR_LAUNCHER_SLOTS)))

        # --- Hitpoints & Resistances ---
        shield_hp = max(0.0, ship.get_attr(ATTR_SHIELD_CAPACITY))
        armor_hp = max(0.0, ship.get_attr(ATTR_ARMOR_HP))
        hull_hp = max(0.0, ship.get_attr(ATTR_HP))

        def _res(attr_id: int) -> float:
            resonance = max(0.001, min(1.0, ship.get_attr(attr_id)))
            return 1.0 - resonance

        shield_res = {
            "em": _res(ATTR_SHIELD_EM_RES),
            "thermal": _res(ATTR_SHIELD_THM_RES),
            "kinetic": _res(ATTR_SHIELD_KIN_RES),
            "explosive": _res(ATTR_SHIELD_EXP_RES),
        }
        armor_res = {
            "em": _res(ATTR_ARMOR_EM_RES),
            "thermal": _res(ATTR_ARMOR_THM_RES),
            "kinetic": _res(ATTR_ARMOR_KIN_RES),
            "explosive": _res(ATTR_ARMOR_EXP_RES),
        }
        hull_res = {
            "em": _res(ATTR_HULL_EM_RES),
            "thermal": _res(ATTR_HULL_THM_RES),
            "kinetic": _res(ATTR_HULL_KIN_RES),
            "explosive": _res(ATTR_HULL_EXP_RES),
        }

        def _layer_ehp(hp: float, res: Dict[str, float]) -> float:
            avg_res = sum(1.0 - res[k] for k in ("em", "thermal", "kinetic", "explosive")) / 4.0
            return hp / max(avg_res, 0.0001)

        shield_ehp = _layer_ehp(shield_hp, shield_res)
        armor_ehp = _layer_ehp(armor_hp, armor_res)
        hull_ehp = _layer_ehp(hull_hp, hull_res)
        omni_ehp = shield_ehp + armor_ehp + hull_ehp

        ehp_by_dmg = {
            dt: (
                shield_hp / max(1.0 - shield_res[dt], 0.0001)
                + armor_hp / max(1.0 - armor_res[dt], 0.0001)
                + hull_hp / max(1.0 - hull_res[dt], 0.0001)
            )
            for dt in ("em", "thermal", "kinetic", "explosive")
        }
        lowest_ehp = min(ehp_by_dmg.values())

        # --- Tank: Passive Shield Regen & Active Reps ---
        shield_recharge_s = max(0.1, ship.get_attr(ATTR_SHIELD_RECHARGE_RATE) / 1000.0)
        passive_shield_hps = (2.5 * shield_hp) / shield_recharge_s if shield_hp > 0 else 0.0
        shield_avg_res = sum(1.0 - shield_res[k] for k in ("em", "thermal", "kinetic", "explosive")) / 4.0
        armor_avg_res = sum(1.0 - armor_res[k] for k in ("em", "thermal", "kinetic", "explosive")) / 4.0
        passive_shield_ehps = passive_shield_hps / max(shield_avg_res, 0.0001)

        active_shield_hps = 0.0
        active_armor_hps = 0.0
        for m in self.modules:
            if m.state not in ("active", "overheated"):
                continue
            if m.has_effect(EFF_SHIELD_BOOSTING) or m.has_effect(EFF_FUELED_SHIELD_BOOSTING):
                amt = m.get_attr(ATTR_SHIELD_BONUS)
                dur_s = m.get_attr(ATTR_DURATION) / 1000.0
                if amt > 0 and dur_s > 0:
                    active_shield_hps += amt / dur_s
            if m.has_effect(EFF_ARMOR_REPAIR) or m.has_effect(EFF_FUELED_ARMOR_REPAIR):
                amt = m.get_attr(ATTR_ARMOR_DAMAGE_AMOUNT)
                dur_s = m.get_attr(ATTR_DURATION) / 1000.0
                if m.has_effect(EFF_FUELED_ARMOR_REPAIR) and m.other is not None:
                    mult = m.get_attr(ATTR_CHARGED_ARMOR_DMG_MULT)
                    if mult > 0:
                        amt *= mult
                if amt > 0 and dur_s > 0:
                    active_armor_hps += amt / dur_s

        active_shield_ehps = active_shield_hps / max(shield_avg_res, 0.0001)
        active_armor_ehps = active_armor_hps / max(armor_avg_res, 0.0001)
        total_tank_ehps = passive_shield_ehps + active_shield_ehps + active_armor_ehps

        # --- Offense: Turrets & Missiles ---
        turret_dps = 0.0
        turret_volley = 0.0
        missile_dps = 0.0
        missile_volley = 0.0
        module_summaries: List[Dict[str, Any]] = []

        for m in self.modules:
            tid = m.eve_type.type_id if m.eve_type else 0
            slot = self.store.get_slot_type(tid) or ""
            m_cpu = m.get_attr(ATTR_CPU) if m.state != "offline" else 0.0
            m_pg = m.get_attr(ATTR_POWER) if m.state != "offline" else 0.0
            m_cal = m.get_attr(ATTR_UPGRADE_COST)
            m_cap = m.get_attr(ATTR_CAP_NEED)
            m_dur = (m.get_attr(ATTR_DURATION) or m.get_attr(ATTR_SPEED)) / 1000.0
            m_dps = 0.0
            m_volley = 0.0
            m_opt_km = m.get_attr(ATTR_MAX_RANGE) / 1000.0
            m_fall_km = m.get_attr(ATTR_FALLOFF) / 1000.0
            m_track = m.get_attr(ATTR_TRACKING_SPEED)

            if m.state in ("active", "overheated") and m.other is not None:
                c = m.other
                dmg_sum = (
                    c.get_attr(ATTR_EM_DMG)
                    + c.get_attr(ATTR_THM_DMG)
                    + c.get_attr(ATTR_KIN_DMG)
                    + c.get_attr(ATTR_EXP_DMG)
                )
                cycle_s = m.get_attr(ATTR_SPEED) / 1000.0
                if dmg_sum > 0 and cycle_s > 0:
                    if self.store.is_turret(tid):
                        dmg_mult = m.get_attr(ATTR_DAMAGE_MULT) or 1.0
                        m_volley = dmg_sum * dmg_mult
                        m_dps = m_volley / cycle_s
                        turret_volley += m_volley
                        turret_dps += m_dps
                    elif self.store.is_launcher(tid):
                        missile_mult = self.character.get_attr(ATTR_MISSILE_DMG_MULT) or 1.0
                        m_volley = dmg_sum * missile_mult
                        m_dps = m_volley / cycle_s
                        missile_volley += m_volley
                        missile_dps += m_dps
                        # Missile flight range
                        m_vel = c.get_attr(ATTR_MAX_VELOCITY)
                        m_time = c.get_attr(ATTR_EXPLOSION_DELAY) / 1000.0
                        if m_vel > 0 and m_time > 0:
                            m_opt_km = (m_vel * m_time) / 1000.0

            module_summaries.append({
                "name": m.name,
                "type_id": tid,
                "charge": m.other.name if m.other else None,
                "state": m.state,
                "slot": slot,
                "category": self.store.get_group_name(m.group_id),
                "cpu": round(m_cpu, 2),
                "powergrid": round(m_pg, 2),
                "calibration": round(m_cal, 1),
                "cap_need": round(m_cap, 2),
                "duration": round(m_dur, 3),
                "is_active": m.state in ("active", "overheated"),
                "dps": round(m_dps, 2),
                "volley": round(m_volley, 2),
                "optimal_km": round(m_opt_km, 2),
                "falloff_km": round(m_fall_km, 2),
                "tracking": round(m_track, 4),
            })

        # --- Offense: Drones ---
        drone_bw_max = ship.get_attr(ATTR_DRONE_BANDWIDTH)
        drone_bay_max = ship.get_attr(ATTR_DRONE_CAPACITY)
        max_active_drones = int(min(5, max(0, round(self.character.get_attr(353)))))
        if max_active_drones == 0:
            max_active_drones = 5  # Default to 5 active drones when character maxActiveDrones (attr 353) is 0
        drone_bw_used = 0.0
        drone_bay_used = 0.0
        active_drone_count = 0
        drone_dps = 0.0
        drone_volley = 0.0
        active_drones_info: List[Dict[str, Any]] = []

        for d_ent, count, req_active in self.drones:
            vol = d_ent.eve_type.volume if d_ent.eve_type else 5.0
            bw = d_ent.get_attr(ATTR_DRONE_BANDWIDTH_USED)
            drone_bay_used += vol * count

            dmg_sum = (
                d_ent.get_attr(ATTR_EM_DMG)
                + d_ent.get_attr(ATTR_THM_DMG)
                + d_ent.get_attr(ATTR_KIN_DMG)
                + d_ent.get_attr(ATTR_EXP_DMG)
            )
            dmg_mult = d_ent.get_attr(ATTR_DAMAGE_MULT) or 1.0
            cycle_s = max(0.1, d_ent.get_attr(ATTR_SPEED) / 1000.0)
            per_volley = dmg_sum * dmg_mult
            per_dps = per_volley / cycle_s if dmg_sum > 0 else 0.0

            to_launch = count if req_active is None else min(count, req_active)
            launched = 0
            for _ in range(to_launch):
                if active_drone_count < max_active_drones and (drone_bw_used + bw) <= drone_bw_max + 0.01:
                    active_drone_count += 1
                    drone_bw_used += bw
                    drone_dps += per_dps
                    drone_volley += per_volley
                    launched += 1
            if launched > 0:
                active_drones_info.append({
                    "name": d_ent.name,
                    "count": launched,
                    "dps": round(per_dps * launched, 2),
                    "bandwidth": bw * launched,
                })

        total_dps = turret_dps + missile_dps + drone_dps
        total_volley = turret_volley + missile_volley + drone_volley

        # --- Capacitor Simulation ---
        cap_sim = self._simulate_capacitor()

        # --- Mobility & Navigation ---
        total_mass = max(1.0, ship.get_attr(ATTR_MASS))
        total_agility = max(0.0, ship.get_attr(ATTR_AGILITY))
        align_time = -math.log(0.25) * total_mass * total_agility * 1e-6
        cold_speed = max(0.0, ship.get_attr(ATTR_MAX_VELOCITY))

        # Apply active propulsion (AB / MWD) formula:
        # max_speed = cold_speed * (1 + (speedFactor / 100) * (speedBoostFactor / total_mass))
        max_speed = cold_speed
        for m in self.modules:
            if m.state not in ("active", "overheated"):
                continue
            if m.has_effect(EFF_MWD) or m.has_effect(EFF_AB):
                sf = m.get_attr(ATTR_SPEED_FACTOR)
                thrust = m.get_attr(ATTR_SPEED_BOOST_FACTOR)
                if sf > 0 and thrust > 0:
                    max_speed = cold_speed * (1.0 + (sf / 100.0) * (thrust / total_mass))

        base_warp = ship.get_attr(ATTR_BASE_WARP_SPEED) or 1.0
        warp_mult = ship.get_attr(ATTR_WARP_SPEED_MULT) or 1.0
        warp_speed = base_warp * warp_mult
        sig_radius = ship.get_attr(ATTR_SIG_RADIUS)

        # --- Targeting & Sensors ---
        lock_range_km = ship.get_attr(ATTR_MAX_TARGET_RANGE) / 1000.0
        scan_res = ship.get_attr(ATTR_SCAN_RESOLUTION)
        max_targets = int(
            min(
                round(ship.get_attr(ATTR_MAX_LOCKED_TARGETS)),
                round(self.character.get_attr(ATTR_MAX_LOCKED_TARGETS)),
            )
        )
        sensors = {
            "Radar": ship.get_attr(ATTR_SCAN_RADAR),
            "Ladar": ship.get_attr(ATTR_SCAN_LADAR),
            "Magnetometric": ship.get_attr(ATTR_SCAN_MAGNETOMETRIC),
            "Gravimetric": ship.get_attr(ATTR_SCAN_GRAVIMETRIC),
        }
        sensor_type, sensor_strength = max(sensors.items(), key=lambda kv: kv[1])

        return {
            "hull_name": self.ship_type.name,
            "type_id": self.ship_type.type_id,
            "ship_class": self.store.get_group_name(self.ship_type.group_id),
            # Slots (includes T3C subsystem slot modifiers)
            "high_slots": int(round(ship.get_attr(ATTR_HI_SLOTS))),
            "mid_slots": int(round(ship.get_attr(ATTR_MED_SLOTS))),
            "low_slots": int(round(ship.get_attr(ATTR_LOW_SLOTS))),
            "rig_slots": int(round(ship.get_attr(ATTR_RIG_SLOTS))),
            "subsystem_slots": int(round(ship.get_attr(ATTR_SUBSYSTEM_SLOTS))),
            "turret_used": turret_used,
            "turret_max": turret_max,
            "launcher_used": launcher_used,
            "launcher_max": launcher_max,
            # Resources
            "cpu_output": cpu_output,
            "cpu_used": cpu_used,
            "cpu_pct": (cpu_used / max(cpu_output, 0.001)) * 100.0,
            "cpu_ok": cpu_used <= cpu_output + 0.05,
            "pg_output": pg_output,
            "pg_used": pg_used,
            "pg_pct": (pg_used / max(pg_output, 0.001)) * 100.0,
            "pg_ok": pg_used <= pg_output + 0.05,
            "cal_output": cal_output,
            "cal_used": cal_used,
            "cal_ok": cal_used <= cal_output + 0.05,
            # Defense
            "shield": shield_hp,
            "armor": armor_hp,
            "hull": hull_hp,
            "shield_hp": shield_hp,
            "armor_hp": armor_hp,
            "hull_hp": hull_hp,
            "shield_ehp": shield_ehp,
            "armor_ehp": armor_ehp,
            "hull_ehp": hull_ehp,
            "ehp": omni_ehp,
            "omni_ehp": omni_ehp,
            "lowest_ehp": lowest_ehp,
            "shield_resists": shield_res,
            "armor_resists": armor_res,
            "hull_resists": hull_res,
            "passive_shield_hps": round(passive_shield_hps, 2),
            "passive_shield_ehps": round(passive_shield_ehps, 2),
            "active_shield_hps": round(active_shield_hps, 2),
            "active_shield_ehps": round(active_shield_ehps, 2),
            "active_armor_hps": round(active_armor_hps, 2),
            "active_armor_ehps": round(active_armor_ehps, 2),
            "total_tank_ehps": round(total_tank_ehps, 2),
            # Offense
            "turret_dps": round(turret_dps, 2),
            "turret_volley": round(turret_volley, 2),
            "missile_dps": round(missile_dps, 2),
            "missile_volley": round(missile_volley, 2),
            "drone_dps": round(drone_dps, 2),
            "drone_volley": round(drone_volley, 2),
            "total_dps": round(total_dps, 2),
            "total_volley": round(total_volley, 2),
            "drones": {
                "active_drones_count": active_drone_count,
                "active_drones": active_drones_info,
                "used_bandwidth": drone_bw_used,
                "max_bandwidth": drone_bw_max,
                "bandwidth_ok": drone_bw_used <= drone_bw_max + 0.01,
                "total_drone_dps": round(drone_dps, 2),
                "bay_used_m3": round(drone_bay_used, 1),
                "bay_capacity_m3": drone_bay_max,
                "bay_ok": drone_bay_used <= drone_bay_max + 0.01,
            },
            # Capacitor
            "capacitor": cap_sim["cap_capacity"],
            "cap_recharge": cap_sim["cap_recharge_time"],
            "cap_sim": cap_sim,
            "cap_stable": cap_sim["is_stable"],
            "cap_time_sec": cap_sim["depletion_time_sec"],
            # Mobility
            "mobility": {
                "total_mass": total_mass,
                "total_agility": total_agility,
                "align_time": align_time,
                "cold_speed": cold_speed,
                "max_speed": max_speed,
                "warp_speed": warp_speed,
                "signature_radius": sig_radius,
            },
            "align_time": align_time,
            "cold_velocity": cold_speed,
            "max_velocity": max_speed,
            "warp_speed": warp_speed,
            "signature_radius": sig_radius,
            # Targeting
            "targeting": {
                "lock_range_km": round(lock_range_km, 2),
                "scan_resolution": round(scan_res, 1),
                "max_locked_targets": max_targets,
                "sensor_type": sensor_type,
                "sensor_strength": round(sensor_strength, 1),
            },
            # Per-module breakdown
            "modules": module_summaries,
            "unknown_items": list(self.unknown_items),
        }
