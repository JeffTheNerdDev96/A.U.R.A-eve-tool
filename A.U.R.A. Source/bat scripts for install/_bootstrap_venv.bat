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
rem Shared venv bootstrap for hardware setup bats. Sets PYTHON_EXE for the caller.

set "BAT_DIR=%~dp0"
set "SOURCE_DIR=%~dp0.."
set "AURA_VERSION=v1.0-beta"
for /f "tokens=2 delims==" %%A in ('findstr /r "^VERSION *= *" "%SOURCE_DIR%\core\version.py" 2^>nul') do (
    for /f "tokens=1 delims= " %%B in ("%%~A") do set "AURA_VERSION=%%~B"
)
set "REQ_DIR=%SOURCE_DIR%\requirements\"
set "PYTHON_EXE=%REQ_DIR%venv\Scripts\python.exe"
set "RUNTIME_PY=%SOURCE_DIR%\runtime\python.exe"
set "PY_CHECK=%REQ_DIR%_check_py312.py"

if exist "%PYTHON_EXE%" (
    "%PYTHON_EXE%" "%PY_CHECK%" >nul 2>nul
    if errorlevel 1 (
        echo [!] Existing virtual environment is running an unsupported Python version.
        if not "%AURA_UNATTENDED%"=="1" (
            set /p "REBUILD_VENV=Move existing venv to venv.bak and rebuild with Python 3.12? [Y/n]: "
            if /i "%REBUILD_VENV%"=="n" (
                echo [X] Aborted by user. Existing virtual environment preserved.
                exit /b 1
            )
        )
        echo [!] Backing up existing virtual environment to venv.bak...
        if exist "%REQ_DIR%venv.bak" rmdir /s /q "%REQ_DIR%venv.bak"
        move "%REQ_DIR%venv" "%REQ_DIR%venv.bak" >nul
        if errorlevel 1 (
            echo [X] Could not move existing venv (files may be in use). Close A.U.R.A. and retry.
            exit /b 1
        )
    )
)

if exist "%PYTHON_EXE%" goto :BOOTSTRAP_OK

echo [!] Initializing clean Python 3.12 virtual environment at %REQ_DIR%venv...
if exist "%RUNTIME_PY%" (
    "%RUNTIME_PY%" -m venv "%REQ_DIR%venv"
    goto :AFTER_CREATE
)

py -3.12 -m venv "%REQ_DIR%venv" 2>nul
if %ERRORLEVEL% EQU 0 goto :AFTER_CREATE

python "%PY_CHECK%" 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [X] Error: Python 3.12+ is required. Found an unsupported Python version.
    echo [!] Please install Python 3.12 64-bit from python.org or run AURA_Setup_%AURA_VERSION%.exe.
    exit /b 1
)
python -m venv "%REQ_DIR%venv"

:AFTER_CREATE
if not exist "%PYTHON_EXE%" (
    echo [X] Error: Failed to create the Python 3.12 virtual environment.
    exit /b 1
)

:BOOTSTRAP_OK
exit /b 0
