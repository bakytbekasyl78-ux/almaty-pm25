from pm25 import constants as c


def test_constants_values():
    assert c.WHO_DAILY == 15.0
    assert c.WHO_ANNUAL == 5.0
    assert c.TZ == "Asia/Almaty"
    assert c.SEED == 42
