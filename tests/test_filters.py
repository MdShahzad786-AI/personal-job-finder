from jobhunter.filters import extract_experience, title_allowed, max_allowed_experience, experience_matches_candidate
from jobhunter.config import load_config
def test_exp(): assert extract_experience('Requires 0-2 years of experience')==(0.0,2.0)
def test_exp_months(): assert extract_experience('6 months of experience')==(0.5,0.5)
def test_exp_matches_candidate():
    assert max_allowed_experience(0.5) == 1.0
    assert experience_matches_candidate(1.0, 0.5)
    assert not experience_matches_candidate(2.0, 0.5)
    assert experience_matches_candidate(3.0, 3.0)
def test_senior(): assert not title_allowed('Senior Machine Learning Engineer',load_config())
def test_senior_allowed_for_senior_candidate(): assert title_allowed('Senior Machine Learning Engineer',load_config(), allow_senior=True)
def test_junior(): assert title_allowed('Junior AI Engineer',load_config())
