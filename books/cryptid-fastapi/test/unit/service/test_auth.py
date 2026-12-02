from src.utils.auth import decode_jwt, encode_jwt


def test_jwt_round_trip():
    token = encode_jwt({"username": "test-user"})
    claims = decode_jwt(token)

    assert claims["username"] == "test-user"
    assert claims["expire"]
