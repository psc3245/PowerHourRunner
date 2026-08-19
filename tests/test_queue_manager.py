from power_hour.queue_manager import SongQueue


def test_fifo_order():
    q = SongQueue()
    q.add("id1", "https://www.youtube.com/watch?v=id1", None)
    q.add("id2", "https://www.youtube.com/watch?v=id2", None)

    first = q.pop_next()
    second = q.pop_next()

    assert first.video_id == "id1"
    assert second.video_id == "id2"
    assert q.pop_next() is None


def test_len_and_snapshot_do_not_mutate():
    q = SongQueue()
    q.add("id1", "https://www.youtube.com/watch?v=id1", None)

    assert len(q) == 1
    assert len(q.snapshot()) == 1
    assert len(q) == 1


def test_ids_increment():
    q = SongQueue()
    first = q.add("id1", "https://www.youtube.com/watch?v=id1", None)
    second = q.add("id2", "https://www.youtube.com/watch?v=id2", None)
    assert second.id == first.id + 1
