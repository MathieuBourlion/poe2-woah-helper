"""Read the JSON build plans used by the overlay."""
import json
import re
from collections import Counter
from pathlib import Path


def load_build(path):
    plan = json.loads(Path(path).read_text(encoding='utf-8-sig'))
    if not isinstance(plan, dict) or not isinstance(plan.get('name'), str):
        raise ValueError('Missing build name')
    for key in ('skills', 'passives', 'inventory_slots'):
        if not isinstance(plan.get(key), list):
            raise ValueError(f'Missing {key}')
    entries = [(entry, 'id') for entry in plan['skills'] + plan['passives']]
    entries.extend((entry, 'inventory_id') for entry in plan['inventory_slots'])
    for skill in plan['skills']:
        if not isinstance(skill, dict) or not isinstance(skill.get('support_skills', []), list):
            raise ValueError('Invalid skill')
        entries.extend((entry, 'id') for entry in skill.get('support_skills', []))
    for entry, id_key in entries:
        if not isinstance(entry, dict):
            raise ValueError('Invalid build entry')
        levels = entry.get('level_interval')
        if (not isinstance(levels, list) or len(levels) != 2
                or any(type(level) is not int for level in levels)
                or not 1 <= levels[0] <= levels[1] <= 100):
            raise ValueError('Invalid level range')
        if not isinstance(entry.get(id_key), str) or not entry[id_key]:
            raise ValueError('Missing entry ID')
        if id_key == 'inventory_id' and any(type(entry.get(key, 0)) is not int for key in ('slot_x', 'slot_y')):
            raise ValueError('Invalid gear slot position')
        for field in ('additional_text', 'unique_name'):
            if field in entry and not isinstance(entry[field], str):
                raise ValueError(f'Invalid {field}')
    return plan


def build_text(text):
    return re.sub(r'<[^<>]+>\{|\}', '', text).strip()


def gem_name(identifier):
    name = re.sub(r'^(?:Skill|Support)Gem', '', identifier.rsplit('/', 1)[-1])
    return re.sub(r'(?<=[a-z0-9])(?=[A-Z])', ' ', name)


def passive_rows(entries):
    rows = []
    previous_name = ''
    for index, entry in enumerate(entries, 1):
        note = build_text(entry.get('additional_text', ''))
        step = re.search(r'Allocation Step #(\d+)', note)
        node_name = previous_name or entry['id']
        next_node = re.search(r'Next node:\s*([^\r\n]+)', note)
        previous_name = next_node[1].strip() if next_node else ''
        rows.append((int(step[1]) if step else index, node_name, entry))
    return sorted(rows, key=lambda row: row[0])


def passive_groups(rows):
    """Group travel nodes before each named target using the export's labels."""
    counts = Counter(name for _, name, _ in rows)
    travel = []
    groups = []
    for step, name, entry in rows:
        identifier = entry['id']
        explicit_target = re.search(r'notable|keystone|jewel_slot', identifier, re.I)
        looks_generic = (counts[name] > 1 or name == identifier
                         or re.search(r'^(?:Attribute|Stun and |Energy Shield and )|(?:Damage|Chance|Speed|Duration|Shield|Armour|Break|Effect)$', name))
        if looks_generic and not explicit_target:
            travel.append((step, name))
        else:
            groups.append((travel, (step, name)))
            travel = []
    if travel:
        groups.append((travel, None))
    return groups


def zone_level(area):
    level = re.search(r'\d+', area.get('expected_level', ''))
    return int(level[0]) if level else None


def estimated_level(guide, zone, detected_level=None):
    level = zone_level(guide[zone]) or detected_level
    if level is not None:
        return level
    # Town stops and return visits can omit the level in the campaign guide.
    for index in range(zone - 1, -1, -1):
        level = zone_level(guide[index])
        if level:
            return level
    return 1


def campaign_points(guide, zone):
    points = 0
    for area in guide[:zone + 1]:
        for task in area['tasks']:
            reward = re.search(r'\+(\d+) Weapon Set Passive Skill Points', task['text'])
            if reward:
                points += int(reward[1])
    return points
