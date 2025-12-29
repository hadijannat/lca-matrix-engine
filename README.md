# ⛓️ LCA Matrix Engine

A **production-grade Life Cycle Assessment (LCA) calculation engine** built with Python, implementing the **Heijungs Matrix Method** for solving circular supply chains.

## 🎯 Key Features

- **Matrix-Based Solver**: Uses `np.linalg.solve` for numerically stable linear algebra
- **Circular Dependency Resolution**: Automatically handles feedback loops (e.g., Steel ↔ Electricity)
- **Interactive Dashboard**: Streamlit-powered UI with real-time sensitivity analysis
- **Sankey Visualization**: Plotly-based supply chain flow diagrams
- **Comprehensive Testing**: Pytest suite verifying mathematical correctness

## 🧮 The Math

This engine solves the fundamental LCA equation:

```
g = B · A⁻¹ · f
```

Where:
- **f** = Final demand vector (what you want to produce)
- **A** = Technosphere matrix (activities × products)
- **B** = Biosphere matrix (environmental flows × activities)
- **s = A⁻¹ · f** = Scaling vector (required activity levels)
- **g = B · s** = Total environmental impact

### Why Matrix Inversion?

> *This project implements the **Heijungs Matrix Method**, allowing it to automatically resolve circular feedback loops in the technosphere (e.g., steel needing electricity, electricity needing steel), which iterative calculators cannot handle.*

Simple iterative methods fail when the technosphere contains cycles. Matrix inversion elegantly solves these interdependencies in one operation.

## 📁 Project Structure

```
lca-matrix-engine/
├── data/
│   └── database.json      # Technosphere (Source of Truth)
├── src/
│   ├── __init__.py
│   ├── engine.py          # Core Matrix Solver (NumPy)
│   └── viz.py             # Sankey Diagram Logic (Plotly)
├── tests/
│   └── test_core.py       # Unit Tests (Verification)
├── app.py                 # Streamlit Entry Point
├── requirements.txt
└── README.md
```

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/lca-matrix-engine.git
cd lca-matrix-engine

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Run Tests

```bash
pytest tests/test_core.py -v
```

### Launch Dashboard

```bash
streamlit run app.py
```

Then open http://localhost:8501 in your browser.

## 📊 Example: Circular Supply Chain

The included `database.json` models a car production system with feedback loops:

| Activity | Produces | Consumes |
|----------|----------|----------|
| Car Assembly | 1 Car | 500 kg Steel, 2000 kWh Electricity |
| Steel Production | 1 kg Steel | 2.5 kWh Electricity |
| Power Plant | 1 kWh Electricity | 0.05 kg Steel |

**The Circular Dependency:**
- Steel Production requires Electricity
- Power Plant requires Steel (for infrastructure)

This creates a non-triangular matrix that cannot be solved iteratively—matrix inversion handles it automatically.

## 🔬 Technical Details

### Numerical Stability

We use `np.linalg.solve(A, f)` instead of `np.linalg.inv(A) @ f` because:
1. Direct solve is ~2x faster
2. Better numerical precision for ill-conditioned matrices
3. Industry standard practice (SimaPro, OpenLCA use similar approaches)

### Sensitivity Analysis

The dashboard allows real-time adjustment of grid efficiency, demonstrating how the full supply chain responds to parameter changes—a key feature for scenario modeling.

## 📝 License

MIT License - See [LICENSE](LICENSE) for details.

## 🙏 Acknowledgments

Built on the theoretical foundation of:
- Heijungs, R. & Suh, S. (2002). *The Computational Structure of Life Cycle Assessment*
- ISO 14040/14044 LCA Standards
