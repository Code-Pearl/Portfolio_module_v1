
# A omdular portfolio 

portfolio_system/
├── data_manager.py          # Downloads + caches data (Parquet + SQLite)
├── strategies/
│   ├── __init__.py
│   ├── weekly_rotation.py   # Your original + low-vol version
│   └── mean_reversion.py    # You can add more later
├── regime/
│   ├── __init__.py
│   └── vix_filter.py        # Turns strategies ON/OFF based on VIX
├── portfolio/
│   ├── __init__.py
│   └── risk_parity.py       # Advanced position sizing
└── run_backtest.py          # Main file — mix and match everything


# Example: Run Weekly Rotation + VIX filter + Risk Parity sizing
result = run_strategy(
    strategy="weekly_lowvol",
    regime_filter="vix_low",      # only trade when VIX < 20
    sizing="risk_parity",
    universe="sp500_top80"
)



# post structure ( 3.12.25)
portfolio_system/
├── data_manager.py
├── strategies/
│   ├── __init__.py          (can be empty)
│   └── weekly_rotation.py
├── regime/
│   ├── __init__.py
│   └── vix_filter.py
└── run_backtest.py

# 3.12.25 v_2
textMODULAR/
├── data_manager.py
├── run_master.py
├── data_cache/
├── regime/
│   ├── __init__.py          ← YOU JUST CREATED THIS
│   └── vix_filter.py
└── strategies/
    ├── __init__.py          ← AND THIS ONE
    ├── weekly_rotation.py
    └── tlt_tom.py


    portfolio_system/
├── data_manager.py # Downloads + caches data (Parquet + SQLite)
├── strategies/
│ ├── init.py
│ ├── weekly_rotation.py # Your original + low-vol version
│ └── mean_reversion.py # You can add more later
├── regime/
│ ├── init.py
│ └── vix_filter.py # Turns strategies ON/OFF based on VIX
├── portfolio/
│ ├── init.py
│ └── risk_parity.py # Advanced position sizing
└── run_backtest.py # Main file — mix and match everything