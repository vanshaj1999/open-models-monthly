from catalog import CatalogClient, Record, collect_ids, page_count


def make_client(total: int) -> CatalogClient:
    return CatalogClient(Record(id=i, name=f"item-{i}") for i in range(1, total + 1))


def test_exact_multiple_does_not_repeat_the_last_page():
    client = make_client(9)
    assert collect_ids(client, 3) == [1, 2, 3, 4, 5, 6, 7, 8, 9]


def test_one_full_page_is_returned_once():
    client = make_client(3)
    assert collect_ids(client, 3) == [1, 2, 3]


def test_exact_multiple_with_default_page_size():
    client = CatalogClient(
        (Record(id=i, name=f"item-{i}") for i in range(1, 21)),
        default_page_size=5,
    )
    assert collect_ids(client) == list(range(1, 21))


def test_page_count_for_exact_multiple():
    assert page_count(12, 4) == 3
    assert page_count(9, 3) == 3
