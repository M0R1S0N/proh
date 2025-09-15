#!/bin/bash
export PYTHONUTF8=1
uvicorn app.main:app --host 0.0.0.0 --port 8000
