import json
import os

USERS_DIR = "users"

if not os.path.exists(USERS_DIR):
    os.makedirs(USERS_DIR)


def get_user_file(username):
    return os.path.join(USERS_DIR, f"{username}.json")


def load_user(username):
    filepath = get_user_file(username)

    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            return json.load(f)
    return None


def save_user(username, data):
    filepath = get_user_file(username)

    with open(filepath, "w") as f:
        json.dump(data, f, indent=4)


def update_level(score, current_level):
    levels = ["beginner", "intermediate", "advanced"]
    index = levels.index(current_level)

    if score > 180 and index < 2:
        return levels[index + 1], "upgrade"
    elif score < 100 and index > 0:
        return levels[index - 1], "downgrade"

    return current_level, "stay"