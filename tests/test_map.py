from memory_map import project_dataset, select_records, graph_dot


def test_only_real_entities_in_matching_chunk():
    run = "f" * 32
    nodes = [
        (
            "doc",
            dict(
                type="DocumentChunk",
                created_at=12,
                text=f"Pocket review run {run} | Show budgets",
            ),
        ),
        ("a", dict(type="Entity", name="second scene")),
        ("b", dict(type="Entity", name="new feature")),
        ("c", dict(type="Entity", name="other tour")),
    ]
    edges = [
        ("doc", "a", "contains"),
        ("doc", "b", "contains"),
        ("a", "b", "followed_by"),
        ("a", "c", "unrelated"),
    ]
    record = project_dataset("review", nodes, edges)[0]
    assert record["relations"] == [("second scene", "followed_by", "new feature")]
    assert "followed by" in graph_dot(record, "review")
    assert "other tour" not in graph_dot(record, "review")
    assert project_dataset("tour", nodes, edges) == []


def test_saved_and_live_memory_do_not_mix():
    old = dict(run="a", body="first")
    new = dict(run="b", body="second")
    review = dict(run="a", body="original")
    data = dict(tour=[new, old], review=[dict(run="a", body="later edit"), review])
    assert select_records(data) == (new, None)
    saved = dict(
        tour=dict(run="a", text="first"), review=dict(run="a", text="original")
    )
    assert select_records(data, saved) == (old, review)
    assert select_records(data, {}) == (None, None)
