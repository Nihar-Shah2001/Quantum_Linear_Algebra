import pytest
from qla.block_encoding import BlockEncoding

def test_validate_banded_circulant_input_valid():
    be = BlockEncoding()
    be._validate_banded_circulant_input(3, [0.5, 1.0, -0.5])

def test_validate_banded_circulant_input_wrong_type():
    be = BlockEncoding()
    with pytest.raises(ValueError):
        be._validate_banded_circulant_input(3, "not_a_list")

def test_validate_banded_circulant_input_wrong_length():
    be = BlockEncoding()
    with pytest.raises(ValueError):
        be._validate_banded_circulant_input(3, [0.5, 1.0])

def test_validate_banded_circulant_input_non_numeric():
    be = BlockEncoding()
    with pytest.raises(ValueError):
        be._validate_banded_circulant_input(3, [0.5, "oops", 0.5])

def test_validate_banded_circulant_input_out_of_range():
    be = BlockEncoding()
    with pytest.raises(ValueError):
        be._validate_banded_circulant_input(3, [0.5, 3.0, 0.5])
