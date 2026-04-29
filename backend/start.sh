#!/bin/bash
cd /home/tiancheng/projects/math/backend
export BIND_ADDR=100.84.99.3
export PORT=5002
export DB_PATH=/tmp/mathematicians.db
exec /home/tiancheng/projects/math/backend/.venv/bin/python main.py
