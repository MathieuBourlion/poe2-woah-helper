"""Smoke-check the Tk interface with isolated progress and a temporary game log."""
import os
import json
import runpy
import tempfile
import tkinter as tk
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

with tempfile.TemporaryDirectory() as temporary:
    os.environ['APPDATA'] = temporary
    tk.Tk.mainloop = lambda self: None
    app = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'assistant.py'))
    root = app['root']
    root.update_idletasks()
    regex_button, _, regex_content = app['tool_sections']['regex']
    assert not regex_content.winfo_ismapped()
    assert regex_button.cget('text').startswith('▸ ')
    regex_button.invoke()
    assert app['objective_title'].cget('text') == 'OBJECTIVES'
    assert not app['actlabel'].cget('text')
    assert app['previous'].cget('state') == 'disabled'
    assert app['nxt'].cget('text') == app['D'][1][0] + ' ›'
    assert app['fit_enabled'].get()
    assert app['area_source'].cget('text') == 'Manual'
    assert all(app[name].winfo_manager() == 'pack' for name in ('lock_button', 'settings_button', 'close_button'))
    assert app['combo'].get().startswith('A1 · ')
    assert 'Lvl 1' in app['combo'].get()
    assert app['combo'].master == app['lock_button'].master
    assert app['area_source'].winfo_rooty() >= app['header'].winfo_rooty() + app['header'].winfo_height()
    root.tk.call('ttk::combobox::Post', app['combo'])
    root.update()
    dropdown_scrollbar = str(app['combo']) + '.popdown.f.sb'
    for scrollbar in (dropdown_scrollbar, app['scroll'], app['settings_scroll']):
        assert str(root.tk.call(scrollbar, 'cget', '-orient')) == 'vertical'
        assert not root.tk.call(scrollbar, 'cget', '-style')
    scrollbar_layout = app['style'].layout('Vertical.TScrollbar')
    assert scrollbar_layout[0][1]['children'] == [('Vertical.Scrollbar.thumb', {'sticky': 'nswe'})]
    assert root.tk.call('winfo', 'ismapped', dropdown_scrollbar)
    assert app['style'].lookup('Overlay.TCombobox', 'background', ('pressed',)) == '#302720'
    root.tk.call('ttk::combobox::Unpost', app['combo'])
    assert app['tasks'].winfo_children()
    assert app['tasks'].winfo_children()[0].winfo_children()[0].cget('style') == 'Objective.TCheckbutton'
    for kind in ('normal', 'optional', 'permanent', 'gem', 'cue', 'travel', 'first_character'):
        app['move'](next(i for i, area in enumerate(app['GUIDE']) if any(t['kind'] == kind for t in area['tasks'])))
        task_index = next(j for j, task in enumerate(app['GUIDE'][app['idx'].get()]['tasks']) if task['kind'] == kind)
        row = app['tasks'].winfo_children()[task_index]
        type_label = row.winfo_children()[0] if kind == 'cue' else row.label.master.winfo_children()[1]
        assert type_label.cget('fg') == app['TASK_KINDS'][kind][1]
        assert type_label.cget('bg') == row.cget('bg')
    app['move'](0)
    app['checks']['0:0'] = True
    app['render']()
    assert app['progress'].cget('text').startswith('1 of ')
    assert app['tasks'].winfo_children()[0].label.cget('font')
    app['tasks'].winfo_children()[0].winfo_children()[0].invoke()
    assert not app['checks']['0:0']
    app['combo'].current(1)
    app['combo'].event_generate('<<ComboboxSelected>>')
    assert app['idx'].get() == 1
    assert app['style'].lookup('Overlay.TCombobox', 'bordercolor', ('focus', 'readonly')) == '#211c18'
    assert app['previous'].cget('text') == '‹ ' + app['D'][0][0]
    assert app['combo'].get().startswith('A1 · ' + app['D'][1][0])
    assert list(app['tool_sections']) == ['regex', 'build', 'other']
    build_button, _, build_content = app['tool_sections']['build']
    assert not build_content.winfo_manager()
    build_button.invoke()
    assert build_content.winfo_manager()
    build_path = Path(temporary) / 'Sample.build'
    build_path.write_text(json.dumps({
        'name': 'Sample build',
        'skills': [{'id': 'SkillGemEntangle', 'level_interval': [1, 100],
                    'support_skills': [{'id': 'SupportGemHeft', 'level_interval': [1, 100]}]},
                   {'id': 'SkillGemSpark', 'level_interval': [1, 100]}],
        'passives': [
            {'id': f'passive{i}', 'level_interval': [1, 100],
             'additional_text': f'Next node: {name}'}
            for i, name in enumerate(
                ('Spell Area of Effect', 'Spell Area of Effect', 'Reverberation',
                 'Plant Skill Damage', 'Cast Speed', 'Plant Skill Damage',
                 'Return to Nature', 'Cast Speed', 'Erraticism', ''),
                1,
            )
        ],
        'inventory_slots': [{'inventory_id': 'Boots1', 'level_interval': [1, 100],
                             'additional_text': 'Boots\nStat Priority\n1. Movement Speed'}],
    }), encoding='utf-8')
    with patch('tkinter.filedialog.askopenfilename', return_value=str(build_path)):
        build_content.winfo_children()[1].invoke()
    globals_ = app['render_build'].__globals__
    assert globals_['build_data']['name'] == 'Sample build'
    assert json.loads(app['S'].read_text(encoding='utf-8'))['build_path'] == str(build_path)
    tabs = globals_['build_tabs']
    assert [tabs.tab(tab, 'text') for tab in tabs.tabs()] == ['Skills', 'Passives', 'Gear']
    tab_buttons = build_content.winfo_children()[1].winfo_children()
    tab_buttons[1].invoke()
    root.update()
    assert tabs.select() == tabs.tabs()[1]
    assert tab_buttons[1].cget('fg') == '#dfbf8c'
    root.geometry(f'400x{root.winfo_height()}')
    root.update_idletasks()
    passive_view = tabs.nametowidget(tabs.tabs()[1]).build_scroll
    passive_body = passive_view.winfo_children()[0]
    header, level_row, passive_list = passive_body.winfo_children()
    summary = globals_['passive_summary']
    menu = header.winfo_children()[0]
    assert not level_row.winfo_manager()
    collapsed_passives_height = passive_view.winfo_height()
    menu.invoke()
    assert level_row.winfo_manager()
    root.update()
    assert passive_view.winfo_height() > collapsed_passives_height
    assert level_row.winfo_children()[1].cget('bg') == '#302720'
    app['build_level'].set('12')
    estimate = level_row.winfo_children()[2]
    assert estimate.cget('text') == 'Area estimate'
    estimate.invoke()
    assert app['build_level'].get() == ''
    menu.invoke()
    assert not level_row.winfo_manager()
    skill_view = tabs.nametowidget(tabs.tabs()[0]).build_scroll
    skill_row, second_skill = skill_view.winfo_children()[0].winfo_children()
    tab_buttons[0].invoke()
    root.update()
    collapsed_skills_height = skill_view.winfo_height()
    _, skill_scrollbar = skill_view.master.winfo_children()
    assert not skill_scrollbar.winfo_manager()
    details, skill_button = skill_row.winfo_children()
    assert not details.winfo_manager()
    skill_button.invoke()
    assert details.winfo_children()[0].cget('text') == 'Heft'
    assert details.winfo_manager()
    root.update()
    assert skill_view.winfo_height() == collapsed_skills_height
    assert skill_view.yview()[1] < 1
    assert skill_scrollbar.winfo_ismapped()
    second_details, second_button = second_skill.winfo_children()
    second_button.invoke()
    assert second_details.winfo_manager()
    assert not details.winfo_manager()
    second_button.invoke()
    root.update()
    assert not skill_scrollbar.winfo_manager()
    assert skill_view.yview() == (0, 1)
    gear_view = tabs.nametowidget(tabs.tabs()[2]).build_scroll
    tab_buttons[2].invoke()
    root.update()
    collapsed_gear_height = gear_view.winfo_height()
    category = gear_view.winfo_children()[0].winfo_children()[0]
    slots, category_button = category.winfo_children()
    assert category_button.cget('text') == '▸ Armour'
    assert not slots.winfo_manager()
    category_button.invoke()
    gear_details, slot_button = slots.winfo_children()[0].winfo_children()
    assert slot_button.cget('text') == '▸ Boots'
    assert not gear_details.winfo_manager()
    slot_button.invoke()
    assert [label.cget('text') for label in gear_details.winfo_children()] == ['Boots', '1. Movement Speed']
    root.update()
    assert gear_view.winfo_height() == collapsed_gear_height
    assert gear_view.yview()[1] < 1
    tab_buttons[1].invoke()
    assert int(tabs.cget('height')) == passive_body.winfo_reqheight()
    root.update()
    assert passive_view.winfo_height() == passive_body.winfo_reqheight()
    assert passive_view.winfo_height() > collapsed_gear_height
    app['build_level'].set('4')
    first, second = passive_list.winfo_children()
    assert [label.cget('text') for label in first.winfo_children()] == ['Reverberation']
    assert first.winfo_children()[0].cget('style') == 'Heading.TLabel'
    assert [label.cget('text') for label in second.winfo_children()] == [
        'Plant Skill Dmg, Cast Speed, Plant Skill Dmg', 'Return to Nature'
    ]
    app['build_level'].set('6')
    assert [[label.cget('text') for label in row.winfo_children()]
            for row in passive_list.winfo_children()] == [
        ['passive1, Spell AoE ×2', 'Reverberation'],
        ['Cast Speed, Plant Skill Dmg', 'Return to Nature'],
        ['Cast Speed', 'Erraticism'],
    ]
    app['build_level'].set('20')
    last, = passive_list.winfo_children()
    assert [label.cget('text') for label in last.winfo_children()] == [
        'Cast Speed', 'Erraticism'
    ]
    root.update_idletasks()
    assert passive_body.winfo_height() == passive_view.winfo_height()
    passive_view.yview_scroll(-3, 'units')
    assert passive_view.canvasy(0) == 0
    app['build_level'].set('10')
    reward_area, reward_task = next(
        (area, task) for area, zone in enumerate(app['GUIDE'])
        for task, entry in enumerate(zone['tasks'])
        if '+2 Weapon Set Passive Skill Points' in entry['text']
    )
    app['move'](reward_area - 1)
    assert '9 pts (9 level + 0 quest)' in summary.cget('text')
    app['move'](reward_area)
    key = f'{reward_area}:{reward_task}'
    assert not app['checks'].get(key)
    assert '11 pts (9 level + 2 quest)' in summary.cget('text')
    app['mark'](key, tk.BooleanVar(value=True))
    assert '11 pts (9 level + 2 quest)' in summary.cget('text')
    del app['checks'][key]
    app['build_level'].set('')
    caverns = next(i for i, zone in enumerate(app['GUIDE']) if zone['label'] == 'Singing Caverns')
    app['move'](caverns, detected=True)
    assert summary.cget('text') == (
        'Est. Lv 42 · 47 pts (41 level + 6 quest)'
    )
    prison = next(i for i, zone in enumerate(app['GUIDE']) if zone['label'] == 'Abandoned Prison')
    app['move'](prison, detected=True)
    baseline = summary.cget('text')
    assert baseline.startswith('Est. Lv 44 · 49 pts')
    journey = next(i for i, zone in enumerate(app['GUIDE']) if zone['label'] == "Journey's End")
    app['move'](journey)
    assert summary.cget('text').startswith('Est. Lv 48 · 55 pts')
    app['move'](caverns)
    assert summary.cget('text') == baseline
    app['move'](prison)
    assert summary.cget('text') == baseline
    app['move'](1)
    build_button.invoke()
    app['remove_build']()
    assert not build_content.winfo_manager()
    root.geometry(f'400x{root.winfo_height()}')
    root.update_idletasks()
    original_width = root.winfo_width()
    app['toggle_tool']('regex')
    assert not regex_content.winfo_manager()
    app['toggle_tool']('regex')
    root.update()
    assert regex_content.winfo_manager() == 'pack'
    assert root.winfo_width() == original_width
    assert regex_content.winfo_rooty() + regex_content.winfo_height() <= root.winfo_rooty() + root.winfo_height()
    *preset_buttons, custom_button, confirmation = regex_content.winfo_children()
    assert [button.cget('text') for button in preset_buttons] == ['Life/Spirit', 'ES/Spirit', 'Speed boots']
    first, second, third = (button.winfo_y() for button in preset_buttons)
    assert first == second == third < custom_button.winfo_y()
    assert all(button.winfo_x() + button.winfo_reqwidth() <= regex_content.winfo_width()
               for button in preset_buttons)
    assert custom_button.cget('text') == 'Define custom ↗'
    with patch('webbrowser.open_new_tab') as open_tab:
        custom_button.invoke()
        open_tab.assert_called_once_with('https://poe2.re/vendor')
    assert confirmation.cget('text') == ''
    assert not confirmation.winfo_ismapped()
    divider = build_button.master.winfo_children()[0]
    assert divider.winfo_class() == 'TSeparator'
    assert 0 <= divider.winfo_rooty() - (custom_button.winfo_rooty() + custom_button.winfo_height()) <= 8
    for copy_button, pattern in zip(preset_buttons, (
        '"ent sp|m li|spirit" "!sceptre"',
        r'"\+.*energy shield|%.*energy shield|spirit"',
        r'"\d+% i.+mov"',
    )):
        assert copy_button.cget('image')
        assert str(copy_button.cget('compound')) == 'right'
        copy_button.invoke()
        assert root.clipboard_get() == pattern
        assert confirmation.cget('text') == 'Copied — paste it in the game.'
        assert confirmation.winfo_ismapped()

    app['fit']()
    root.update()
    assert regex_button.winfo_rooty() + regex_button.winfo_height() <= root.winfo_rooty() + root.winfo_height()
    assert regex_content.winfo_rooty() + regex_content.winfo_height() <= root.winfo_rooty() + root.winfo_height()
    app['toggle_tool']('regex')
    assert not regex_content.winfo_manager()
    app['move'](0)
    app['fit_enabled'].set(False)
    app['auto_size']()
    assert app['manual'].get()
    root.geometry('420x600')
    root.update()
    objective_canvas = app['canvas']
    assert app['tasks'].winfo_reqheight() < objective_canvas.winfo_height()
    assert not app['scroll'].winfo_manager()
    for delta in (120, -120):
        app['scroll_wheel'](SimpleNamespace(widget=objective_canvas, delta=delta))
        assert objective_canvas.canvasy(0) == 0
    longest_area = max(range(len(app['GUIDE'])), key=lambda i: len(app['GUIDE'][i]['tasks']))
    app['move'](longest_area)
    root.geometry('420x260')
    root.update()
    assert app['scroll'].winfo_manager() == 'pack'
    app['scroll_wheel'](SimpleNamespace(widget=objective_canvas, delta=-120))
    assert objective_canvas.canvasy(0) > 0
    root.geometry('420x600')
    app['move'](0)
    root.update()
    assert not app['scroll'].winfo_manager()
    assert objective_canvas.canvasy(0) == 0
    app['fit_enabled'].set(True)
    app['auto_size']()
    assert not app['manual'].get()
    app['lock_button'].event_generate('<Button-1>', x=14, y=14)
    assert app['locked'].get()
    assert app['lock_status'].winfo_manager() == 'pack'
    assert app['lock_status'].cget('text').strip() == 'LOCKED'
    assert not app['grip'].winfo_manager()
    app['lock_button'].event_generate('<Button-1>', x=14, y=14)
    assert not app['locked'].get()
    assert not app['lock_status'].winfo_manager()
    assert app['grip'].winfo_manager() == 'place'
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
    assert 'Outil regex' in regex_button.cget('text')
    *french_presets, custom_button, confirmation = regex_content.winfo_children()
    assert [button.cget('text') for button in french_presets] == [
        'Vie/Esprit', 'Bouclier/Esprit', 'Bottes rapides',
    ]
    root.geometry(f'400x{root.winfo_height()}')
    root.update_idletasks()
    assert len({button.winfo_y() for button in french_presets}) == 1
    assert all(button.winfo_x() + button.winfo_reqwidth() <= regex_content.winfo_width()
               for button in french_presets)
    assert custom_button.cget('text') == 'Créer une regex ↗'
    french_presets[-1].invoke()
    assert root.clipboard_get() == r'"\d+% i.+mov"'
    assert confirmation.cget('text') == 'Copiée — colle-la dans le jeu.'
    app['language'].set('en')
    app['switch_language']()
    assert 'Regex tool' in regex_button.cget('text')
    app['open_setup']()
    assert app['open_setup'].__globals__['setup'].winfo_exists()
    app['open_setup'].__globals__['setup'].destroy()
    app['settings_button'].event_generate('<Button-1>', x=14, y=14)
    app['options'].update()
    assert app['options'].state() == 'normal'
    assert app['settings_left'].winfo_y() == app['settings_right'].winfo_y()
    assert app['settings_left'].winfo_x() < app['settings_right'].winfo_x()
    app['options'].geometry('440x300')
    app['options'].update()
    assert app['settings_left'].winfo_x() == app['settings_right'].winfo_x()
    assert app['settings_left'].winfo_y() < app['settings_right'].winfo_y()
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
    assert app['area_source'].cget('text') == 'Detected'
    app['previous'].invoke()
    assert app['area_source'].cget('text') == 'Manual'
    app['language'].set('fr')
    app['switch_language']()
    assert app['status'].get() == 'Zone détectée : Clearfell'
    assert app['area_source'].cget('text') == 'Manuel'
    app['save']()
    assert (Path(temporary) / 'PoE2Assistant' / 'progress_v24.json').is_file()
    app['close_button'].event_generate('<Button-1>', x=14, y=14)
    try:
        root.winfo_exists()
    except tk.TclError:
        pass
    else:
        raise AssertionError('Close button did not close the overlay')
print('Interface smoke check passed')
