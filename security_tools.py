import hashlib, secrets

def strong_password():
    chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%"
    return "".join(secrets.choice(chars) for _ in range(16))

def check_password(password):
    score = 0
    if len(password) >= 12:
        score += 1
    if any(c.isupper() for c in password):
        score += 1
    if any(c.isdigit() for c in password):
        score += 1
    if any(c in "!@#$%" for c in password):
        score += 1
    return score

def fingerprint(text):
    return hashlib.sha256(text.encode()).hexdigest()

def detect_attack(logs):
    fails = {}
    for user, result in logs:
        if result == "FAIL":
            fails[user] = fails.get(user, 0) + 1
    return [user for user, count in fails.items() if count >= 3]

if __name__ == "__main__":
    print("strong password:", strong_password())
    print("password score:", check_password("QitarVip2026!"), "/ 4")
    print("fingerprint:", fingerprint("QITAR VIP")[:32])
    logs = [("admin", "FAIL"), ("qitar", "OK"),
            ("admin", "FAIL"), ("admin", "FAIL")]
    print("attack alert:", detect_attack(logs))
  
