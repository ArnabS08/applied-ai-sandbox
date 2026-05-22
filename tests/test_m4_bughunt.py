import pytest
from scratch import average_rating

def test_average_rating_empty():
    with pytest.raises(ZeroDivisionError):
        average_rating([])