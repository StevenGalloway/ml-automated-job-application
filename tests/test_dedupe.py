from src.store.dedupe import job_dedupe_hash


def test_job_dedupe_hash_stable():
    a = job_dedupe_hash("Acme", "Data Engineer", "Remote")
    b = job_dedupe_hash("acme", "data engineer", "remote")
    assert a == b
