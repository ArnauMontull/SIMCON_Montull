# runs_extra
- Relanzar (reanudable, salta lo que tenga DONE.flag): desde SIMCON_MONTULL, `C:\LIFE_OS\.venv\Scripts\python.exe sweep_extra.py --workers 10 --deadline 00:35`.
- Desacoplado: `Start-Process -WindowStyle Hidden` con salida a runs_extra\sweep.log y sweep.err (PID en PID.txt).
- Al acabar llama solo a presentacion\plots_extra.py y avisa por Telegram.
- Rehacer gráficas: `.venv\Scripts\python.exe presentacion\plots_extra.py` (PNG en presentacion\assets\x_*.png).
- Datos: runs_extra\master_summary.csv, log en runs_extra\sweep_extra.log. Corte horario: no lanza corridas nuevas tras --deadline.
