import pytest
import numpy as np
from src.engine import LCAModel


def test_circularity_resolution():
    """
    Verifies the engine correctly solves a known circular loop.
    
    Setup:
    - Activity A produces Product P1, but needs 0.5 units of P2
    - Activity B produces Product P2, but needs 0.5 units of P1
    
    Math:
    - s1 = 1 + 0.5*s2 (need 1 P1, plus what B consumes)
    - s2 = 0.5*s1 (B only runs to supply A's P2 needs)
    - Solving: s1 = 1 + 0.5*(0.5*s1) = 1 + 0.25*s1
    - 0.75*s1 = 1 -> s1 = 1.333...
    - s2 = 0.5 * 1.333... = 0.666...
    """
    mock_data = {
        "activities": ["A", "B"],
        "products": ["P1", "P2"],
        "flows": ["CO2"],
        "A_matrix": [[1.0, -0.5], [-0.5, 1.0]],
        "B_matrix": [[10.0, 10.0]]
    }
    
    model = LCAModel(mock_data)
    s, g = model.solve([1, 0])
    
    # Verify scaling vector
    assert np.isclose(s[0], 1.333333, rtol=1e-4), f"Expected s[0] ≈ 1.333, got {s[0]}"
    assert np.isclose(s[1], 0.666666, rtol=1e-4), f"Expected s[1] ≈ 0.666, got {s[1]}"
    
    # Verify total impact: (1.333 * 10) + (0.666 * 10) ≈ 20.0
    assert np.isclose(g[0], 20.0, rtol=1e-4), f"Expected g[0] ≈ 20.0, got {g[0]}"


def test_simple_linear_system():
    """
    Verifies a simple non-circular system (baseline sanity check).
    
    Activity A produces 1 unit of Product P1 with 5 kg CO2/unit.
    Demand for 10 units of P1 should yield 50 kg CO2.
    """
    mock_data = {
        "activities": ["A"],
        "products": ["P1"],
        "flows": ["CO2"],
        "A_matrix": [[1.0]],
        "B_matrix": [[5.0]]
    }
    
    model = LCAModel(mock_data)
    s, g = model.solve([10])
    
    assert np.isclose(s[0], 10.0), f"Expected s[0] = 10, got {s[0]}"
    assert np.isclose(g[0], 50.0), f"Expected g[0] = 50, got {g[0]}"


def test_singular_matrix_raises_error():
    """
    Verifies that a singular matrix raises an appropriate error.
    """
    mock_data = {
        "activities": ["A", "B"],
        "products": ["P1", "P2"],
        "flows": ["CO2"],
        "A_matrix": [[1.0, 1.0], [1.0, 1.0]],  # Singular (rows are identical)
        "B_matrix": [[10.0, 10.0]]
    }
    
    model = LCAModel(mock_data)
    
    with pytest.raises(ValueError, match="singular"):
        model.solve([1, 0])


def test_car_production_system():
    """
    Tests the actual car production system from database.json.
    This is an integration-style test using real system data.
    """
    import json
    
    with open('data/database.json') as f:
        data = json.load(f)
    
    model = LCAModel(data)
    s, g = model.solve([1, 0, 0])  # Demand for 1 car
    
    # Basic sanity checks
    assert s[0] > 0, "Car assembly scaling should be positive"
    assert s[1] > 0, "Steel production scaling should be positive"
    assert s[2] > 0, "Power plant scaling should be positive"
    
    # Steel and Electricity should show circular dependency effects
    # (values should be higher than just direct requirements due to feedback)
    assert g[0] > 0, "CO2 emissions should be positive"
    assert g[1] > 0, "Methane emissions should be positive"
