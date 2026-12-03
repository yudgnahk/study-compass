import pytest

from adapters import nz_canterbury_applied_finance_economics as mafe
from adapters import nz_canterbury_business_management as mbm
from adapters import nz_canterbury_commerce as mcom
from adapters import nz_canterbury_financial_analysis as mfina
from adapters import nz_canterbury_marketing as mmktg
from harness import check_unchanged_and_changed, parse

RANGE = (12, 18)  # printed "12–18 months": a range is never stored as its upper bound
CASES = [(mafe, "Master of Applied Finance and Economics", RANGE, "12–18 months full-time", "12–24 months full-time"),
         (mbm, "Master of Business Management", 18, "1.5 years full-time", "2 years full-time"),
         (mcom, "Master of Commerce", RANGE, "12–18 months full-time", "12–24 months full-time"),
         (mfina, "Master of Financial Analysis", 18, "18 months full-time", "24 months full-time"),
         (mmktg, "Master of Marketing", 18, "18 months full-time", "24 months full-time")]


@pytest.mark.parametrize("module,name,months,_old,_new", CASES)
def test_parse(module, name, months, _old, _new):
    facts = parse(module, f"{module.__name__.split('.')[-1]}.html")
    assert facts["name"].fact.value == name
    if months == RANGE:
        assert "duration_months" in facts and facts["duration_months"].fact.field == "duration_range"
        assert facts["duration_months"].fact.value == {"duration_months_min": 12, "duration_months_max": 18}
    else:
        assert facts["duration_months"].fact.value == months
    assert facts["credits"].fact.value == 180
    assert "tuition_raw" not in facts  # the fee comes from the shared fee page


@pytest.mark.parametrize("module,name,months,old,new", CASES)
def test_unchanged_and_changed(tmp_path, module, name, months, old, new):
    fixture = f"{module.__name__.split('.')[-1]}.html"
    field = "duration_months_max" if months == RANGE else "duration_months"
    check_unchanged_and_changed(tmp_path, module, fixture, old, new, field)
