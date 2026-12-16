@echo off
cd /d "%~dp0"
python -m unittest discover -s tests -v
if errorlevel 1 exit /b 1
for %%S in (1 2 3 4 5) do (
    echo ==== Stage %%S ====
    python -m src.main config.yaml --stage %%S
    if errorlevel 1 exit /b 1
)
python -m src.main examples/test-A-filtered.yaml --stage 5
if errorlevel 1 exit /b 1
for %%P in (musl zlib xz-libs) do (
    echo ==== Offline APK example: %%P ====
    python -m src.main examples/%%P.yaml --offline-index examples/alpine_snapshot.txt
    if errorlevel 1 exit /b 1
)
