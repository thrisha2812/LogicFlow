from calculator import get_circle_area

def test_area_logic():
    # Expecting 3.14 * 5 * 5 = 78.5
    # Actual result will be 3.14 * 10 = 31.4 (Fails)
    assert get_circle_area(5) == 78.5