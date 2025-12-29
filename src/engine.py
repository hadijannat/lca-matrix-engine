import numpy as np
import json
from dataclasses import dataclass
from typing import List, Tuple

@dataclass
class LCASystem:
    """Data container for LCA system components."""
    activities: List[str]
    products: List[str]
    flows: List[str]
    A: np.ndarray  # Technosphere matrix
    B: np.ndarray  # Biosphere matrix


class LCAModel:
    """
    Matrix-based LCA solver implementing the Heijungs Matrix Method.
    
    Solves circular supply chains using linear algebra, enabling
    automatic resolution of feedback loops (e.g., steel needs electricity,
    electricity needs steel).
    """
    
    def __init__(self, data: dict):
        """
        Initialize the LCA model from a data dictionary.
        
        Args:
            data: Dictionary containing activities, products, flows,
                  A_matrix (technosphere), and B_matrix (biosphere).
        """
        self.system = LCASystem(
            activities=data["activities"],
            products=data["products"],
            flows=data["flows"],
            A=np.array(data["A_matrix"], dtype=np.float64),
            B=np.array(data["B_matrix"], dtype=np.float64)
        )

    def solve(self, demand_vector: List[float]) -> Tuple[np.ndarray, np.ndarray]:
        """
        Solves the LCA equation system.
        
        The core equations:
        1. s = A^-1 * f   (Scaling Vector: How much of each activity is needed)
        2. g = B * s      (Inventory Vector: Total environmental flows)
        
        Uses np.linalg.solve for numerical stability instead of explicit
        matrix inversion (np.linalg.inv).
        
        Args:
            demand_vector: Final demand for each product (e.g., [1, 0, 0] for 1 car).
            
        Returns:
            Tuple of (scaling_vector, emission_vector):
                - scaling_vector: Activity levels required to meet demand
                - emission_vector: Total environmental flows (e.g., CO2, Methane)
                
        Raises:
            ValueError: If the technosphere matrix is singular.
        """
        f = np.array(demand_vector)
        
        try:
            # Solve A * s = f for s (more numerically stable than s = A^-1 * f)
            s = np.linalg.solve(self.system.A, f)
            # Calculate total environmental emissions
            g = np.dot(self.system.B, s)
            return s, g
        except np.linalg.LinAlgError:
            raise ValueError("Matrix is singular. The system contains conflicting constraints.")
