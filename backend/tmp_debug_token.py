from app import auth
import time

for i in range(3):
    token = auth.create_access_token('1')
    print('token', token)
    try:
        payload = auth.decode_access_token(token)
        print('decoded payload via helper:', payload)
    except Exception as e:
        print('helper decode err', type(e), e)
    # decode raw without expiration verification
    from jose import jwt
    payload2 = jwt.decode(token, auth.SECRET_KEY, algorithms=[auth.ALGORITHM], options={"verify_exp": False})
    print('raw payload no-verify:', payload2)
    print('now:', time.time(), 'exp:', payload2.get('exp'), 'iat:', payload2.get('iat'))
    time.sleep(1)
