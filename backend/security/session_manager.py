active_user = None

def set_user(user):
    global active_user
    active_user = user

def get_user():
    return active_user
