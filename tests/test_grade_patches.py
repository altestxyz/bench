from bench.grade_patches import ReplayModel, load_tasks


def test_replay_returns_saved_patch_and_has_no_retry():
    m = ReplayModel("m", {"t1": {"patch": "P", "input_tokens": 5, "output_tokens": 2, "calls": 3}})
    out = m.patch({"task_id": "t1"}, "/nowhere")
    assert out["patch"] == "P" and out["calls"] == 3
    assert not hasattr(m, "retry")  # the retry already happened when the patch was made


def test_tasks_are_the_28_approved_with_pass_to_pass():
    t = load_tasks()
    assert len(t) == 28
    assert all("prompt" in x and isinstance(x["pass_to_pass"], list) for x in t.values())
