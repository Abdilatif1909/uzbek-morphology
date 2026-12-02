@echo off
REM SuPar fold-1 trial: minimal CLI (available options only)

setlocal enabledelayedexpansion

set "PROJECT_ROOT=D:\Maqolar\uzbek-morphology"
set "TRAIN_FILE=%PROJECT_ROOT%\data\splits\v4\fold1_train.conllu"
set "VALID_FILE=%PROJECT_ROOT%\data\splits\v4\fold1_valid.conllu"

REM Activate venv-supar
call "%PROJECT_ROOT%\venv-supar\Scripts\activate.bat"

REM SuPar CLI - available options: train, dev, test, encoder, build
REM Note: --epochs, --batch-size, --seed NOT available in CLI; would require config file or Python API
echo [SuPar fold-1 trial] Training with minimal CLI options
echo [train] %TRAIN_FILE%
echo [dev] %VALID_FILE%
echo [encoder] lstm (default for siyosat grid)
echo [NOTE] CLI has no --epochs, --batch-size, --seed; using defaults
echo.

python -m supar.cmds.dep.biaffine train ^
  --train "%TRAIN_FILE%" ^
  --dev "%VALID_FILE%" ^
  --test "" ^
  --encoder lstm ^
  --build

endlocal

