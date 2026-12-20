import hashlib

def get_bucket(flag_name,user_id):
    string = flag_name + ":" + str(user_id)
    string = string.encode()
    string = hashlib.sha256(string).hexdigest()
    string = int(string,16) % 100

    return string