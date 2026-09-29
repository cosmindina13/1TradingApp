# TradingTools

A suite of Python tools for NinjaTrader data analysis — covering market data import, time-region analysis, spike detection, and trade performance tracking.

Hermes Config
C:\Users\cosmin\AppData\Local\hermes\config.yaml

## Server start
streamlit run src/dashboard.py --server.port 8501 --server.headless true 2>&1

or

cd /e/1TradingApp/TradingTools && streamlit run src/dashboard.py --server.port 8501 --server.headless true 2>&1

TRADES transfer from .vsc to Trading_Index.md
  cd /e/1TradingApp/TradingTools/etl/trades_report && python csv_to_index_md.py

  cd "E:/1TradingApp/TradingTools/etl/trades_report" && python migrate_index_md.py --commit
---------------------------
python csv_to_index_md.py              # Update Index.md with latest CSV
python csv_to_index_md.py --dry-run    # Preview changes without writing
python csv_to_index_md.py --commit     # Update Index.md + commit graded trades to perf.db

cd E:/1TradingApp/TradingTools/etl/trades_report
python migrate_index_md.py --commit


-------------------------


Headroom Server

   cd C:/Users/cosmin/AppData/Local/hermes/skills/llm-ops/context-compression-proxy/scripts && ./headroom-proxy-windows.bash 8787

    curl -s http://127.0.0.1:8787/stats



Qwen 3.5 Server

# from the Startup folder bat (or run llama-server directly with the 64K flag)
 C:\Users\cosmin\AppData\Local\Microsoft\WinGet\Packages\ggml.llamacpp_Microsoft.Winget.Source_8wekyb3d8bbwe\llama-server.exe" \
  -m "E:\1TradingApp\models\qwen3.5-9b\Qwen3.5-9B-Q4_K_M.gguf" \
  --ctx-size 65536 -ngl 99 --threads 8 --host 127.0.0.1 --port 8081 \
  --jinja --reasoning off --temp 0.7




 Can you have access to vision to scan some images?

 Can you scan the website to determin its  documentation?

 



Random Rules
---------------------

Transition perior seems to last 6-9min.

