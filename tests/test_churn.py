from churn import make_data, prepare, segments, train


def test_duplicates_removed():
    df = prepare(make_data())
    assert len(df) == 5000 and df.customer_id.is_unique


def test_segments_cover_everyone():
    assert segments(prepare(make_data())).customers.sum() == 5000


def test_models_find_signal():
    results = train(prepare(make_data()))[0]
    assert (results.recall > 0.5).all()
    assert (results[["tn", "fp", "fn", "tp"]].sum(axis=1) == 1250).all()
