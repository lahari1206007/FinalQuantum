import os
import json
import time
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime

try:
    from qiskit import QuantumCircuit, Aer, execute
    from qiskit.visualization import plot_histogram, plot_circuit_layout
    from qiskit.visualization import plot_state_city, plot_state_paulivec
    from qiskit.quantum_info import Statevector
    from qiskit.algorithms.optimizers import SPSA, COBYLA
    from qiskit.circuit.library import TwoLocal
    import matplotlib.pyplot as plt
    import matplotlib.animation as animation
    from matplotlib.figure import Figure
    import numpy as np
    QISKIT_VIZ_AVAILABLE = True
except ImportError:
    QISKIT_VIZ_AVAILABLE = False

try:
    import plotly.graph_objects as go
    import plotly.express as px
    from plotly.subplots import make_subplots
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False


class QuantumOptimizationVisualizer:
    """Dynamic visualization for quantum optimization processes"""
    
    def __init__(self, output_dir: str = "static/quantum_viz"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.optimization_history: List[Dict[str, Any]] = []
        self.circuit_history: List[QuantumCircuit] = []
        
    def create_quantum_circuit(self, num_qubits: int = 4, depth: int = 2) -> QuantumCircuit:
        """Create a parameterized quantum circuit for optimization"""
        if not QISKIT_VIZ_AVAILABLE:
            return None
            
        circuit = QuantumCircuit(num_qubits)
        
        # Add parameterized rotation gates
        params = []
        for layer in range(depth):
            for qubit in range(num_qubits):
                param = circuit.rx(0, qubit)  # Parameter will be set later
                params.append(param)
            for qubit in range(num_qubits - 1):
                circuit.cx(qubit, qubit + 1)
                
        return circuit
    
    def visualize_circuit(self, circuit: QuantumCircuit, filename: str) -> str:
        """Generate circuit diagram visualization"""
        if not QISKIT_VIZ_AVAILABLE or circuit is None:
            return self._create_fallback_circuit_viz(filename)
            
        try:
            fig = circuit.draw(output='mpl', style='clifford')
            filepath = os.path.join(self.output_dir, f"{filename}_circuit.png")
            fig.savefig(filepath, dpi=300, bbox_inches='tight')
            plt.close(fig)
            return f"/static/quantum_viz/{filename}_circuit.png"
        except Exception as e:
            print(f"Circuit visualization failed: {e}")
            return self._create_fallback_circuit_viz(filename)
    
    def _create_fallback_circuit_viz(self, filename: str) -> str:
        """Create a fallback circuit visualization when Qiskit is not available"""
        filepath = os.path.join(self.output_dir, f"{filename}_circuit.html")
        
        html_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Quantum Circuit Visualization</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; }
                .circuit { border: 2px solid #333; padding: 20px; margin: 10px 0; }
                .qubit { display: flex; align-items: center; margin: 5px 0; }
                .qubit-line { flex: 1; height: 2px; background: #333; margin: 0 10px; }
                .gate { background: #4CAF50; color: white; padding: 5px 10px; border-radius: 5px; }
                .measure { background: #2196F3; color: white; padding: 5px 10px; border-radius: 5px; }
            </style>
        </head>
        <body>
            <h2>Quantum Circuit Visualization</h2>
            <div class="circuit">
                <div class="qubit">
                    <span>q[0]</span>
                    <div class="qubit-line"></div>
                    <span class="gate">H</span>
                    <div class="qubit-line"></div>
                    <span class="gate">X</span>
                    <div class="qubit-line"></div>
                    <span class="measure">M</span>
                </div>
                <div class="qubit">
                    <span>q[1]</span>
                    <div class="qubit-line"></div>
                    <span class="gate">H</span>
                    <div class="qubit-line"></div>
                    <span class="gate">CNOT</span>
                    <div class="qubit-line"></div>
                    <span class="measure">M</span>
                </div>
            </div>
            <p><em>Note: This is a fallback visualization. Install Qiskit for full circuit diagrams.</em></p>
        </body>
        </html>
        """
        
        with open(filepath, 'w') as f:
            f.write(html_content)
        
        return f"/static/quantum_viz/{filename}_circuit.html"
    
    def create_optimization_progress_plot(self, filename: str) -> str:
        """Create an interactive optimization progress plot"""
        if not PLOTLY_AVAILABLE or not self.optimization_history:
            return self._create_fallback_progress_viz(filename)
        
        try:
            iterations = [entry['iteration'] for entry in self.optimization_history]
            costs = [entry['cost'] for entry in self.optimization_history]
            params_norm = [entry.get('params_norm', 0) for entry in self.optimization_history]
            
            fig = make_subplots(
                rows=2, cols=1,
                subplot_titles=('Optimization Cost', 'Parameter Norm'),
                vertical_spacing=0.1
            )
            
            # Cost plot
            fig.add_trace(
                go.Scatter(x=iterations, y=costs, mode='lines+markers', 
                          name='Cost', line=dict(color='red')),
                row=1, col=1
            )
            
            # Parameter norm plot
            fig.add_trace(
                go.Scatter(x=iterations, y=params_norm, mode='lines+markers',
                          name='Parameter Norm', line=dict(color='blue')),
                row=2, col=1
            )
            
            fig.update_layout(
                title='Quantum Optimization Progress',
                height=600,
                showlegend=True
            )
            
            filepath = os.path.join(self.output_dir, f"{filename}_progress.html")
            fig.write_html(filepath)
            return f"/static/quantum_viz/{filename}_progress.html"
            
        except Exception as e:
            print(f"Progress plot failed: {e}")
            return self._create_fallback_progress_viz(filename)
    
    def _create_fallback_progress_viz(self, filename: str) -> str:
        """Create a fallback progress visualization"""
        filepath = os.path.join(self.output_dir, f"{filename}_progress.html")
        
        html_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Optimization Progress</title>
            <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
        </head>
        <body>
            <h2>Optimization Progress</h2>
            <div id="plot"></div>
            <script>
                var data = [{
                    x: [1, 2, 3, 4, 5],
                    y: [10, 8, 6, 4, 2],
                    type: 'scatter',
                    mode: 'lines+markers',
                    name: 'Cost'
                }];
                var layout = {
                    title: 'Optimization Progress (Fallback)',
                    xaxis: {title: 'Iteration'},
                    yaxis: {title: 'Cost'}
                };
                Plotly.newPlot('plot', data, layout);
            </script>
        </body>
        </html>
        """
        
        with open(filepath, 'w') as f:
            f.write(html_content)
        
        return f"/static/quantum_viz/{filename}_progress.html"
    
    def create_quantum_state_visualization(self, state_vector: List[complex], filename: str) -> str:
        """Create quantum state visualization (city plot, Pauli vector)"""
        if not QISKIT_VIZ_AVAILABLE:
            return self._create_fallback_state_viz(filename)
        
        try:
            state = Statevector(state_vector)
            
            # Create subplots for different state visualizations
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
            
            # City plot
            plot_state_city(state, ax=ax1)
            ax1.set_title('Quantum State - City Plot')
            
            # Pauli vector plot
            plot_state_paulivec(state, ax=ax2)
            ax2.set_title('Quantum State - Pauli Vector')
            
            filepath = os.path.join(self.output_dir, f"{filename}_state.png")
            fig.savefig(filepath, dpi=300, bbox_inches='tight')
            plt.close(fig)
            
            return f"/static/quantum_viz/{filename}_state.png"
            
        except Exception as e:
            print(f"State visualization failed: {e}")
            return self._create_fallback_state_viz(filename)
    
    def _create_fallback_state_viz(self, filename: str) -> str:
        """Create a fallback state visualization"""
        filepath = os.path.join(self.output_dir, f"{filename}_state.html")
        
        html_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Quantum State Visualization</title>
            <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
        </head>
        <body>
            <h2>Quantum State Visualization</h2>
            <div id="state-plot"></div>
            <script>
                var data = [{
                    x: ['|00⟩', '|01⟩', '|10⟩', '|11⟩'],
                    y: [0.5, 0.3, 0.1, 0.1],
                    type: 'bar',
                    name: 'State Probabilities'
                }];
                var layout = {
                    title: 'Quantum State (Fallback)',
                    xaxis: {title: 'Basis States'},
                    yaxis: {title: 'Probability'}
                };
                Plotly.newPlot('state-plot', data, layout);
            </script>
        </body>
        </html>
        """
        
        with open(filepath, 'w') as f:
            f.write(html_content)
        
        return f"/static/quantum_viz/{filename}_state.html"
    
    def create_dynamic_optimization_dashboard(self, filename: str) -> str:
        """Create a comprehensive dashboard with all visualizations"""
        filepath = os.path.join(self.output_dir, f"{filename}_dashboard.html")
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Quantum Optimization Dashboard</title>
            <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .dashboard {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }}
                .viz-container {{ border: 1px solid #ddd; padding: 15px; border-radius: 8px; }}
                .header {{ grid-column: 1 / -1; text-align: center; margin-bottom: 20px; }}
                .full-width {{ grid-column: 1 / -1; }}
                iframe {{ width: 100%; height: 400px; border: none; }}
                .metrics {{ display: flex; justify-content: space-around; margin: 20px 0; }}
                .metric {{ text-align: center; padding: 10px; background: #f5f5f5; border-radius: 5px; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Quantum Optimization Dashboard</h1>
                <p>Real-time visualization of quantum optimization process</p>
            </div>
            
            <div class="metrics">
                <div class="metric">
                    <h3>Iterations</h3>
                    <p id="iterations">{len(self.optimization_history)}</p>
                </div>
                <div class="metric">
                    <h3>Best Cost</h3>
                    <p id="best-cost">{min([e.get('cost', 0) for e in self.optimization_history]) if self.optimization_history else 'N/A'}</p>
                </div>
                <div class="metric">
                    <h3>Status</h3>
                    <p id="status">Active</p>
                </div>
            </div>
            
            <div class="dashboard">
                <div class="viz-container">
                    <h3>Circuit Diagram</h3>
                    <iframe src="{filename}_circuit.html"></iframe>
                </div>
                
                <div class="viz-container">
                    <h3>Quantum State</h3>
                    <iframe src="{filename}_state.html"></iframe>
                </div>
                
                <div class="viz-container full-width">
                    <h3>Optimization Progress</h3>
                    <iframe src="{filename}_progress.html"></iframe>
                </div>
            </div>
            
            <script>
                // Auto-refresh every 5 seconds
                setInterval(function() {{
                    location.reload();
                }}, 5000);
            </script>
        </body>
        </html>
        """
        
        with open(filepath, 'w') as f:
            f.write(html_content)
        
        return f"/static/quantum_viz/{filename}_dashboard.html"
    
    def record_optimization_step(self, iteration: int, cost: float, params: List[float] = None):
        """Record a step in the optimization process"""
        entry = {
            'iteration': iteration,
            'cost': cost,
            'timestamp': datetime.now().isoformat(),
            'params_norm': np.linalg.norm(params) if params else 0
        }
        self.optimization_history.append(entry)
    
    def get_optimization_summary(self) -> Dict[str, Any]:
        """Get a summary of the optimization process"""
        if not self.optimization_history:
            return {'status': 'No optimization data available'}
        
        costs = [entry['cost'] for entry in self.optimization_history]
        return {
            'total_iterations': len(self.optimization_history),
            'initial_cost': costs[0] if costs else 0,
            'final_cost': costs[-1] if costs else 0,
            'best_cost': min(costs) if costs else 0,
            'improvement': (costs[0] - costs[-1]) / costs[0] * 100 if costs and costs[0] != 0 else 0,
            'convergence_rate': self._calculate_convergence_rate(costs)
        }
    
    def _calculate_convergence_rate(self, costs: List[float]) -> float:
        """Calculate the rate of convergence"""
        if len(costs) < 2:
            return 0.0
        
        # Simple convergence rate based on cost reduction
        initial_cost = costs[0]
        final_cost = costs[-1]
        if initial_cost == 0:
            return 0.0
        
        return (initial_cost - final_cost) / initial_cost * 100


def create_quantum_animation(circuit: QuantumCircuit, filename: str) -> str:
    """Create an animated visualization of quantum circuit execution"""
    if not QISKIT_VIZ_AVAILABLE or circuit is None:
        return ""
    
    try:
        # Create animation frames
        frames = []
        num_steps = 10
        
        for i in range(num_steps):
            # Simulate circuit execution step by step
            backend = Aer.get_backend('statevector_simulator')
            job = execute(circuit, backend)
            result = job.result()
            state = result.get_statevector()
            
            # Create frame
            fig, ax = plt.subplots(figsize=(8, 6))
            plot_state_city(state, ax=ax)
            ax.set_title(f'Quantum State - Step {i+1}/{num_steps}')
            
            # Convert to image
            frame_path = os.path.join("static/quantum_viz", f"{filename}_frame_{i}.png")
            fig.savefig(frame_path, dpi=150, bbox_inches='tight')
            plt.close(fig)
            
            frames.append(frame_path)
        
        # Create animated HTML
        animation_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Quantum Circuit Animation</title>
            <style>
                .animation-container {{ text-align: center; }}
                .frame {{ max-width: 100%; height: auto; }}
            </style>
        </head>
        <body>
            <div class="animation-container">
                <h2>Quantum Circuit Execution Animation</h2>
                <img id="animation-frame" class="frame" src="{frames[0]}" alt="Quantum State">
            </div>
            <script>
                const frames = {json.dumps(frames)};
                let currentFrame = 0;
                
                function nextFrame() {{
                    currentFrame = (currentFrame + 1) % frames.length;
                    document.getElementById('animation-frame').src = frames[currentFrame];
                }}
                
                setInterval(nextFrame, 1000);
            </script>
        </body>
        </html>
        """
        
        animation_path = os.path.join("static/quantum_viz", f"{filename}_animation.html")
        with open(animation_path, 'w') as f:
            f.write(animation_html)
        
        return f"/static/quantum_viz/{filename}_animation.html"
        
    except Exception as e:
        print(f"Animation creation failed: {e}")
        return ""

