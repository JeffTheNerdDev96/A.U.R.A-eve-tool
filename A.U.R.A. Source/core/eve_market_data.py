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
Canonical EVE Online Market Price Baselines, Reprocessing Tables & Hauling Logistics.
Provides 100% offline valuation indices and mineral refining calculations.
"""
from __future__ import annotations

import math
from typing import Dict, Optional, Tuple

# Baseline Mineral Prices (ISK per unit — refreshed 2026 Jita 4-4 offline baseline)
MINERAL_PRICES: Dict[str, float] = {
    "Tritanium": 3.88,
    "Pyerite": 15.90,
    "Mexallon": 56.50,
    "Isogen": 198.00,
    "Nocxium": 720.00,
    "Zydrine": 990.00,
    "Megacyte": 2055.00,
    "Morphite": 18350.00,
}

# Standard Ore Reprocessing Batches (per 100 units of compressed/uncompressed ore)
# Mineral breakdown: {Tritanium, Pyerite, Mexallon, Isogen, Nocxium, Zydrine, Megacyte, Morphite}
ORE_REPROCESSING_TABLE: Dict[str, Dict[str, int]] = {
    "Veldspar": {"Tritanium": 415},
    "Concentrated Veldspar": {"Tritanium": 436},
    "Dense Veldspar": {"Tritanium": 457},
    "Scordite": {"Tritanium": 346, "Pyerite": 173},
    "Condensed Scordite": {"Tritanium": 363, "Pyerite": 182},
    "Glossy Scordite": {"Tritanium": 381, "Pyerite": 190},
    "Pyroxeres": {"Tritanium": 351, "Pyerite": 26, "Mexallon": 50, "Nocxium": 5},
    "Solid Pyroxeres": {"Tritanium": 369, "Pyerite": 27, "Mexallon": 53, "Nocxium": 5},
    "Viscous Pyroxeres": {"Tritanium": 386, "Pyerite": 29, "Mexallon": 55, "Nocxium": 6},
    "Plagioclase": {"Tritanium": 107, "Pyerite": 213, "Mexallon": 107},
    "Azure Plagioclase": {"Tritanium": 112, "Pyerite": 224, "Mexallon": 112},
    "Rich Plagioclase": {"Tritanium": 118, "Pyerite": 234, "Mexallon": 118},
    "Omber": {"Tritanium": 85, "Pyerite": 34, "Isogen": 85},
    "Silvery Omber": {"Tritanium": 89, "Pyerite": 36, "Isogen": 89},
    "Golden Omber": {"Tritanium": 94, "Pyerite": 37, "Isogen": 94},
    "Kernite": {"Tritanium": 134, "Mexallon": 267, "Isogen": 134},
    "Luminous Kernite": {"Tritanium": 141, "Mexallon": 280, "Isogen": 141},
    "Fiery Kernite": {"Tritanium": 147, "Mexallon": 294, "Isogen": 147},
    "Jaspet": {"Tritanium": 72, "Pyerite": 121, "Mexallon": 144, "Nocxium": 72, "Zydrine": 8},
    "Pure Jaspet": {"Tritanium": 76, "Pyerite": 127, "Mexallon": 151, "Nocxium": 76, "Zydrine": 8},
    "Pristine Jaspet": {"Tritanium": 79, "Pyerite": 133, "Mexallon": 158, "Nocxium": 79, "Zydrine": 9},
    "Hemorphite": {"Tritanium": 190, "Isogen": 175, "Nocxium": 70, "Zydrine": 15},
    "Vivid Hemorphite": {"Tritanium": 200, "Isogen": 184, "Nocxium": 74, "Zydrine": 16},
    "Radiant Hemorphite": {"Tritanium": 209, "Isogen": 193, "Nocxium": 77, "Zydrine": 17},
    "Hedbergite": {"Pyerite": 270, "Isogen": 190, "Nocxium": 95, "Zydrine": 19},
    "Vitric Hedbergite": {"Pyerite": 284, "Isogen": 200, "Nocxium": 100, "Zydrine": 20},
    "Glazed Hedbergite": {"Pyerite": 297, "Isogen": 209, "Nocxium": 105, "Zydrine": 21},
    "Gneiss": {"Tritanium": 170, "Mexallon": 170, "Isogen": 340, "Zydrine": 34},
    "Iridescent Gneiss": {"Tritanium": 179, "Mexallon": 179, "Isogen": 357, "Zydrine": 36},
    "Prismatic Gneiss": {"Tritanium": 187, "Mexallon": 187, "Isogen": 374, "Zydrine": 37},
    "Dark Ochre": {"Tritanium": 250, "Isogen": 500, "Nocxium": 250},
    "Onyx Ochre": {"Tritanium": 263, "Isogen": 525, "Nocxium": 263},
    "Obsidian Ochre": {"Tritanium": 275, "Isogen": 550, "Nocxium": 275},
    "Spodumain": {"Tritanium": 4800, "Pyerite": 960, "Mexallon": 160, "Isogen": 80},
    "Bright Spodumain": {"Tritanium": 5040, "Pyerite": 1008, "Mexallon": 168, "Isogen": 84},
    "Gleaming Spodumain": {"Tritanium": 5280, "Pyerite": 1056, "Mexallon": 176, "Isogen": 88},
    "Crokite": {"Tritanium": 380, "Nocxium": 380, "Zydrine": 190},
    "Sharp Crokite": {"Tritanium": 399, "Nocxium": 399, "Zydrine": 200},
    "Crystalline Crokite": {"Tritanium": 418, "Nocxium": 418, "Zydrine": 209},
    "Bistot": {"Pyerite": 600, "Zydrine": 240, "Megacyte": 120},
    "Triclinic Bistot": {"Pyerite": 630, "Zydrine": 252, "Megacyte": 126},
    "Monoclinic Bistot": {"Pyerite": 660, "Zydrine": 264, "Megacyte": 132},
    "Arkonor": {"Tritanium": 880, "Zydrine": 160, "Megacyte": 320},
    "Crimson Arkonor": {"Tritanium": 924, "Zydrine": 168, "Megacyte": 336},
    "Prime Arkonor": {"Tritanium": 968, "Zydrine": 176, "Megacyte": 352},
    "Mercoxit": {"Morphite": 300},
    "Magma Mercoxit": {"Morphite": 315},
    "Vitreous Mercoxit": {"Morphite": 330},
}

_SORTED_ORE_KEYS: Tuple[str, ...] = tuple(sorted(ORE_REPROCESSING_TABLE.keys(), key=len, reverse=True))

# Baseline Commodity & Common Asset Prices (Sample representation of popular hulls/modules/materials)
BASELINE_ITEM_PRICES: Dict[str, float] = {
    # Popular Ships
    "Rifter": 450_000.0,
    "Merlin": 440_000.0,
    "Tristan": 460_000.0,
    "Incursus": 450_000.0,
    "Dramiel": 65_000_000.0,
    "Cynabal": 185_000_000.0,
    "Machariel": 490_000_000.0,
    "Sabre": 75_000_000.0,
    "Eris": 68_000_000.0,
    "Flycatcher": 70_000_000.0,
    "Heretic": 72_000_000.0,
    "Loki": 240_000_000.0,
    "Tengu": 235_000_000.0,
    "Legion": 230_000_000.0,
    "Proteus": 225_000_000.0,
    "Gila": 260_000_000.0,
    "Orthrus": 280_000_000.0,
    "Ishtar": 210_000_000.0,
    "Cerberus": 205_000_000.0,
    "Vagabond": 215_000_000.0,
    "Zealot": 220_000_000.0,
    "Hulk": 340_000_000.0,
    "Skiff": 320_000_000.0,
    "Mackinaw": 330_000_000.0,
    "Rorqual": 2_800_000_000.0,
    "Revelation": 4_200_000_000.0,
    "Naglfar": 4_400_000_000.0,
    "Moros": 4_100_000_000.0,
    "Phoenix": 4_300_000_000.0,
    
    # Common Modules
    "Damage Control II": 1_250_000.0,
    "Assault Damage Control II": 18_500_000.0,
    "1600mm Steel Plates II": 2_800_000.0,
    "Large Shield Extender II": 1_450_000.0,
    "Warp Disruptor II": 1_100_000.0,
    "Warp Scrambler II": 950_000.0,
    "Stasis Webifier II": 1_200_000.0,
    "500MN Microwarpdrive II": 14_500_000.0,
    "50MN Microwarpdrive II": 1_850_000.0,
    "5MN Microwarpdrive II": 420_000.0,
    "Heavy Missile Launcher II": 1_600_000.0,
    "425mm AutoCannon II": 1_350_000.0,
    "Mega Pulse Laser II": 2_400_000.0,
    "Heavy Neutron Blaster II": 2_100_000.0,

    # Raw Ores (Refining & Cargo Baselines — aligned to 2026 mineral parity)
    "Veldspar": 14.5,
    "Concentrated Veldspar": 15.2,
    "Dense Veldspar": 16.0,
    "Scordite": 36.8,
    "Condensed Scordite": 38.7,
    "Glossy Scordite": 40.5,
    "Pyroxeres": 73.8,
    "Solid Pyroxeres": 77.5,
    "Viscous Pyroxeres": 81.2,
    "Plagioclase": 88.6,
    "Azure Plagioclase": 93.1,
    "Rich Plagioclase": 97.5,
    "Omber": 159.3,
    "Silvery Omber": 167.3,
    "Golden Omber": 175.2,
    "Kernite": 379.2,
    "Luminous Kernite": 398.2,
    "Fiery Kernite": 417.1,
    "Jaspet": 630.8,
    "Pure Jaspet": 662.3,
    "Pristine Jaspet": 693.9,
    "Hemorphite": 905.7,
    "Vivid Hemorphite": 951.0,
    "Radiant Hemorphite": 996.3,
    "Hedbergite": 1162.1,
    "Vitric Hedbergite": 1220.2,
    "Glazed Hedbergite": 1278.3,
    "Gneiss": 999.2,
    "Iridescent Gneiss": 1049.2,
    "Prismatic Gneiss": 1099.1,
    "Dark Ochre": 2519.7,
    "Onyx Ochre": 2645.7,
    "Obsidian Ochre": 2771.7,
    "Spodumain": 530.5,
    "Bright Spodumain": 557.0,
    "Gleaming Spodumain": 583.6,
    "Crokite": 4169.3,
    "Sharp Crokite": 4377.8,
    "Crystalline Crokite": 4586.2,
    "Bistot": 4443.7,
    "Triclinic Bistot": 4665.9,
    "Monoclinic Bistot": 4888.1,
    "Arkonor": 7374.7,
    "Crimson Arkonor": 7743.4,
    "Prime Arkonor": 8112.2,
    "Mercoxit": 49545.0,
    "Magma Mercoxit": 52022.0,
    "Vitreous Mercoxit": 54500.0,

    # PLEX & Premium Trade Goods (2026 baseline)
    "PLEX": 5_650_000.0,
    "Large Skill Injector": 910_000_000.0,
    "Small Skill Injector": 185_000_000.0,
    "Skill Extractor": 540_000_000.0,

    # Exploration & Probes
    "Core Scanner Probe I": 10_000.0,
    "Core Probe Launcher I": 50_000.0,
    "Expanded Probe Launcher I": 65_000.0,
    "Combat Scanner Probe I": 15_000.0,
    "Sisters Core Scanner Probe": 500_000.0,
    "Sisters Core Probe Launcher": 35_000_000.0,

    # Salvage & Exploration
    "Alloyed Tritanium Bar": 18_000.0,
    "Armor Plates": 35_000.0,
    "Burned Logic Circuit": 42_000.0,
    "Charred Micro Circuit": 38_000.0,
    "Contaminated Lore": 85_000.0,
    "Enhanced Ward Console": 180_000.0,
    "Intact Armor Plates": 4_200_000.0,
    "Logic Circuit": 12_000.0,
    "Micro Circuit": 14_000.0,
    "Power Circuit": 11_000.0,
    "Single-crystal Superalloy I-beam": 95_000.0,
    "Tripped Power Circuit": 28_000.0,
}

# Hauling Ship Classes & Effective Cargo Capacities (m3) - sorted ascending by capacity
HAULER_CAPACITIES = [
    ("Blockade Runner (Prorator, Crane)", 12_000),
    ("Standard Industrial (Tayra, Mammoth)", 35_000),
    ("Deep Space Transport (Occator, Bustard)", 62_500),
    ("Orca (Ore Hold + Fleet Hangar)", 250_000),
    ("Jump Freighter (Anshar, Nomad)", 380_000),
    ("Standard Freighter (Fenrir, Charon)", 880_000),
    ("Bowhead (Ship Maintenance Array)", 1_300_000),
]

_LOWER_BASELINE_ITEM_PRICES = {k.lower(): v for k, v in BASELINE_ITEM_PRICES.items()}
_LOWER_MINERAL_PRICES = {k.lower(): v for k, v in MINERAL_PRICES.items()}


def lookup_market_price(item_name: str) -> float:
    """Return estimated baseline price in ISK for a given item name."""
    clean = item_name.strip()
    if clean in MINERAL_PRICES:
        return MINERAL_PRICES[clean]
    if clean in BASELINE_ITEM_PRICES:
        return BASELINE_ITEM_PRICES[clean]
    
    # Check lowercase exact matches in O(1)
    lower = clean.lower()
    if lower in _LOWER_MINERAL_PRICES:
        return _LOWER_MINERAL_PRICES[lower]
    if lower in _LOWER_BASELINE_ITEM_PRICES:
        return _LOWER_BASELINE_ITEM_PRICES[lower]

    # Fallback heuristic based on module tiers
    lower = clean.lower()
    if "officer" in lower or "estamel" in lower or "cormack" in lower or "brynn" in lower:
        return 2_500_000_000.0
    if (
        "deadspace" in lower
        or any(t in lower for t in ("-type", "pith", "gist", "centus", "centum", "corpus", "corpum", "coreli", "corelum"))
    ):
        return 180_000_000.0
    if "faction" in lower or any(
        f in lower
        for f in (
            "federation navy",
            "caldari navy",
            "imperial navy",
            "republic fleet",
            "dark blood",
            "shadow serpentis",
            "dread guristas",
            "true sansha",
            "domination",
            "thukker",
            "sisters ",
            "veles ",
            "syndicate ",
            "synchronizer",
        )
    ):
        return 45_000_000.0
    if " ii" in lower:
        return 2_500_000.0
    
    return 100_000.0  # Conservative default


def _get_base_ore_yield(ore_name: str) -> Optional[Dict[str, int]]:
    """Retrieve base mineral yield dict for an ore, handling compression prefixes and length-sorted matching."""
    clean_ore = ore_name.strip() if ore_name else ""
    if not clean_ore:
        return None

    # Exact match first
    base_yield = ORE_REPROCESSING_TABLE.get(clean_ore)
    if base_yield:
        return base_yield

    # Case-insensitive exact match
    clean_lower = clean_ore.lower()
    for k, v in ORE_REPROCESSING_TABLE.items():
        if k.lower() == clean_lower:
            return v

    # Strip compression prefix if present for direct match
    for pfx in ("batch compressed ", "compressed "):
        if clean_lower.startswith(pfx):
            candidate = clean_ore[len(pfx):].strip()
            if candidate in ORE_REPROCESSING_TABLE:
                return ORE_REPROCESSING_TABLE[candidate]
            cand_lower = candidate.lower()
            for k, v in ORE_REPROCESSING_TABLE.items():
                if k.lower() == cand_lower:
                    return v

    # Partial match with candidate keys sorted by length descending
    for k in _SORTED_ORE_KEYS:
        if k.lower() in clean_lower or k in clean_ore:
            return ORE_REPROCESSING_TABLE[k]

    return None


def reprocess_ore(ore_name: str, yield_pct: float = 1.0) -> Dict[str, int]:
    """
    Compute mineral yield for 100 units (1 batch) of ore.
    Matches exact keys first; for partial matching, sorts candidate keys by length descending
    so enhanced variants ('Compressed Concentrated Veldspar') match their specific entry before base ore ('Veldspar').
    """
    base_yield = _get_base_ore_yield(ore_name)
    if not base_yield:
        return {}

    eff = max(0.0, min(1.0, float(yield_pct)))
    yields: Dict[str, int] = {}
    for mineral, base_amount in base_yield.items():
        min_yield = math.floor(base_amount * eff)
        if min_yield > 0:
            yields[mineral] = min_yield

    return yields


def calculate_reprocessing_yield(
    ore_name: str,
    units: int,
    efficiency_pct: float = 0.55,
    tax_pct: float = 0.05,
) -> Dict[str, int]:
    """
    Compute mineral yield for a batch of ore.
    Formula: output = floor(base_minerals * batches * (efficiency * (1 - tax)))
    Matches exact keys first; for partial matching, sorts candidate keys by length descending.
    """
    base_yield = _get_base_ore_yield(ore_name)
    if not base_yield:
        return {}

    batches = units / 100.0
    effective_mult = max(0.0, min(1.0, efficiency_pct * (1.0 - tax_pct)))

    yields: Dict[str, int] = {}
    for mineral, base_amount in base_yield.items():
        min_yield = math.floor(base_amount * batches * effective_mult)
        if min_yield > 0:
            yields[mineral] = min_yield

    return yields


def recommend_hauler(total_volume_m3: float) -> Tuple[str, int]:
    """Recommend the most agile general-cargo hauler that fits the required volume.

    Bowhead capacity in this table is a Ship Maintenance Array for assembled
    hulls, not a cargo hold, so it is excluded from bulk-volume selection.
    Volumes above one freighter are reported as freighter trips.
    """
    cargo_haulers = [(name, cap) for name, cap in HAULER_CAPACITIES if "Ship Maintenance" not in name]
    for name, cap in cargo_haulers:
        if total_volume_m3 <= cap:
            return name, cap
    freighter_name, freighter_cap = cargo_haulers[-1]
    trips = math.ceil(total_volume_m3 / freighter_cap) if freighter_cap > 0 else 1
    return f"{freighter_name} ({trips} trips needed)", freighter_cap
