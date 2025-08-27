#!/usr/bin/env python3
"""
Demo script for quantum visualization features
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.quantum_viz import QuantumOptimizationVisualizer, create_quantum_animation
from qiskit import QuantumCircuit, Aer, execute
import numpy as np


def demo_quantum_visualization():
    """Demonstrate quantum visualization features"""
    
    print("🚀 Quantum Visualization Demo")
    print("=" * 50)
    
    # Initialize visualizer
    viz = QuantumOptimizationVisualizer()
    
    # Create a simple quantum circuit
    print("1. Creating quantum circuit...")
    circuit = QuantumCircuit(2)
    circuit.h(0)  # Hadamard gate
    circuit.cx(0, 1)  # CNOT gate
    circuit.measure_all()
    
    # Simulate optimization process
    print("2. Simulating optimization process...")
    for i in range(10):
        cost = 10.0 - i * 0.8  # Simulated cost reduction
        params = [0.1 * i, 0.2 * i, 0.3 * i]
        viz.record_optimization_step(i, cost, params)
    
    # Generate visualizations
    print("3. Generating visualizations...")
    filename = "demo_quantum"
    
    # Circuit visualization
    circuit_url = viz.visualize_circuit(circuit, filename)
    print(f"   Circuit diagram: {circuit_url}")
    
    # Progress plot
    progress_url = viz.create_optimization_progress_plot(filename)
    print(f"   Progress plot: {progress_url}")
    
    # Quantum state visualization
    try:
        backend = Aer.get_backend('statevector_simulator')
        job = execute(circuit, backend)
        result = job.result()
        state = result.get_statevector()
        state_url = viz.create_quantum_state_visualization(state, filename)
        print(f"   State visualization: {state_url}")
    except Exception as e:
        print(f"   State visualization failed: {e}")
    
    # Dashboard
    dashboard_url = viz.create_dynamic_optimization_dashboard(filename)
    print(f"   Dashboard: {dashboard_url}")
    
    # Animation
    animation_url = create_quantum_animation(circuit, filename)
    if animation_url:
        print(f"   Animation: {animation_url}")
    
    # Summary
    summary = viz.get_optimization_summary()
    print("\n4. Optimization Summary:")
    print(f"   Total iterations: {summary.get('total_iterations', 0)}")
    print(f"   Initial cost: {summary.get('initial_cost', 0):.2f}")
    print(f"   Final cost: {summary.get('final_cost', 0):.2f}")
    print(f"   Best cost: {summary.get('best_cost', 0):.2f}")
    print(f"   Improvement: {summary.get('improvement', 0):.1f}%")
    
    print("\n✅ Demo completed! Check the generated files in static/quantum_viz/")


if __name__ == "__main__":
    demo_quantum_visualization()

