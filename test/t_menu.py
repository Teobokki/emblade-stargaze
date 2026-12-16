import os
_h = "/workspace/emblade-stargaze/test/es_h.py"
exec(open(_h).read())
es_run(START[:1] + [(0.5, lambda: (app.show_menu(), shot("main_menu"))), (0.3, lambda: app.userExit())])
