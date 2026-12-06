from catalog import CatalogClient, Record, collect_ids, iter_ids, page_count


def make_client(total: int) -> CatalogClient:
    return CatalogClient(Record(id=i, name=f"item-{i}") for i in range(1, total + 1))


def test_fetch_returns_requested_page():
    client = make_client(7)
    page = client.fetch(2, 3)
    assert page.number == 2
    assert [record.id for record in page.items] == [4, 5, 6]
    assert page.total == 7


def test_fetch_past_the_end_returns_the_last_page():
    client = make_client(7)
    page = client.fetch(99, 3)
    assert page.number == 3
    assert [record.id for record in page.items] == [7]


def test_collect_walks_a_partial_last_page():
    client = make_client(7)
    assert collect_ids(client, 3) == [1, 2, 3, 4, 5, 6, 7]


def test_collect_handles_size_that_does_not_divide_the_total():
    client = make_client(5)
    assert collect_ids(client, 2) == [1, 2, 3, 4, 5]


def test_collect_uses_the_client_default_page_size():
    client = make_client(3)
    assert collect_ids(client) == [1, 2, 3]


def test_collect_returns_nothing_for_an_empty_collection():
    client = CatalogClient([])
    assert list(iter_ids(client, 4)) == []
    assert page_count(0, 4) == 0
