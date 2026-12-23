@echo off
rem Roda o robo de vagas com dois cliques.
rem Na primeira vez, tambem instala o que falta. (Sem acentos de proposito.)
title Robo de vagas
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" goto bibliotecas
echo Primeira vez neste computador: preparando o ambiente...
python -m venv .venv
if errorlevel 1 goto sem_python

:bibliotecas
".venv\Scripts\python.exe" -c "import requests, openpyxl" 2>nul
if not errorlevel 1 goto rodar
echo Instalando as bibliotecas. Pode levar alguns minutos...
".venv\Scripts\python.exe" -m pip install --quiet --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto sem_bibliotecas

:rodar
".venv\Scripts\python.exe" robo.py
set RESULTADO=%errorlevel%
echo.
if "%RESULTADO%"=="0" echo Pronto! Agora abra a planilha vagas.xlsx.
if not "%RESULTADO%"=="0" echo Algo deu errado. Leia a mensagem acima.
goto fim

:sem_python
echo.
echo Nao consegui usar o Python. Instale o Python 3.12 ou mais novo em python.org
echo e marque a opcao "Add python.exe to PATH" na instalacao.
set RESULTADO=1
goto fim

:sem_bibliotecas
echo.
echo Nao consegui instalar as bibliotecas. Confira a internet e tente de novo.
set RESULTADO=1

:fim
echo.
pause
exit /b %RESULTADO%
