from backend.db.auth import hash_password, sign_user_id, verify_password, verify_token


def test_same_password_hashes_differently_each_time():
    assert hash_password("correct horse") != hash_password("correct horse")


def test_verify_accepts_correct_password():
    assert verify_password("correct horse", hash_password("correct horse"))


def test_verify_rejects_wrong_password():
    assert not verify_password("wrong", hash_password("correct horse"))


def test_verify_token_recovers_the_signed_user_id():
    token = sign_user_id("user-1", "secret")
    assert verify_token(token, "secret") == "user-1"


def test_verify_token_rejects_tampered_user_id():
    token = sign_user_id("user-1", "secret")
    tampered = token.replace("user-1", "user-2")
    assert verify_token(tampered, "secret") is None


def test_verify_token_rejects_wrong_secret():
    token = sign_user_id("user-1", "secret")
    assert verify_token(token, "wrong-secret") is None
