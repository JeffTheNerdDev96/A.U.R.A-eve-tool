@echo off
:: ============================================================================
:: Adaptive Underworld Recon Array (A.U.R.A.)
:: Copyright (C) 2026 JeffTheNerdDev96
::
:: SPDX-License-Identifier: AGPL-3.0-or-later
:: SPDX-FileCopyrightText: 2026 JeffTheNerdDev96
::
:: This program is free software: you can redistribute it and/or modify
:: it under the terms of the GNU Affero General Public License as published by
:: the Free Software Foundation, either version 3 of the License, or
:: (at your option) any later version.
::
:: This program is distributed in the hope that it will be useful,
:: but WITHOUT ANY WARRANTY; without even the implied warranty of
:: MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
:: GNU Affero General Public License for more details.
::
:: You should have received a copy of the GNU Affero General Public License
:: along with this program.  If not, see <https://www.gnu.org/licenses/>.
:: ============================================================================
setlocal
set "SCRIPT_DIR=%~dp0"
set "REQ_DIR=%~dp0..\requirements\"
set "AURA_UNATTENDED=0"
if /i "%~1"=="--unattended" set "AURA_UNATTENDED=1"

echo ===================================================================
echo   Intel NPU ^& Arc GPU Hardware Acceleration Setup for A.U.R.A.
echo ===================================================================
echo [!] Installing OpenVINO ^& Core PyQt6 for Intel AI Boost NPU...
echo.

call "%SCRIPT_DIR%_bootstrap_venv.bat"
if %ERRORLEVEL% NEQ 0 goto :FINISH
set "PYTHON_EXE=%REQ_DIR%venv\Scripts\python.exe"

"%PYTHON_EXE%" -m pip install --prefer-binary -r "%REQ_DIR%requirements-intel-npu.txt"
if %ERRORLEVEL% NEQ 0 goto :FINISH
"%PYTHON_EXE%" -m pip install --no-deps --prefer-binary -r "%REQ_DIR%requirements-nodeps.txt"
if %ERRORLEVEL% NEQ 0 goto :FINISH
call "%SCRIPT_DIR%_install_llama_wheel.bat" cpu
if %ERRORLEVEL% NEQ 0 goto :FINISH
"%PYTHON_EXE%" "%REQ_DIR%write_hardware_profile.py" intel_npu --llama-wheel %AURA_LLAMA_WHEEL%
if %ERRORLEVEL% NEQ 0 goto :FINISH
"%PYTHON_EXE%" "%REQ_DIR%_check_drivers.py" --profiles intel_npu

echo.
echo [OK] Intel NPU OpenVINO setup complete. Launch run.bat to start A.U.R.A.

:FINISH
if not "%AURA_UNATTENDED%"=="1" pause
exit /b %ERRORLEVEL%
