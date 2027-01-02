from backend.grid import groups


def test_grid_density_and_noise():
    cells = [
        dict(lat=22.4 + y * 0.05, lon=88.2 + x * 0.05)
        for y, x in [(0, 0), (1, 0), (2, 0), (3, 1), (6, 2), (6, 3), (6, 4)]
    ]
    assert groups(cells) == [1, 1, 1, None, 2, 2, 2]
    assert groups(cells[::-1]) == [2, 2, 2, None, 1, 1, 1]
    assert groups(cells[:2]) == [None, None]
    assert groups([]) == []
