#!/bin/bash
cd "$(dirname "$0")"
python3 ./verify_firmware.py "$@"
read -n 1 -s -r -p "按任意键退出..."
echo
