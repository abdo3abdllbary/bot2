import json
import os
from datetime import datetime
from config import GUILDS_DATA_FILE, WARNINGS_FILE, MUTES_FILE

def ensure_data_files():
    os.makedirs("data", exist_ok=True)
    for file in [GUILDS_DATA_FILE, WARNINGS_FILE, MUTES_FILE]:
        if not os.path.exists(file):
            with open(file, 'w', encoding='utf-8') as f:
                json.dump({}, f, ensure_ascii=False, indent=4)

def load_data(file):
    try:
        with open(file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_data(file, data):
    with open(file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def get_guild_settings(guild_id):
    data = load_data(GUILDS_DATA_FILE)
    return data.get(str(guild_id), {})

def set_guild_settings(guild_id, settings):
    data = load_data(GUILDS_DATA_FILE)
    data[str(guild_id)] = settings
    save_data(GUILDS_DATA_FILE, data)

def update_guild_settings(guild_id, **kwargs):
    settings = get_guild_settings(guild_id)
    settings.update(kwargs)
    set_guild_settings(guild_id, settings)

def get_warnings(guild_id, user_id):
    data = load_data(WARNINGS_FILE)
    return data.get(str(guild_id), {}).get(str(user_id), [])

def add_warning(guild_id, user_id, mod_id, reason):
    data = load_data(WARNINGS_FILE)
    guild_data = data.setdefault(str(guild_id), {})
    user_warns = guild_data.setdefault(str(user_id), [])
    warn_id = len(user_warns) + 1
    user_warns.append({
        "id": warn_id,
        "mod_id": mod_id,
        "reason": reason,
        "timestamp": str(datetime.utcnow())
    })
    save_data(WARNINGS_FILE, data)
    return warn_id

def remove_warning(guild_id, user_id, warn_id):
    data = load_data(WARNINGS_FILE)
    guild_data = data.get(str(guild_id), {})
    user_warns = guild_data.get(str(user_id), [])
    new_warns = [w for w in user_warns if w['id'] != warn_id]
    if len(new_warns) == len(user_warns):
        return False
    guild_data[str(user_id)] = new_warns
    save_data(WARNINGS_FILE, data)
    return True

def get_mutes():
    return load_data(MUTES_FILE)

def add_mute(guild_id, user_id, until_timestamp):
    data = get_mutes()
    data.setdefault(str(guild_id), {})[str(user_id)] = until_timestamp
    save_data(MUTES_FILE, data)

def remove_mute(guild_id, user_id):
    data = get_mutes()
    if str(guild_id) in data and str(user_id) in data[str(guild_id)]:
        del data[str(guild_id)][str(user_id)]
        save_data(MUTES_FILE, data)
        return True
    return False
