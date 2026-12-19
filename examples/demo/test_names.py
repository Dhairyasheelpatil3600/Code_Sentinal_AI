from examples.demo.names import normalize_name


def test_trim():
    assert normalize_name("  Ada  ") == "Ada"
