# Collect only the native LVGL ABI and the Test7 drag helpers, not its hooks.
from pathlib import Path
import os
s=(Path(os.environ['D7'])/'source/it32_zoom_step.c').read_text().splitlines(True)
parts=[(1,28),(89,98),(101,121),(354,357),(503,505),(635,648),(652,674),(877,907),(2894,2914)]
for i,j in parts: print(i,j,s[i-1].strip(),s[j-1].strip())
Path('native.h').write_text('/* Native drawing ABI and helpers from supplied Test7. */\nextern unsigned lv_tick_get(void);\n'+''.join(''.join(s[i-1:j]) for i,j in parts))
