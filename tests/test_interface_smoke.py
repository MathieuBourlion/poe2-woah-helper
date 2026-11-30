"""Smoke-check the Tk interface with isolated progress and a temporary game log."""
import os
import runpy
import tempfile
import tkinter as tk
from pathlib import Path
from types import SimpleNamespace

with tempfile.TemporaryDirectory() as temporary:
    os.environ['APPDATA'] = temporary
    tk.Tk.mainloop = lambda self: None
    app = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'assistant.py'))
    root = app['root']
    root.update_idletasks()
    assert app['objective_title'].cget('text') == 'OBJECTIVES'
    assert app['actlabel'].cget('textvariable') == str(app['status'])
    assert app['combo'].get().startswith('A1 · ')
    assert 'Lvl 1' in app['combo'].get()
    assert app['tasks'].winfo_children()
    for kind in ('normal', 'optional', 'permanent', 'gem', 'cue', 'travel', 'first_character'):
        app['move'](next(i for i, area in enumerate(app['GUIDE']) if any(t['kind'] == kind for t in area['tasks'])))
        task_index = next(j for j, task in enumerate(app['GUIDE'][app['idx'].get()]['tasks']) if task['kind'] == kind)
        row = app['tasks'].winfo_children()[task_index]
        assert row.winfo_children()[0].cget('bg') == app['TASK_KINDS'][kind][1]
    app['move'](0)
    app['checks']['0:0'] = True
    app['render']()
    assert app['progress'].cget('text').startswith('1 of ')
    assert app['tasks'].winfo_children()[0].label.cget('font')
    app['combo'].current(1)
    app['combo'].event_generate('<<ComboboxSelected>>')
    assert app['idx'].get() == 1
    assert app['combo'].get().startswith('A1 · ' + app['D'][1][0])
    regex_button, _, regex_content = app['tool_sections']['regex']
    build_button, _, build_content = app['tool_sections']['build']
    assert not regex_content.winfo_manager() and not build_content.winfo_manager()
    original_width = root.winfo_width()
    app['toggle_tool']('regex')
    root.update_idletasks()
    assert regex_content.winfo_manager() == 'pack'
    assert root.winfo_width() == original_width
    preset, output, copy_button, _ = regex_content.winfo_children()
    assert list(preset['values']) == ['Boots with movement speed', 'Item with Life', 'Item with Spirit']
    assert preset.instate(['readonly'])
    assert output.get() == r'"\d+% i.+mov"'
    for index, pattern in enumerate((r'"\d+% i.+mov"', r'"\d.+m life"', '"o sp"')):
        preset.current(index)
        preset.event_generate('<<ComboboxSelected>>')
        assert output.get() == pattern
        copy_button.invoke()
        assert root.clipboard_get() == pattern

    app['toggle_tool']('build')
    assert build_content.winfo_manager() == 'pack'
    app['fit']()
    root.update_idletasks()
    assert build_button.winfo_rooty() + build_button.winfo_height() <= root.winfo_rooty() + root.winfo_height()
    assert build_content.winfo_rooty() + build_content.winfo_height() <= root.winfo_rooty() + root.winfo_height()
    app['toggle_tool']('regex')
    assert not regex_content.winfo_manager()
    app['move'](0)
    app['fit_enabled'].set(False)
    app['auto_size']()
    assert app['manual'].get()
    app['fit_enabled'].set(True)
    app['auto_size']()
    assert not app['manual'].get()
    app['locked'].set(True)
    app['update_lock_controls']()
    assert app['lock_status'].winfo_manager() == 'pack'
    assert app['lock_status'].cget('text').strip() == 'LOCKED'
    app['locked'].set(False)
    app['update_lock_controls']()
    assert not app['lock_status'].winfo_manager()
    app['resize_start'](SimpleNamespace(x_root=100, y_root=100))
    app['resize_move'](SimpleNamespace(x_root=120, y_root=120))
    assert app['manual'].get() and not app['fit_enabled'].get()
    app['fit_enabled'].set(True)
    app['auto_size']()
    app['change_font'](1)
    assert app['font_size'].get() == 12
    app['language'].set('fr')
    app['switch_language']()
    assert app['tr']('Fit window to content') == 'Adapter la fenêtre au contenu'
    assert app['objective_title'].cget('text') == 'OBJECTIFS'
    assert 'Outil de build' in build_button.cget('text')
    french_preset = regex_content.winfo_children()[0]
    assert list(french_preset['values']) == ['Bottes avec vitesse de déplacement', 'Objet avec de la vie', 'Objet avec de l’esprit']
    assert french_preset.current() == 2
    app['language'].set('en')
    app['switch_language']()
    assert 'Build tool' in build_button.cget('text')
    app['open_setup']()
    assert app['open_setup'].__globals__['setup'].winfo_exists()
    app['open_setup'].__globals__['setup'].destroy()
    app['options'].geometry('440x300')
    app['options'].deiconify()
    app['options'].update()
    assert app['settings_canvas'].cget('scrollregion')
    app['settings_canvas'].yview_moveto(1)
    app['scroll_wheel'](SimpleNamespace(widget=app['settings_canvas'], delta=120000))
    assert app['settings_canvas'].yview()[0] == 0.0
    game_log = Path(temporary) / 'game' / 'logs' / 'Client.txt'
    app['poll'].__globals__['log'] = str(game_log)
    app['poll']()
    assert 'Waiting for Client.txt' in app['status'].get()
    game_log.parent.mkdir(parents=True)
    game_log.write_text('', encoding='utf-8')
    app['poll']()
    assert 'Log connected' in app['status'].get()
    game_log.write_text('You have entered Clearfell.\n', encoding='utf-8')
    app['poll']()
    assert app['status'].get() == 'Detected area: Clearfell'
    app['language'].set('fr')
    app['switch_language']()
    assert app['status'].get() == 'Zone détectée : Clearfell'
    app['save']()
    assert (Path(temporary) / 'PoE2Assistant' / 'progress_v24.json').is_file()
    root.destroy()
print('Interface smoke check passed')
