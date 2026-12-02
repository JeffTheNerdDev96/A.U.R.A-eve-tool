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
In-game-style fitting window backed by offline CCP SDE Dogma simulation (slots, charges, resources, EHP/resists, DPS, tank, capacitor, and mobility).
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from PyQt6.QtCore import Qt, pyqtSignal, QSize, QTimer
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QComboBox, QListWidget, QListWidgetItem, QTextEdit, QFrame, QGridLayout,
    QMessageBox, QFileDialog, QSplitter, QScrollArea, QSizePolicy, QProgressBar,
    QApplication, QDialog, QDialogButtonBox, QMenu,
)

from core.eve_data import SHIP_DATABASE, MODULE_DATABASE, lookup_ship, lookup_module
from core.sde_store import get_sde_store
from subsystems.fitting.engine import ModuleSpec, parse_module_and_charge
from subsystems.fitting.parser import FittingParser
from subsystems.fitting.service import FittingSubsystem
from core.error_handler import AURAErrorCode, log_diagnostic_error
from subsystems.fitting.stats import compute_fit, module_load, validate_module_fit
from ui.theme import (
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_HINT, TEXT_HEADER,
    BG_PANEL, BG_DEEP, BG_ELEVATED, BORDER, BORDER_MUTED, ACCENT, BORDER_FOCUS,
    BURNT_IRON_LIGHT,
    btn_secondary_css, radar_accent_btn_css,
)

COMBAT_ROLES = [
    "Solo PvP Roaming (Lowsec / FW / Null)",
    "Small Gang Brawling (Close Range Web & Scram)",
    "Nano Kiting / Skirmish (High Speed & Point)",
    "Abyssal Deadspace (Tier 3-5 Exotic / Electrical / Dark / Gamma / Firestorm)",
    "Fleet Anchor DPS / Heavy Line Combat",
    "Nullsec Combat Site Ratting & Escalations",
    "Wormhole C1-C3 Solo Combat & Exploration",
    "Heavy Interception & Fast Tackle Role",
]

SLOT_ACCENT = {
    "high": ACCENT,
    "mid": "#8a7a68",
    "low": "#c4b8a8",
    "rig": "#7cb87c",
    "sub": "#b08cd4",
}

_RE_EFT_HEADER = re.compile(r"^\[.+,.+\]")

SILHOUETTE_MIN_CENTER_W = 480
SILHOUETTE_SHOWN_MIN_W = 140
SILHOUETTE_SHOWN_MAX_W = 220


def _looks_like_eft(text: str) -> bool:
    text = (text or "").strip()
    if not text:
        return False
    first = text.split("\n", 1)[0].strip()
    if _RE_EFT_HEADER.match(first):
        return True
    hull_part = first.replace("[", "").split(",")[0].strip()
    return lookup_ship(hull_part) is not None


class PasteEftDialog(QDialog):
    """Paste EFT block from clipboard or manual entry."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Paste EFT Fit")
        self.setMinimumSize(480, 360)
        lay = QVBoxLayout(self)
        hint = QLabel("Paste an EFT / in-game fitting block below, then click Load.")
        hint.setWordWrap(True)
        hint.setStyleSheet(f"color:{TEXT_SECONDARY};")
        lay.addWidget(hint)
        self.editor = QTextEdit()
        self.editor.setAcceptRichText(False)
        self.editor.setPlaceholderText("[Hull Name, Fit Name]\nModule…")
        clip = QApplication.clipboard().text().strip()
        if clip:
            self.editor.setPlainText(clip)
        lay.addWidget(self.editor, stretch=1)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Load")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        lay.addWidget(buttons)

    def text(self) -> str:
        return self.editor.toPlainText()


class ResourceBar(QWidget):
    """CPU / PG / calibration bar in the EVE fitting attribute style."""

    def __init__(self, title: str, color: str, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 2)
        lay.setSpacing(2)
        top = QHBoxLayout()
        self.title = QLabel(title)
        self.title.setStyleSheet(f"color:{TEXT_HEADER}; font-size: 11px; font-weight: bold;")
        self.value = QLabel("0 / 0")
        self.value.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.value.setStyleSheet(
            f"color:{TEXT_PRIMARY}; font-size: 11px; font-family: Consolas, monospace;"
        )
        top.addWidget(self.title)
        top.addWidget(self.value, stretch=1)
        lay.addLayout(top)
        self.bar = QProgressBar()
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(8)
        self._color = color
        self.bar.setStyleSheet(self._sheet(color))
        lay.addWidget(self.bar)

    def _sheet(self, color: str) -> str:
        return (
            "QProgressBar { background:#1a1c1e; border:1px solid #3a3f44; border-radius:1px; }"
            f"QProgressBar::chunk {{ background:{color}; }}"
        )

    def set_values(self, used: float, output: float, ok: bool):
        output = max(output, 0.01)
        pct = int(min(100, max(0, (used / output) * 100)))
        self.bar.setValue(pct)
        overflow = used > output + 0.05
        color = "#c23b3b" if overflow else (self._color if ok else "#c9a227")
        self.bar.setStyleSheet(self._sheet(color))
        unit = ""
        if "CPU" in self.title.text():
            unit = " tf"
        elif "Power" in self.title.text():
            unit = " MW"
        self.value.setText(f"{used:.0f} / {output:.0f}{unit}")
        self.value.setStyleSheet(
            f"color: {'#f07178' if overflow else TEXT_PRIMARY}; "
            f"font-size: 11px; font-family: Consolas, monospace; font-weight: bold;"
        )


class HpBar(QWidget):
    def __init__(self, title: str, color: str, parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)
        name = QLabel(title)
        name.setFixedWidth(56)
        name.setStyleSheet(f"color:{TEXT_HEADER}; font-size: 11px;")
        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setValue(100)
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(12)
        self.bar.setStyleSheet(
            "QProgressBar { background:#141618; border:1px solid #3a3f44; border-radius:1px; }"
            f"QProgressBar::chunk {{ background:{color}; }}"
        )
        self.value = QLabel("0")
        self.value.setFixedWidth(72)
        self.value.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.value.setStyleSheet(
            f"color:{TEXT_PRIMARY}; font-size: 11px; font-family: Consolas, monospace;"
        )
        lay.addWidget(name)
        lay.addWidget(self.bar, stretch=1)
        lay.addWidget(self.value)

    def set_hp(self, hp: float):
        self.bar.setValue(100)
        self.value.setText(f"{hp:,.0f}")


class SlotButton(QPushButton):
    """Square in-game-style module cell with charge and active/overheat/offline state support."""

    def __init__(self, kind: str, index: int, parent=None):
        super().__init__(parent)
        self.kind = kind
        self.index = index
        self.module_name: Optional[str] = None
        self.charge_name: Optional[str] = None
        self.module_state: Optional[str] = None  # None=auto, 'active', 'overheated', 'offline'
        self.setFixedSize(54, 54)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.set_empty()

    def set_empty(self):
        self.module_name = None
        self.charge_name = None
        self.module_state = None
        accent = SLOT_ACCENT.get(self.kind, "#6b7280")
        self.setText("")
        self.setToolTip(f"Empty {self.kind} slot — select a module and click")
        self.setStyleSheet(
            f"QPushButton {{ background:#2a2e32; border:1px solid #4b5563; border-bottom:3px solid {accent}; "
            f"border-radius:2px; }}"
            f"QPushButton:hover {{ background:#3a4046; border:2px solid {accent}; }}"
        )

    def eft_line(self) -> Optional[str]:
        if not self.module_name:
            return None
        if self.charge_name:
            return f"{self.module_name}, {self.charge_name}"
        return self.module_name

    def to_spec(self) -> Optional[ModuleSpec]:
        if not self.module_name:
            return None
        return ModuleSpec(name=self.module_name, charge=self.charge_name, state=self.module_state)

    def set_module(self, name: str, charge: Optional[str] = None, state: Optional[str] = None):
        mod_name, parsed_chg = parse_module_and_charge(name)
        self.module_name = mod_name
        self.charge_name = charge if charge is not None else parsed_chg
        self.module_state = state
        self._refresh_visual()

    def _refresh_visual(self):
        if not self.module_name:
            self.set_empty()
            return
        load = module_load(self.module_name)
        accent = SLOT_ACCENT.get(self.kind, "#9ca3af")
        bg = "#3d4450"
        if self.module_state == "overheated":
            accent = "#ef4444"
            bg = "#522a2a"
        elif self.module_state == "offline":
            accent = "#6b7280"
            bg = "#25292e"
        short = self.module_name if len(self.module_name) <= 10 else self.module_name[:9] + "…"
        if self.charge_name:
            chg_short = self.charge_name if len(self.charge_name) <= 9 else self.charge_name[:8] + "…"
            self.setText(f"{short}\n[{chg_short}]")
        else:
            self.setText(short)
        cap_str = f"   Cap {load['cap_need']:.0f} GJ" if load.get("cap_need") else ""
        cal_str = f"   Cal {load['calibration']:.0f}" if load.get("calibration") else ""
        chg_str = f"\nCharge: {self.charge_name}" if self.charge_name else ""
        st_str = f"\nState: {self.module_state.upper()}" if self.module_state else ""
        self.setToolTip(
            f"{self.module_name}{chg_str}{st_str}\n"
            f"CPU {load['cpu']:.1f} tf   PG {load['powergrid']:.1f} MW{cap_str}{cal_str}\n"
            f"(Click to remove · Right-click for charges & state)"
        )
        self.setStyleSheet(
            f"QPushButton {{ background:{bg}; color:{TEXT_PRIMARY}; border:1px solid {accent}; "
            f"border-bottom:3px solid {accent}; border-radius:2px; font-size:8px; font-weight:bold; }}"
            f"QPushButton:hover {{ background:#4b5563; border:2px solid {accent}; }}"
        )

class ResistanceMatrixWidget(QWidget):
    """EVE Online in-game style 4-damage-type resistance matrix (Shield, Armor, Hull)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(4)

        grid = QGridLayout()
        grid.setSpacing(4)
        grid.setContentsMargins(0, 0, 0, 0)

        headers = ["", "EM", "THM", "KIN", "EXP"]
        col_colors = ["#9ca3af", "#38bdf8", "#ef4444", "#a3a3a3", "#eab308"]
        for c, h in enumerate(headers):
            lbl = QLabel(h)
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setStyleSheet(f"color:{col_colors[c]}; font-size:10px; font-weight:bold; border:none;")
            grid.addWidget(lbl, 0, c)

        self.cells: Dict[str, Dict[str, QLabel]] = {}
        rows = [
            ("shield", "SHIELD", "#38bdf8"),
            ("armor", "ARMOR", "#f59e0b"),
            ("hull", "HULL", "#94a3b8"),
        ]
        for r_idx, (layer_key, label_txt, layer_color) in enumerate(rows, start=1):
            lbl = QLabel(label_txt)
            lbl.setFixedWidth(52)
            lbl.setStyleSheet(f"color:{layer_color}; font-size:10px; font-weight:bold; border:none;")
            grid.addWidget(lbl, r_idx, 0)

            self.cells[layer_key] = {}
            for c_idx, dt in enumerate(["em", "thermal", "kinetic", "explosive"], start=1):
                val_lbl = QLabel("0%")
                val_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                val_lbl.setFixedHeight(18)
                val_lbl.setStyleSheet(
                    "background:#1f2428; color:#f3f4f6; border:1px solid #374151; "
                    "border-radius:2px; font-size:10px; font-family:Consolas, monospace;"
                )
                grid.addWidget(val_lbl, r_idx, c_idx)
                self.cells[layer_key][dt] = val_lbl

        layout.addLayout(grid)

    def set_resistances(self, shield: Dict[str, float], armor: Dict[str, float], hull: Dict[str, float]):
        data = {"shield": shield or {}, "armor": armor or {}, "hull": hull or {}}
        for layer_key, layer_res in data.items():
            for dt, val in layer_res.items():
                lbl = self.cells.get(layer_key, {}).get(dt)
                if lbl:
                    pct = int(round(float(val) * 100))
                    lbl.setText(f"{pct}%")
                    bg = "#1e293b" if pct < 50 else ("#14532d" if pct >= 75 else "#1e3a5f")
                    lbl.setStyleSheet(
                        f"background:{bg}; color:#f3f4f6; border:1px solid #374151; "
                        f"border-radius:2px; font-size:10px; font-family:Consolas, monospace; font-weight:bold;"
                    )


class CapacitorSimWidget(QWidget):
    """EVE Online Capacitor recharge dynamics and stability simulation widget."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 4)
        layout.setSpacing(4)

        self.banner = QLabel("CAP STABLE (100.0%)")
        self.banner.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.banner.setFixedHeight(24)
        self.banner.setStyleSheet(
            "background:#14532d; color:#86efac; border:1px solid #22c55e; "
            "border-radius:2px; font-size:11px; font-weight:bold; font-family:Consolas, monospace;"
        )
        layout.addWidget(self.banner)

        grid = QGridLayout()
        grid.setSpacing(2)
        grid.setContentsMargins(0, 0, 0, 0)

        self.cap_val = QLabel("0 GJ")
        self.recharge_val = QLabel("0 s")
        self.peak_val = QLabel("+0.0 GJ/s")
        self.drain_val = QLabel("-0.0 GJ/s")

        labels = [
            ("Capacity", self.cap_val),
            ("Recharge", self.recharge_val),
            ("Peak Rate", self.peak_val),
            ("Active Drain", self.drain_val),
        ]
        for idx, (title, val_w) in enumerate(labels):
            r = idx // 2
            c = (idx % 2) * 2
            t_lbl = QLabel(title)
            t_lbl.setStyleSheet(f"color:{TEXT_HINT}; font-size:10px; border:none;")
            val_w.setStyleSheet(f"color:{TEXT_PRIMARY}; font-size:11px; font-family:Consolas, monospace; border:none;")
            grid.addWidget(t_lbl, r, c)
            grid.addWidget(val_w, r, c + 1)

        layout.addLayout(grid)

    def set_cap_stats(self, capacity: float, recharge: float, sim: Dict[str, Any]):
        self.cap_val.setText(f"{capacity:,.0f} GJ")
        self.recharge_val.setText(f"{recharge:,.1f} s")
        sim_data = sim or {}
        peak = sim_data.get("peak_recharge_rate", 0.0)
        drain = sim_data.get("continuous_drain", 0.0)
        self.peak_val.setText(f"+{peak:.1f} GJ/s")
        self.drain_val.setText(f"-{drain:.1f} GJ/s")

        is_stable = sim_data.get("is_stable", True)
        if is_stable:
            eq = sim_data.get("equilibrium_pct", 100.0)
            self.banner.setText(f"CAP STABLE ({eq:.1f}%)")
            self.banner.setStyleSheet(
                "background:#14532d; color:#86efac; border:1px solid #22c55e; "
                "border-radius:2px; font-size:11px; font-weight:bold; font-family:Consolas, monospace;"
            )
        else:
            dep_sec = sim_data.get("depletion_time_sec", 0.0)
            mins = int(dep_sec // 60)
            secs = int(dep_sec % 60)
            self.banner.setText(f"DEPLETES IN {mins}m {secs:02d}s")
            self.banner.setStyleSheet(
                "background:#7f1d1d; color:#fca5a5; border:1px solid #ef4444; "
                "border-radius:2px; font-size:11px; font-weight:bold; font-family:Consolas, monospace;"
            )


class MobilityWidget(QWidget):
    """Maneuvering, align time, sub-warp velocity, signature, and targeting readout."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 2, 0, 2)
        layout.setSpacing(2)

        row1 = QHBoxLayout()
        row1.setContentsMargins(0, 0, 0, 0)
        row1.setSpacing(6)
        self.speed_lbl = QLabel("Speed: 0 m/s")
        self.align_lbl = QLabel("Align: 0.00 s")
        self.warp_lbl = QLabel("Warp: 0.0 AU/s")
        for w in (self.speed_lbl, self.align_lbl, self.warp_lbl):
            w.setStyleSheet(f"color:{TEXT_PRIMARY}; font-size:11px; font-family:Consolas, monospace; border:none;")
            row1.addWidget(w)
        layout.addLayout(row1)

        row2 = QHBoxLayout()
        row2.setContentsMargins(0, 0, 0, 0)
        row2.setSpacing(6)
        self.sig_lbl = QLabel("Sig: 0 m")
        self.lock_lbl = QLabel("Lock: 0 km")
        self.scan_lbl = QLabel("Scan: 0 mm")
        for w in (self.sig_lbl, self.lock_lbl, self.scan_lbl):
            w.setStyleSheet(f"color:{TEXT_SECONDARY}; font-size:10px; font-family:Consolas, monospace; border:none;")
            row2.addWidget(w)
        layout.addLayout(row2)

    def set_mobility(self, mob: Dict[str, Any], targeting: Optional[Dict[str, Any]] = None):
        mob_data = mob or {}
        tgt_data = targeting or {}
        cold = mob_data.get("cold_speed", 0.0)
        spd = mob_data.get("max_speed", 0.0)
        align = mob_data.get("align_time", 0.0)
        warp = mob_data.get("warp_speed", 0.0)
        sig = mob_data.get("signature_radius", 0.0)
        if abs(spd - cold) > 1.0:
            self.speed_lbl.setText(f"Speed: {spd:,.0f} m/s ({cold:,.0f})")
        else:
            self.speed_lbl.setText(f"Speed: {spd:,.0f} m/s")
        self.align_lbl.setText(f"Align: {align:.2f} s")
        self.warp_lbl.setText(f"Warp: {warp:.2f} AU/s")
        self.sig_lbl.setText(f"Sig: {sig:,.0f} m")
        self.lock_lbl.setText(f"Lock: {tgt_data.get('lock_range_km', 0.0):.1f} km ({tgt_data.get('max_locked_targets', 0)}x)")
        self.scan_lbl.setText(f"Scan: {tgt_data.get('scan_resolution', 0.0):.0f} mm")


class OffenseTankWidget(QWidget):
    """Displays full CCP SDE Dogma Offense (DPS / Volley) and Active/Passive Tank (EHP/s) telemetry."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 2, 0, 2)
        layout.setSpacing(2)

        self.dps_lbl = QLabel("DPS: 0.0   (Volley: 0)")
        self.dps_lbl.setStyleSheet(
            f"color:#f59e0b; font-size:11px; font-weight:bold; font-family:Consolas, monospace; border:none;"
        )
        self.dps_detail_lbl = QLabel("Turret: 0.0 · Missile: 0.0 · Drone: 0.0")
        self.dps_detail_lbl.setStyleSheet(
            f"color:{TEXT_HINT}; font-size:10px; font-family:Consolas, monospace; border:none;"
        )
        self.tank_lbl = QLabel("Tank: 0.0 EHP/s")
        self.tank_lbl.setStyleSheet(
            f"color:#38bdf8; font-size:11px; font-weight:bold; font-family:Consolas, monospace; border:none;"
        )
        self.drone_lbl = QLabel("Drones: 0/5 · 0/0 Mbit/s")
        self.drone_lbl.setStyleSheet(
            f"color:{TEXT_SECONDARY}; font-size:10px; font-family:Consolas, monospace; border:none;"
        )
        for w in (self.dps_lbl, self.dps_detail_lbl, self.tank_lbl, self.drone_lbl):
            layout.addWidget(w)

    def set_stats(self, stats: Dict[str, Any]):
        total_dps = stats.get("total_dps", 0.0)
        volley = stats.get("total_volley", 0.0)
        t_dps = stats.get("turret_dps", 0.0)
        m_dps = stats.get("missile_dps", 0.0)
        d_dps = stats.get("drone_dps", 0.0)
        self.dps_lbl.setText(f"DPS: {total_dps:,.1f}   (Volley: {volley:,.0f})")
        self.dps_detail_lbl.setText(f"Turret: {t_dps:,.1f} · Missile: {m_dps:,.1f} · Drone: {d_dps:,.1f}")

        tank_ehps = stats.get("total_tank_ehps", 0.0)
        p_sh = stats.get("passive_shield_ehps", 0.0)
        a_sh = stats.get("active_shield_ehps", 0.0)
        a_ar = stats.get("active_armor_ehps", 0.0)
        parts = []
        if a_sh > 0.1:
            parts.append(f"ShldRep {a_sh:,.1f}")
        if a_ar > 0.1:
            parts.append(f"ArmRep {a_ar:,.1f}")
        if p_sh > 0.1:
            parts.append(f"PassShld {p_sh:,.1f}")
        detail = f" ({' · '.join(parts)})" if parts else ""
        self.tank_lbl.setText(f"Tank: {tank_ehps:,.1f} EHP/s{detail}")

        dr = stats.get("drones") or {}
        self.drone_lbl.setText(
            f"Drones: {dr.get('active_drones_count', 0)}/5 · "
            f"{dr.get('used_bandwidth', 0):.0f}/{dr.get('max_bandwidth', 0):.0f} Mbit/s · "
            f"{dr.get('bay_used_m3', 0):.0f}/{dr.get('bay_capacity_m3', 0):.0f} m³"
        )


class FittingLabWidget(QWidget):
    """In-game-inspired fitting window."""
    evaluate_requested = pyqtSignal(str, dict, str)

    def __init__(self, fitting_subsystem: Optional[FittingSubsystem] = None, parent=None):
        super().__init__(parent)
        self.fitting_subsystem = fitting_subsystem
        self.slot_buttons: Dict[str, List[SlotButton]] = {
            "high": [], "mid": [], "low": [], "rig": [], "sub": [],
        }
        self.drones: List[str] = []
        self.cargo: List[str] = []
        self.fit_split: Optional[QSplitter] = None
        self.center_panel: Optional[QFrame] = None
        self.ship_silhouette: Optional[QFrame] = None
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setStyleSheet(
            f"FittingLabWidget {{ background:transparent; }}"
            f"QLabel {{ color:{TEXT_SECONDARY}; }}"
        )
        self._init_ui()
        hulls = sorted(SHIP_DATABASE.keys())
        if hulls:
            self.hull_combo.setCurrentText("Cynabal" if "Cynabal" in hulls else hulls[0])
            self._on_hull_changed(self.hull_combo.currentText())

    def _init_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(6, 6, 6, 6)
        root.setSpacing(6)

        chrome = QFrame()
        chrome.setStyleSheet(f"QFrame {{ background:{BG_ELEVATED}; border:none; }}")
        ch = QHBoxLayout(chrome)
        ch.setContentsMargins(10, 6, 10, 6)
        title = QLabel("FITTING")
        title.setStyleSheet(
            f"color:{ACCENT}; font-size:13px; font-weight:bold; letter-spacing:2px; border:none;"
        )
        ch.addWidget(title)
        self.ship_title = QLabel("No hull")
        self.ship_title.setStyleSheet(
            f"color:{TEXT_PRIMARY}; font-size:14px; font-weight:bold; border:none;"
        )
        ch.addWidget(self.ship_title, stretch=1)
        self.fit_name_edit = QLineEdit("Custom Fit")
        self.fit_name_edit.setFixedWidth(200)
        self.fit_name_edit.setPlaceholderText("Fit name")
        self.fit_name_edit.textChanged.connect(self._sync_eft_text)
        ch.addWidget(self.fit_name_edit)
        self.skill_combo = QComboBox()
        self.skill_combo.addItems(["Skills: All V", "Skills: All IV", "Skills: All 0"])
        self.skill_combo.setFixedWidth(120)
        self.skill_combo.setToolTip("Character skill profile for Dogma calculations (All V default)")
        self.skill_combo.currentIndexChanged.connect(lambda _: self._refresh_stats())
        ch.addWidget(self.skill_combo)
        root.addWidget(chrome)

        split = QSplitter(Qt.Orientation.Horizontal)

        # --- Market / module browser (left) ---
        left = QFrame()
        left.setMinimumWidth(240)
        left.setStyleSheet(f"QFrame {{ background:{BG_ELEVATED}; border:none; }}")
        ll = QVBoxLayout(left)
        ll.setContentsMargins(8, 8, 8, 8)
        ll.addWidget(self._section("SHIP"))
        self.hull_combo = QComboBox()
        self.hull_combo.setEditable(True)
        self.hull_combo.addItems(sorted(SHIP_DATABASE.keys()))
        self.hull_combo.currentTextChanged.connect(self._on_hull_changed)
        ll.addWidget(self.hull_combo)
        self.hull_meta = QLabel("")
        self.hull_meta.setWordWrap(True)
        self.hull_meta.setStyleSheet(f"color:{TEXT_HINT}; font-size:11px; border:none;")
        ll.addWidget(self.hull_meta)

        ll.addWidget(self._section("MARKET / MODULES"))
        self.mod_search = QLineEdit()
        self.mod_search.setPlaceholderText("Search modules…")
        self.mod_search.setFixedHeight(28)
        self._search_debounce_timer = QTimer(self)
        self._search_debounce_timer.setSingleShot(True)
        self._search_debounce_timer.setInterval(250)
        self._search_debounce_timer.timeout.connect(self._refresh_module_list)
        self.mod_search.textChanged.connect(lambda: self._search_debounce_timer.start(250))
        ll.addWidget(self.mod_search)
        self.mod_slot_filter = QComboBox()
        self.mod_slot_filter.addItems(["All slots", "High", "Mid", "Low", "Rig", "Subsystem"])
        self.mod_slot_filter.currentTextChanged.connect(self._refresh_module_list)
        ll.addWidget(self.mod_slot_filter)
        self.mod_list = QListWidget()
        self.mod_list.setSpacing(4)
        self.mod_list.setStyleSheet(
            f"QListWidget {{ background:{BG_DEEP}; border:1px solid {BORDER}; outline:none; }}"
            f"QListWidget::item {{"
            f"  border:1px solid {BORDER_MUTED}; border-radius:3px; padding:8px 10px;"
            f"  margin:4px 2px; background:{BG_ELEVATED}; color:{TEXT_PRIMARY}; }}"
            f"QListWidget::item:hover {{ border:1px solid {ACCENT}; background:{BURNT_IRON_LIGHT}; }}"
            f"QListWidget::item:selected {{ border:2px solid {BORDER_FOCUS}; background:{BURNT_IRON_LIGHT}; color:{TEXT_PRIMARY}; }}"
        )
        self.mod_list.itemDoubleClicked.connect(self._fit_selected_module)
        ll.addWidget(self.mod_list, stretch=1)
        fit_sel = QPushButton("Fit to next empty slot")
        fit_sel.setStyleSheet(self._btn_css())
        fit_sel.clicked.connect(lambda: self._fit_selected_module(self.mod_list.currentItem()))
        ll.addWidget(fit_sel)
        split.addWidget(left)

        # --- Center paperdoll ---
        center = QFrame()
        center.setStyleSheet(f"QFrame {{ background:{BG_DEEP}; border:none; }}")
        cl = QVBoxLayout(center)
        cl.setContentsMargins(10, 10, 10, 10)

        body = QHBoxLayout()
        sil = QFrame()
        sil.setMinimumWidth(SILHOUETTE_SHOWN_MIN_W)
        sil.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        sil.setStyleSheet(
            f"QFrame {{ background: qradialgradient(cx:0.5, cy:0.45, radius:0.8, fx:0.5, fy:0.4,"
            f" stop:0 {BG_ELEVATED}, stop:0.55 {BG_DEEP}, stop:1 {BG_DEEP});"
            f" border:1px solid {BORDER_MUTED}; }}"
        )
        sl = QVBoxLayout(sil)
        sl.addStretch()
        self.sil_name = QLabel("SHIP")
        self.sil_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sil_name.setStyleSheet(
            f"color:{TEXT_PRIMARY}; font-size:16px; font-weight:bold; border:none; background:transparent;"
        )
        sl.addWidget(self.sil_name)
        self.sil_class = QLabel("")
        self.sil_class.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sil_class.setStyleSheet(
            f"color:{TEXT_HINT}; font-size:11px; border:none; background:transparent;"
        )
        sl.addWidget(self.sil_class)
        sl.addStretch()
        body.addWidget(sil)

        slots_wrap = QScrollArea()
        slots_wrap.setWidgetResizable(True)
        slots_wrap.setStyleSheet("QScrollArea { border:none; background:transparent; }")
        slot_host = QWidget()
        self.slot_grid = QGridLayout(slot_host)
        self.slot_grid.setSpacing(8)
        self.slot_grid.setHorizontalSpacing(8)
        self.slot_grid.setVerticalSpacing(8)
        self.slot_grid.setContentsMargins(8, 6, 8, 6)
        self.slot_grid.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        slots_wrap.setWidget(slot_host)
        body.addWidget(slots_wrap, stretch=1)
        cl.addLayout(body, stretch=1)

        hp_box = QFrame()
        hp_box.setStyleSheet(f"QFrame {{ background:{BG_ELEVATED}; border:none; }}")
        hp_l = QVBoxLayout(hp_box)
        hp_l.setContentsMargins(8, 6, 8, 6)
        hp_hdr = QLabel("STRUCTURE")
        hp_hdr.setStyleSheet(
            f"color:{TEXT_HEADER}; font-size:10px; letter-spacing:1px; border:none;"
        )
        hp_l.addWidget(hp_hdr)
        self.hp_shield = HpBar("Shield", "#3b82f6")
        self.hp_armor = HpBar("Armor", "#d97706")
        self.hp_hull = HpBar("Hull", "#a8a29e")
        hp_l.addWidget(self.hp_shield)
        hp_l.addWidget(self.hp_armor)
        hp_l.addWidget(self.hp_hull)
        self.ehp_lbl = QLabel("EHP  0")
        self.ehp_lbl.setStyleSheet(
            f"color:{TEXT_SECONDARY}; font-size:12px; font-weight:bold; border:none;"
        )
        hp_l.addWidget(self.ehp_lbl)
        self.resist_matrix = ResistanceMatrixWidget()
        hp_l.addWidget(self.resist_matrix)
        cl.addWidget(hp_box)

        extra = QHBoxLayout()
        self.drone_edit = QLineEdit()
        self.drone_edit.setPlaceholderText("Drone bay (Warrior II x5)")
        extra.addWidget(self.drone_edit)
        add_d = QPushButton("Drones")
        add_d.setStyleSheet(self._btn_css())
        add_d.clicked.connect(self._add_drone)
        extra.addWidget(add_d)
        self.cargo_edit = QLineEdit()
        self.cargo_edit.setPlaceholderText("Cargo / ammo")
        extra.addWidget(self.cargo_edit)
        add_c = QPushButton("Cargo")
        add_c.setStyleSheet(self._btn_css())
        add_c.clicked.connect(self._add_cargo)
        extra.addWidget(add_c)
        cl.addLayout(extra)
        split.addWidget(center)

        # --- Right: attributes + cargo ---
        right = QFrame()
        right.setMinimumWidth(280)
        right.setStyleSheet(f"QFrame {{ background:{BG_ELEVATED}; border:none; }}")
        rl = QVBoxLayout(right)
        rl.setContentsMargins(8, 8, 8, 8)
        rl.addWidget(self._section("FITTING"))
        self.cpu_bar = ResourceBar("CPU", "#5b9bd5")
        self.pg_bar = ResourceBar("Powergrid", "#e8c872")
        self.cal_bar = ResourceBar("Calibration", "#7cb87c")
        rl.addWidget(self.cpu_bar)
        rl.addWidget(self.pg_bar)
        rl.addWidget(self.cal_bar)

        rl.addWidget(self._section("OFFENSE & TANK"))
        self.offense_tank_widget = OffenseTankWidget()
        rl.addWidget(self.offense_tank_widget)

        rl.addWidget(self._section("CAPACITOR SIMULATION"))
        self.cap_sim_widget = CapacitorSimWidget()
        rl.addWidget(self.cap_sim_widget)

        rl.addWidget(self._section("NAVIGATION & TARGETING"))
        self.mobility_widget = MobilityWidget()
        rl.addWidget(self.mobility_widget)

        self.resource_caption = QLabel("Official CCP SDE Dogma simulation (All skills, stacking penalties & charges).")
        self.resource_caption.setWordWrap(True)
        self.resource_caption.setStyleSheet(f"color:{TEXT_HINT}; font-size:10px; border:none;")
        rl.addWidget(self.resource_caption)
        self.fit_status = QLabel("")
        self.fit_status.setWordWrap(True)
        self.fit_status.setStyleSheet(f"color:{TEXT_HINT}; font-size:11px; border:none;")
        rl.addWidget(self.fit_status)

        rl.addWidget(self._section("CARGO / AMMO"))
        self.cargo_list = QListWidget()
        self.cargo_list.setStyleSheet(
            f"QListWidget {{ font-size:11px; color:{TEXT_PRIMARY}; }}"
            "QListWidget::item { padding:4px 6px; }"
        )
        self.cargo_list.itemDoubleClicked.connect(self._remove_cargo_item)
        rl.addWidget(self.cargo_list, stretch=1)

        rl.addWidget(self._section("ROLE / EFT"))
        self.role_combo = QComboBox()
        self.role_combo.addItems(COMBAT_ROLES)
        rl.addWidget(self.role_combo)
        self.eft_edit = QTextEdit()
        self.eft_edit.setPlaceholderText("[Hull, Fit Name]")
        self.eft_edit.setReadOnly(True)
        self.eft_edit.setMaximumHeight(80)
        rl.addWidget(self.eft_edit)
        btn_row = QHBoxLayout()
        imp = QPushButton("Import")
        imp.setStyleSheet(self._btn_css())
        imp.clicked.connect(self._import_eft)
        btn_row.addWidget(imp)
        exp = QPushButton("Export")
        exp.setStyleSheet(self._btn_css())
        exp.clicked.connect(self._export_eft_file)
        btn_row.addWidget(exp)
        rl.addLayout(btn_row)
        ev = QPushButton("⚡ ASK A.U.R.A.")
        ev.setFixedHeight(26)
        ev.setStyleSheet(radar_accent_btn_css())
        ev.clicked.connect(self._evaluate)
        rl.addWidget(ev)
        split.addWidget(right)

        split.setStretchFactor(0, 2)
        split.setStretchFactor(1, 5)
        split.setStretchFactor(2, 2)
        split.setSizes([320, 720, 300])
        self.fit_split = split
        self.center_panel = center
        self.ship_silhouette = sil
        split.splitterMoved.connect(self._update_ship_silhouette_visibility)
        root.addWidget(split, stretch=1)
        self._refresh_module_list()
        self._update_ship_silhouette_visibility()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._update_ship_silhouette_visibility()

    def _update_ship_silhouette_visibility(self) -> None:
        if not self.ship_silhouette or not self.center_panel:
            return
        show = self.center_panel.width() >= SILHOUETTE_MIN_CENTER_W
        self.ship_silhouette.setVisible(show)
        if show:
            self.ship_silhouette.setMinimumWidth(SILHOUETTE_SHOWN_MIN_W)
            self.ship_silhouette.setMaximumWidth(SILHOUETTE_SHOWN_MAX_W)
        else:
            self.ship_silhouette.setMinimumWidth(0)
            self.ship_silhouette.setMaximumWidth(0)

    def _section(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setStyleSheet(
            f"color:{TEXT_HEADER}; font-size:10px; font-weight:bold; letter-spacing:1px; "
            f"border:none; padding-top:6px;"
        )
        return lbl

    def _btn_css(self) -> str:
        return btn_secondary_css()

    def _current_hull_info(self) -> Optional[Dict[str, Any]]:
        return lookup_ship(self.hull_combo.currentText().strip())

    def _on_hull_changed(self, name: str):
        info = lookup_ship(name)
        if not info:
            self.hull_meta.setText("Unknown hull — defaulting to 8/8/8/3 slots.")
            self.ship_title.setText(name or "Unknown")
            self.sil_name.setText(name or "SHIP")
            self.sil_class.setText("")
            self._rebuild_slots(8, 8, 8, 3, 0)
            self._sync_eft_text()
            self._refresh_stats()
            return
        highs = int(info.get("high_slots") or 8)
        mids = int(info.get("mid_slots") or 8)
        lows = int(info.get("low_slots") or 8)
        rigs = int(info.get("rig_slots") or 3)
        subs = int(info.get("subsystem_slots") or 0)
        cname = info.get("canonical_name", name)
        self.ship_title.setText(f"{cname}")
        self.sil_name.setText(cname)
        self.sil_class.setText(f"{info.get('class', '')}  ·  {info.get('faction', '')}")
        self.hull_meta.setText(
            f"{info.get('class', '')}  ·  {info.get('role', '')}\n"
            f"Turrets {info.get('turret_hardpoints', '?')}  ·  Launchers {info.get('launcher_hardpoints', '?')}"
        )
        self._rebuild_slots(highs, mids, lows, rigs, subs)
        self._sync_eft_text()
        self._refresh_stats()

    def _rebuild_slots(self, highs: int, mids: int, lows: int, rigs: int, subs: int):
        while self.slot_grid.count():
            item = self.slot_grid.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
        self.slot_buttons = {"high": [], "mid": [], "low": [], "rig": [], "sub": []}
        specs = [
            ("high", "HIGH", highs),
            ("mid", "MED", mids),
            ("low", "LOW", lows),
            ("rig", "RIG", rigs),
        ]
        if subs:
            specs.append(("sub", "SUB", subs))

        for row_idx, (kind, label, count) in enumerate(specs):
            accent = SLOT_ACCENT.get(kind, TEXT_HINT)
            hdr = QLabel(label)
            hdr.setFixedSize(50, 54)
            hdr.setAlignment(Qt.AlignmentFlag.AlignCenter)
            hdr.setStyleSheet(
                f"color:{accent}; font-size:11px; font-weight:bold; "
                f"letter-spacing:1px; background:{BG_PANEL}; border:1px solid {BORDER_MUTED}; "
                f"border-left:3px solid {accent}; border-radius:2px;"
            )
            self.slot_grid.addWidget(hdr, row_idx, 0)
            for i in range(count):
                btn = SlotButton(kind, i)
                btn.clicked.connect(lambda _, b=btn: self._on_slot_clicked(b))
                btn.customContextMenuRequested.connect(lambda pos, b=btn: self._on_slot_context_menu(b, pos))
                self.slot_buttons[kind].append(btn)
                self.slot_grid.addWidget(btn, row_idx, i + 1)

    def _current_skill_level(self) -> int:
        idx = self.skill_combo.currentIndex() if hasattr(self, "skill_combo") else 0
        return (5, 4, 0)[idx] if 0 <= idx < 3 else 5

    def _on_slot_context_menu(self, btn: SlotButton, pos):
        if not btn.module_name:
            return
        menu = QMenu(self)
        store = get_sde_store()
        mt = store.resolve_type(btn.module_name)
        if mt is not None:
            charges = store.compatible_charges(mt.type_id)
            if charges:
                chg_menu = menu.addMenu("Load Charge / Ammo")
                for ct in charges[:60]:
                    act = chg_menu.addAction(ct.name)
                    act.triggered.connect(lambda _, c_name=ct.name, b=btn: self._set_slot_charge(b, c_name))
                if btn.charge_name:
                    clr = menu.addAction("Unload Charge")
                    clr.triggered.connect(lambda _, b=btn: self._set_slot_charge(b, None))
                menu.addSeparator()

        st_menu = menu.addMenu("Module State")
        for label, st_val in (("Auto (Active / Online)", None), ("Active", "active"), ("Overheated", "overheated"), ("Offline", "offline")):
            act = st_menu.addAction(label)
            act.triggered.connect(lambda _, s=st_val, b=btn: self._set_slot_state(b, s))

        menu.addSeparator()
        rem = menu.addAction("Remove Module")
        rem.triggered.connect(lambda _, b=btn: (b.set_empty(), self._after_fit_change()))
        menu.exec(btn.mapToGlobal(pos))

    def _set_slot_charge(self, btn: SlotButton, charge_name: Optional[str]):
        if btn.module_name:
            btn.set_module(btn.module_name, charge=charge_name, state=btn.module_state)
            self._after_fit_change()

    def _set_slot_state(self, btn: SlotButton, state: Optional[str]):
        if btn.module_name:
            btn.set_module(btn.module_name, charge=btn.charge_name, state=state)
            self._after_fit_change()

    def _refresh_module_list(self):
        self.mod_list.clear()
        q = (self.mod_search.text() or "").strip().lower()
        slot_f = self.mod_slot_filter.currentText()
        max_items = 250 if not q else 400
        added = 0
        for name, info in MODULE_DATABASE.items():
            slot = str(info.get("slot") or "")
            if slot_f != "All slots" and slot.lower() != slot_f.lower():
                continue
            blob = f"{name} {info.get('category', '')} {info.get('role', '')}".lower()
            if q and q not in blob:
                continue
            load = module_load(name)
            kind = self._module_slot_kind(name)
            accent = SLOT_ACCENT.get(kind, "#6b7280")
            extra_cap = f"  ·  Cap {load['cap_need']:.0f}" if load.get("cap_need") else ""
            item = QListWidgetItem(
                f"{name}\n  {slot}  ·  CPU {load['cpu']:.0f}  PG {load['powergrid']:.0f}{extra_cap}"
            )
            item.setData(Qt.ItemDataRole.UserRole, name)
            item.setData(Qt.ItemDataRole.UserRole + 1, accent)
            item.setSizeHint(QSize(0, 52))
            font = QFont()
            font.setPointSize(10)
            item.setFont(font)
            desc = info.get("description", "")
            item.setToolTip(f"{name}\nSlot: {slot} | Category: {info.get('category', 'Module')}\nCPU: {load['cpu']:.1f} tf | PG: {load['powergrid']:.1f} MW{extra_cap}\n{desc}")
            self.mod_list.addItem(item)
            added += 1
            if added >= max_items:
                break

    def _selected_module_name(self, item: Optional[QListWidgetItem] = None) -> Optional[str]:
        it = item or self.mod_list.currentItem()
        if not it:
            return None
        return it.data(Qt.ItemDataRole.UserRole)

    def _module_slot_kind(self, name: str) -> str:
        info = lookup_module(name) or MODULE_DATABASE.get(name) or {}
        slot = str(info.get("slot") or "High").lower()
        if slot.startswith("high"):
            return "high"
        if slot.startswith("mid"):
            return "mid"
        if slot.startswith("low"):
            return "low"
        if slot.startswith("rig"):
            return "rig"
        if slot.startswith("sub"):
            return "sub"
        return "high"

    def _after_fit_change(self):
        self._sync_eft_text()
        self._refresh_stats()

    def _fit_selected_module(self, item: Optional[QListWidgetItem] = None):
        name = self._selected_module_name(item)
        if not name:
            return
        hull = self.hull_combo.currentText().strip()
        current_mods = self._all_fitted()
        ok, reason = validate_module_fit(hull, current_mods, name)
        if not ok:
            QMessageBox.warning(self, "Fitting Restriction", f"Cannot fit {name}:\n{reason}")
            return
        kind = self._module_slot_kind(name)
        for btn in self.slot_buttons.get(kind, []):
            if not btn.module_name:
                btn.set_module(name)
                self._after_fit_change()
                return
        QMessageBox.information(self, "Fitting", f"No empty {kind} slots remain on this hull.")

    def _on_slot_clicked(self, btn: SlotButton):
        if btn.module_name:
            btn.set_empty()
            self._after_fit_change()
            return
        name = self._selected_module_name()
        if not name:
            return
        kind = self._module_slot_kind(name)
        if kind != btn.kind:
            QMessageBox.information(self, "Fitting", f"{name} belongs in a {kind} slot.")
            return
        hull = self.hull_combo.currentText().strip()
        current_mods = self._all_fitted()
        ok, reason = validate_module_fit(hull, current_mods, name)
        if not ok:
            QMessageBox.warning(self, "Fitting Restriction", f"Cannot fit {name}:\n{reason}")
            return
        btn.set_module(name)
        self._after_fit_change()

    def _add_drone(self):
        t = self.drone_edit.text().strip()
        if t:
            self.drones.append(t)
            self.drone_edit.clear()
            self._refresh_cargo_list()
            self._after_fit_change()

    def _add_cargo(self):
        t = self.cargo_edit.text().strip()
        if t:
            self.cargo.append(t)
            self.cargo_edit.clear()
            self._refresh_cargo_list()
            self._after_fit_change()

    def _refresh_cargo_list(self):
        self.cargo_list.clear()
        for d in self.drones:
            self.cargo_list.addItem(QListWidgetItem(f"Drone: {d}"))
        for c in self.cargo:
            self.cargo_list.addItem(QListWidgetItem(f"Cargo: {c}"))

    def _remove_cargo_item(self, item: QListWidgetItem):
        text = item.text()
        if text.startswith("Drone: "):
            val = text[7:]
            if val in self.drones:
                self.drones.remove(val)
        elif text.startswith("Cargo: "):
            val = text[7:]
            if val in self.cargo:
                self.cargo.remove(val)
        self._refresh_cargo_list()
        self._after_fit_change()

    def _slot_names(self, kind: str) -> List[str]:
        return [b.eft_line() for b in self.slot_buttons.get(kind, []) if b.eft_line()]

    def _all_fitted(self) -> List[str]:
        names: List[str] = []
        for kind in ("high", "mid", "low", "rig", "sub"):
            names.extend(self._slot_names(kind))
        return names

    def _all_fitted_specs(self) -> List[ModuleSpec]:
        specs: List[ModuleSpec] = []
        for kind in ("high", "mid", "low", "rig", "sub"):
            for b in self.slot_buttons.get(kind, []):
                sp = b.to_spec()
                if sp is not None:
                    specs.append(sp)
        return specs

    def current_eft(self) -> str:
        hull = self.hull_combo.currentText().strip() or "Unknown"
        fname = self.fit_name_edit.text().strip() or "Custom Fit"
        # EFT racks are positional, so an empty rack keeps a placeholder line.
        blocks = [
            f"[{hull}, {fname}]",
            "\n".join(self._slot_names("low")) or "[Empty Low slot]",
            "\n".join(self._slot_names("mid")) or "[Empty Med slot]",
            "\n".join(self._slot_names("high")) or "[Empty High slot]",
            "\n".join(self._slot_names("rig")) or "[Empty Rig slot]",
            "\n".join(self._slot_names("sub")),
            "\n".join(self.drones),
            "\n".join(self.cargo),
        ]
        return "\n\n".join([b for b in blocks if b]).strip() + "\n"

    def _sync_eft_text(self):
        self.eft_edit.blockSignals(True)
        self.eft_edit.setPlainText(self.current_eft())
        self.eft_edit.blockSignals(False)

    def _refresh_stats(self):
        hull = self.hull_combo.currentText().strip()
        stats = compute_fit(
            hull,
            self._all_fitted_specs(),
            drones=self.drones,
            skill_level=self._current_skill_level(),
        )
        self.cpu_bar.set_values(stats["cpu_used"], stats["cpu_output"], stats["cpu_ok"])
        self.pg_bar.set_values(stats["pg_used"], stats["pg_output"], stats["pg_ok"])
        self.cal_bar.set_values(stats["cal_used"], stats["cal_output"], stats["cal_ok"])
        self.hp_shield.set_hp(stats["shield"])
        self.hp_armor.set_hp(stats["armor"])
        self.hp_hull.set_hp(stats["hull"])
        omni = stats.get("omni_ehp", stats.get("ehp", 0.0))
        lowest = stats.get("lowest_ehp", 0.0)
        self.ehp_lbl.setText(f"Omni EHP: {omni:,.0f}   (Lowest: {lowest:,.0f})")
        self.resist_matrix.set_resistances(
            stats.get("shield_resists", {}),
            stats.get("armor_resists", {}),
            stats.get("hull_resists", {}),
        )
        self.offense_tank_widget.set_stats(stats)
        self.cap_sim_widget.set_cap_stats(
            stats.get("capacitor", 0.0),
            stats.get("cap_recharge", 0.0),
            stats.get("cap_sim", {}),
        )
        self.mobility_widget.set_mobility(stats.get("mobility", {}), stats.get("targeting", {}))
        if self.fitting_subsystem is not None:
            self.fitting_subsystem.publish_computed_stats(
                hull,
                self.fit_name_edit.text().strip(),
                stats,
            )
        warns = []
        if not stats["cpu_ok"]:
            warns.append("CPU overloaded")
        if not stats["pg_ok"]:
            warns.append("Powergrid overloaded")
        if not stats["cal_ok"]:
            warns.append("Calibration exceeded")
        info = self._current_hull_info() or {}
        highs = self._slot_names("high")
        from subsystems.fitting.stats import is_turret_module, is_launcher_module
        t_count = sum(1 for m in highs if is_turret_module(m))
        l_count = sum(1 for m in highs if is_launcher_module(m))
        tm = info.get("turret_hardpoints")
        lm = info.get("launcher_hardpoints")
        if tm is not None and t_count > int(tm):
            warns.append(f"Turret hardpoints {t_count}/{tm}")
        if lm is not None and l_count > int(lm):
            warns.append(f"Launcher hardpoints {l_count}/{lm}")
        if warns:
            self.fit_status.setText("  ·  ".join(warns))
            self.fit_status.setStyleSheet("color:#f07178; font-size:11px; font-weight:bold; border:none;")
        else:
            leftover_cpu = stats["cpu_output"] - stats["cpu_used"]
            leftover_pg = stats["pg_output"] - stats["pg_used"]
            self.fit_status.setText(
                f"Fit is legal (Dogma verified)  ·  {leftover_cpu:.1f} tf / {leftover_pg:.1f} MW remaining"
            )
            self.fit_status.setStyleSheet("color:#86efac; font-size:11px; border:none;")
        self._refresh_cargo_list()

    def _fill_from_parsed(self, parsed: Dict[str, Any]):
        hull = parsed.get("hull_name") or ""
        overflow_notes: List[str] = []

        self.hull_combo.blockSignals(True)
        self.fit_name_edit.blockSignals(True)
        try:
            if hull:
                idx = self.hull_combo.findText(hull)
                if idx < 0:
                    self.hull_combo.setEditText(hull)
                else:
                    self.hull_combo.setCurrentIndex(idx)
                info = lookup_ship(hull)
                if info:
                    highs = int(info.get("high_slots") or 8)
                    mids = int(info.get("mid_slots") or 8)
                    lows = int(info.get("low_slots") or 8)
                    rigs = int(info.get("rig_slots") or 3)
                    subs = int(info.get("subsystem_slots") or 0)
                    cname = info.get("canonical_name", hull)
                    self.ship_title.setText(cname)
                    self.sil_name.setText(cname)
                    self.sil_class.setText(f"{info.get('class', '')}  ·  {info.get('faction', '')}")
                    self.hull_meta.setText(
                        f"{info.get('class', '')}  ·  {info.get('role', '')}\n"
                        f"Turrets {info.get('turret_hardpoints', '?')}  ·  "
                        f"Launchers {info.get('launcher_hardpoints', '?')}"
                    )
                    self._rebuild_slots(highs, mids, lows, rigs, subs)
                else:
                    self._rebuild_slots(8, 8, 8, 3, 0)

            self.fit_name_edit.setText(parsed.get("fit_name") or "Custom Fit")

            mapping = {
                "high": parsed.get("high_slots_raw") or parsed.get("high_slots") or [],
                "mid": parsed.get("mid_slots_raw") or parsed.get("mid_slots") or [],
                "low": parsed.get("low_slots_raw") or parsed.get("low_slots") or [],
                "rig": parsed.get("rig_slots") or [],
                "sub": parsed.get("subsystems") or [],
            }
            fitted_so_far: List[str] = []
            for kind, mods in mapping.items():
                buttons = self.slot_buttons.get(kind, [])
                btn_idx = 0
                for mod in mods:
                    if not mod:
                        continue
                    if btn_idx >= len(buttons):
                        overflow_notes.append(f"Dropped {mod}: No empty {kind} slot remaining.")
                        continue
                    ok, reason = validate_module_fit(hull, fitted_so_far, mod)
                    if not ok:
                        overflow_notes.append(f"Rejected {mod}: {reason}")
                        continue
                    buttons[btn_idx].set_module(mod)
                    fitted_so_far.append(mod)
                    btn_idx += 1
                while btn_idx < len(buttons):
                    buttons[btn_idx].set_empty()
                    btn_idx += 1

            self.drones = list(parsed.get("drones") or [])
            self.cargo = list(parsed.get("cargo_items") or [])
        finally:
            self.hull_combo.blockSignals(False)
            self.fit_name_edit.blockSignals(False)

        self._refresh_cargo_list()
        self._after_fit_change()
        if overflow_notes:
            QMessageBox.warning(
                self,
                "Fitting",
                "Imported with warnings:\n" + "\n".join(overflow_notes),
            )

    def _import_eft(self):
        text = ""
        clip = QApplication.clipboard().text().strip()
        if _looks_like_eft(clip):
            text = clip
        else:
            dlg = PasteEftDialog(self)
            if dlg.exec() == QDialog.DialogCode.Accepted:
                text = dlg.text().strip()
            if not text:
                path, _ = QFileDialog.getOpenFileName(
                    self, "Import EFT", "", "Text (*.txt);;All Files (*.*)"
                )
                if not path:
                    return
                try:
                    with open(path, "r", encoding="utf-8", errors="replace") as fh:
                        text = fh.read(1_048_576).strip()
                except OSError as exc:
                    log_diagnostic_error(
                        AURAErrorCode.ERR_4003_CACHE_IO_ERROR,
                        exc,
                        f"FittingLabWidget._import_eft({path})",
                    )
                    QMessageBox.warning(self, "Fitting", f"Could not read file:\n{exc}")
                    return
        if not text:
            return
        parsed = FittingParser.parse(text)
        if not parsed or parsed.get("error"):
            QMessageBox.warning(self, "Fitting", "Could not parse EFT text.")
            return
        self._fill_from_parsed(parsed)

    def load_eft_string(self, text: str) -> bool:
        """Parses and loads an EFT formatted string into the fitting slots."""
        if not text or not text.strip():
            return False
        parsed = FittingParser.parse(text)
        if not parsed or parsed.get("error"):
            return False
        self._fill_from_parsed(parsed)
        return True

    @property
    def fit_text(self):
        """Compatibility property for external exporters."""
        return self.eft_edit

    def _export_eft_file(self):
        text = self.current_eft()
        path, _ = QFileDialog.getSaveFileName(
            self, "Export EFT", "fit.txt", "Text (*.txt);;All Files (*.*)"
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
        except OSError as exc:
            log_diagnostic_error(
                AURAErrorCode.ERR_4003_CACHE_IO_ERROR,
                exc,
                f"FittingLabWidget._export_eft_file({path})",
            )
            QMessageBox.warning(self, "Fitting", f"Could not write file:\n{exc}")

    def _evaluate(self):
        text = self.current_eft()
        parsed = FittingParser.parse(text)
        if not parsed or parsed.get("error"):
            QMessageBox.warning(self, "Fitting", "Fit is empty or unrecognized.")
            return
        self.evaluate_requested.emit(text, parsed, self.role_combo.currentText())
