import plotly.graph_objects as go
import numpy as np


def plot_technosphere(model, s_vector):
    """
    Visualizes the supply chain flows as a Sankey diagram.
    
    Interprets the technosphere matrix A to create flow connections:
    - Positive coefficients (A[i,j] > 0): Activity j produces Product i
    - Negative coefficients (A[i,j] < 0): Activity j consumes Product i
    
    Args:
        model: LCAModel instance containing the system definition.
        s_vector: Scaling vector from the solve() method.
        
    Returns:
        Plotly Figure object with the Sankey diagram.
    """
    # Labels: Products first, then Activities
    labels = model.system.products + model.system.activities
    sources, targets, values = [], [], []
    n_prod = len(model.system.products)
    A = model.system.A

    # Iterate over the Technosphere Matrix
    rows, cols = A.shape
    for r in range(rows):       # Products (rows)
        for c in range(cols):   # Activities (columns)
            coeff = A[r, c]
            if coeff == 0:
                continue
            
            # Calculate actual flow mass based on scaling
            flow_mass = abs(coeff) * s_vector[c]
            
            if coeff > 0:
                # Production: Activity produces Product
                # Link: Activity node -> Product node
                sources.append(c + n_prod)  # Activity index (offset by n_prod)
                targets.append(r)            # Product index
                values.append(flow_mass)
            elif coeff < 0:
                # Consumption: Activity consumes Product
                # Link: Product node -> Activity node
                sources.append(r)            # Product index
                targets.append(c + n_prod)  # Activity index (offset by n_prod)
                values.append(flow_mass)

    # Define color scheme
    node_colors = ['#4ECDC4'] * n_prod + ['#FF6B6B'] * len(model.system.activities)
    
    fig = go.Figure(data=[go.Sankey(
        node=dict(
            pad=15,
            thickness=20,
            line=dict(color="black", width=0.5),
            label=labels,
            color=node_colors
        ),
        link=dict(
            source=sources,
            target=targets,
            value=values,
            color='rgba(100, 100, 100, 0.3)'
        )
    )])
    
    fig.update_layout(
        title_text="Supply Chain Mass Flows (Technosphere)",
        font_size=12,
        height=500
    )
    return fig


def plot_emissions(model, g_vector):
    """
    Creates a bar chart of environmental emissions.
    
    Args:
        model: LCAModel instance containing flow names.
        g_vector: Emission vector from the solve() method.
        
    Returns:
        Plotly Figure object with the bar chart.
    """
    fig = go.Figure(data=[
        go.Bar(
            x=model.system.flows,
            y=g_vector,
            marker_color=['#FF6B6B', '#4ECDC4']
        )
    ])
    
    fig.update_layout(
        title_text="Environmental Emissions",
        xaxis_title="Flow Type",
        yaxis_title="Amount (kg)",
        height=400
    )
    return fig
