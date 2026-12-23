@echo off
title Plan fuer Brigitte und Martin
python -I "%~dp0werkzeug\plan.py"
if errorlevel 1 pause
