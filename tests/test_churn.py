from churn import load, prepare, segments, train


def test_data_loads():
    df = prepare(load())
    assert len(df) == 3150 and df.churned.isin([0, 1]).all()


def test_segments_cover_everyone():
    assert segments(prepare(load())).customers.sum() == 3150


def test_models_beat_chance_on_churners():
    results = train(prepare(load()))[0]
    assert (results.recall > 0.6).all()
    assert (results[["tn", "fp", "fn", "tp"]].sum(axis=1) == 3150).all()
