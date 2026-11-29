"""Smoke-check the Tk interface with isolated progress and a temporary game log."""
import os
import runpy
import tempfile
import tkinter as tk
from pathlib import Path

with tempfile.TemporaryDirectory() as temporary:
    os.environ['APPDATA'] = temporary
    tk.Tk.mainloop = lambda self: None
    app = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'assistant.py'))
    root = app['root']
    root.update_idletasks()
    app['fit_enabled'].set(False)
    app['auto_size']()
    assert app['manual'].get()
    app['fit_enabled'].set(True)
    app['auto_size']()
    assert not app['manual'].get()
    app['change_font'](1)
    assert app['font_size'].get() == 12
    app['language'].set('fr')
    app['switch_language']()
    assert app['tr']('Fit window to content') == 'Adapter la fenêtre au contenu'
    app['language'].set('en')
    app['switch_language']()
    app['open_setup']()
    assert app['open_setup'].__globals__['setup'].winfo_exists()
    app['open_setup'].__globals__['setup'].destroy()
    game_log = Path(temporary) / 'game' / 'logs' / 'Client.txt'
    app['poll'].__globals__['log'] = str(game_log)
    app['poll']()
    assert 'Waiting for Client.txt' in app['status'].get()
    game_log.parent.mkdir(parents=True)
    game_log.write_text('', encoding='utf-8')
    app['poll']()
    assert 'Log connected' in app['status'].get()
    app['save']()
    assert (Path(temporary) / 'PoE2Assistant' / 'progress_v24.json').is_file()
    root.destroy()
print('Interface smoke check passed')
