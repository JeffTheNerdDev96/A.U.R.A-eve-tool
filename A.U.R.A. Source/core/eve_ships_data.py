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
Canonical EVE Online Ship Profiles & Equinox/Crimson Harvest Dossiers for A.U.R.A.
EXACT_SHIP_PROFILES is populated directly from the official CCP EVE Online
Static Data Export (data/eve_dogma.sqlite) with zero estimated values.
"""
from typing import Dict, Any

NEW_SHIP_DOSSIERS: Dict[str, Dict[str, Any]] = {
    'Akoman': {
        'class': 'Attack Battlecruiser',
        'faction': 'Blood Raiders',
        'role': 'Pirate Attack Battlecruiser / Heavy Turret Brawler',
        'threat': 'THREAT_PIRATE',
        'tank': 'Armor Buffer / Active',
        'speed': 'Fast (220 m/s)',
        'optimal_range': '15-50 km (Large Energy Turrets)',
        'tactics': 'Blood Raider Attack Battlecruiser introduced in the Crimson Harvest (October 6, 2026 update). Mounts battleship-sized Large Energy Turrets with massive damage and powergrid role bonuses. Combines extreme Nosferatu drain and range with long-distance stasis webbing to pin and disintegrate hostile vessels.',
        'high_slots': 6,
        'mid_slots': 4,
        'low_slots': 7,
        'rig_slots': 3,
        'turret_hardpoints': 4,
        'launcher_hardpoints': 0,
        'weapon_type': 'Large Energy Turret (Mega Pulse / Tachyon Beam)',
        'bonuses': ['125% Large Energy Turret damage', '95% Powergrid reduction for Large Energy Turrets', '50% CPU reduction for Large Energy Turrets', '50% Capacitor activation cost reduction for Large Energy Turrets', 'Role: Blood Raider Energy Nosferatu drain amount and operational range', 'Role: Stasis Webifier operational range'],
        'pre_rendered_dossier': '• Vessel: Akoman [Attack Battlecruiser | Blood Raiders]\n  - Combat Role: Pirate Attack Battlecruiser / Heavy Turret Brawler\n  - Weapon System: Large Energy Turret (Mega Pulse / Tachyon Beam)\n  - Slot Layout: Highs: 6 | Mids: 4 | Lows: 7 | Rigs: 3 (Turrets: 4 | Launchers: 0)\n  - Key Bonuses: 125% Large Turret damage | 95% PG reduction | 50% CPU/Cap reduction | Nosferatu drain & range | Web range\n  - Defense Profile: Armor Buffer / Active | Speed: Fast (220 m/s base)\n  - Weapon Optimal: 15-50 km (Large Energy Turrets)\n  - Tactical Counter-Play: Battleship-grade turrets on a battlecruiser frame with Blood Raider neut/nos leech and web range. Get under tracking with high angular velocity or engage outside web projection envelope.',
    },
    'Squall': {
        'class': 'Industrial',
        'faction': 'Upwell Consortium',
        'role': 'Upwell Transport Ship / Planetary & Resource Hauler',
        'threat': 'THREAT_HAULER',
        'tank': 'Shield Buffer',
        'speed': 'Moderate (165 m/s)',
        'optimal_range': 'Non-Combat / Defensive Launchers',
        'tactics': 'Equinox Upwell industrial hauler engineered for sovereign infrastructure upgrades, moon materials, and planetary logistics. Fast warp acceleration.',
        'high_slots': 2,
        'mid_slots': 4,
        'low_slots': 4,
        'rig_slots': 3,
        'turret_hardpoints': 0,
        'launcher_hardpoints': 2,
        'weapon_type': 'Light Missiles / Defensive Launchers',
        'bonuses': ['5% Ship Agility per level', '10% Ship Max Velocity per level', '10% Shield HP per level', 'Role: Specialized Upwell Infrastructure & Resource Hold'],
        'pre_rendered_dossier': '• Vessel: Squall [Industrial | Upwell Consortium]\n  - Combat Role: Upwell Transport Ship / Planetary & Resource Hauler\n  - Weapon System: Defensive Light Missiles\n  - Slot Layout: Highs: 2 | Mids: 4 | Lows: 4 | Rigs: 3 (Turrets: 0 | Launchers: 2)\n  - Key Bonuses: 5% Agility per lvl | 10% Velocity per lvl | 10% Shield HP per lvl | Specialized Upwell Hold\n  - Defense Profile: Shield Buffer | Speed: Moderate (165 m/s)\n  - Weapon Optimal: Defensive\n  - Tactical Counter-Play: Upwell T1 industrial hauler. Fragile under focused tackle; catch on warp-in or gate camp.',
    },
    'Deluge': {
        'class': 'Deep Space Transport',
        'faction': 'Upwell Consortium',
        'role': 'Upwell Deep Space Transport (DST)',
        'threat': 'THREAT_HAULER',
        'tank': 'Active Shield Buffer (+2 Warp Core Strength)',
        'speed': 'Moderate (130 m/s)',
        'optimal_range': 'Non-Combat / Defensive',
        'tactics': 'Tech 2 Upwell transport designed for hostile space transit. Innate +2 warp core strength, massive overheated shield resistance bonus, and fleet hangar for sovereign resources.',
        'high_slots': 2,
        'mid_slots': 5,
        'low_slots': 4,
        'rig_slots': 2,
        'turret_hardpoints': 0,
        'launcher_hardpoints': 1,
        'weapon_type': 'Defensive Launchers',
        'bonuses': ['+2 Warp Core Strength role bonus', '20% Shield Resistance per level when overheated', '5% Shield HP per level', 'Role: Fleet Hangar & Equinox Sov Resource Hold'],
        'pre_rendered_dossier': '• Vessel: Deluge [Deep Space Transport | Upwell Consortium]\n  - Combat Role: Upwell Deep Space Transport (DST)\n  - Weapon System: Defensive Launchers\n  - Slot Layout: Highs: 2 | Mids: 5 | Lows: 4 | Rigs: 2 (Turrets: 0 | Launchers: 1)\n  - Key Bonuses: +2 Warp Core Strength | 20% Overheat Shield Resistance | Specialized Upwell Resource Hold\n  - Defense Profile: Active Shield Buffer | Speed: Moderate (130 m/s)\n  - Weapon Optimal: Non-Combat\n  - Tactical Counter-Play: Tough DST tank with +2 warp core strength. Requires at least 3 points of disruption (scram + point) and heavy burst DPS to break overheated shield tank.',
    },
    'Torrent': {
        'class': 'Blockade Runner',
        'faction': 'Upwell Consortium',
        'role': 'Upwell Blockade Runner / Covert Transport',
        'threat': 'THREAT_COVERT',
        'tank': 'Passive Shield / Speed',
        'speed': 'Fast (215 m/s)',
        'optimal_range': 'Non-Combat / Cloak',
        'tactics': 'Tech 2 Upwell covert transport capable of fitting Covert Ops Cloaking Device II and warping cloaked. Immune to cargo scanners.',
        'high_slots': 2,
        'mid_slots': 4,
        'low_slots': 4,
        'rig_slots': 2,
        'turret_hardpoints': 0,
        'launcher_hardpoints': 0,
        'weapon_type': 'None (Covert Cloak Transit)',
        'bonuses': ['Can fit Covert Ops Cloaking Device II', 'Immune to cargo scanners', '5% Ship Agility per level', '10% Ship Max Velocity per level'],
        'pre_rendered_dossier': '• Vessel: Torrent [Blockade Runner | Upwell Consortium]\n  - Combat Role: Upwell Blockade Runner / Covert Transport\n  - Weapon System: None (Covert Cloak Transit)\n  - Slot Layout: Highs: 2 | Mids: 4 | Lows: 4 | Rigs: 2 (Turrets: 0 | Launchers: 0)\n  - Key Bonuses: Covert Ops Cloak capable | Immune to cargo scanners | Sub-warp agility\n  - Defense Profile: Passive Shield / Speed | Speed: Fast (215 m/s)\n  - Weapon Optimal: Non-Combat\n  - Tactical Counter-Play: Warps cloaked and immune to cargo scanning. Decloak at gates using fast interceptors or smartbomb on the warp-in vector.',
    },
    'Avalanche': {
        'class': 'Freighter',
        'faction': 'Upwell Consortium',
        'role': 'Upwell Heavy Freighter / Sov Logistics',
        'threat': 'THREAT_HAULER',
        'tank': 'Heavy Shield & Hull Buffer',
        'speed': 'Slow (70 m/s)',
        'optimal_range': 'Non-Combat',
        'tactics': 'Massive Upwell capital freighter introduced in Equinox for moving colossal volumes of planetary, moon, and sovereignty infrastructure commodities.',
        'high_slots': 0,
        'mid_slots': 3,
        'low_slots': 3,
        'rig_slots': 3,
        'turret_hardpoints': 0,
        'launcher_hardpoints': 0,
        'weapon_type': 'None',
        'bonuses': ['5% Cargo Capacity per level', '5% Max Velocity per level', 'Role: Specialized Upwell Sov & Infrastructure Cargo Hold'],
        'pre_rendered_dossier': '• Vessel: Avalanche [Freighter | Upwell Consortium]\n  - Combat Role: Upwell Heavy Freighter / Sov Logistics\n  - Weapon System: None\n  - Slot Layout: Highs: 0 | Mids: 3 | Lows: 3 | Rigs: 3 (Turrets: 0 | Launchers: 0)\n  - Key Bonuses: 5% Cargo per lvl | 5% Velocity per lvl | Colossal Upwell Hold\n  - Defense Profile: Heavy Shield & Hull Buffer | Speed: Slow (70 m/s)\n  - Weapon Optimal: Non-Combat\n  - Tactical Counter-Play: Equinox Upwell freighter. Extremely slow align; prime target for highsec suicide ganks and nullsec pipe camps. Bump to prevent warping.',
    },
}


def _load_exact_ship_profiles() -> Dict[str, Dict[str, Any]]:
    from core.sde_store import get_sde_store

    store = get_sde_store()
    profiles: Dict[str, Dict[str, Any]] = {}
    for ship_type in store.list_ships():
        prof = store.get_ship_base_profile(ship_type.name)
        if not prof:
            continue
        # Exclude Capsules / Shuttles with zero engineering output from fitting profiles if needed,
        # while keeping all real fittable ships (including Freighters & T3Cs).
        if prof["mass"] <= 0:
            continue
        if prof["cpu"] <= 0 and prof["powergrid"] <= 0 and prof["subsystem_slots"] <= 0:
            continue
        profiles[ship_type.name] = prof
    return profiles


EXACT_SHIP_PROFILES: Dict[str, Dict[str, Any]] = _load_exact_ship_profiles()
