import os
import io
import traceback
from datetime import datetime
from typing import Any, Dict, Optional

from flask import Flask, Blueprint, jsonify, request, send_from_directory
from flask_cors import CORS

# Local utilities
from utils.graph_utils import (
    parse_transactions_csv,
    build_transaction_graph,
    detect_communities_with_fallback,
    detect_fraud_nodes_quantum_fallback,
    save_graph_visualization,
)
from utils.phishing_utils import (
    load_or_create_phishing_model,
    extract_url_features,
    score_urls_with_model,
)
from utils.llm_utils import answer_with_llm
from utils.auth import (
    optional_jwt_required, 
    jwt_required, 
    create_user, 
    authenticate_user, 
    generate_jwt_token,
    get_user_by_id,
    log_user_activity,
    get_user_activity
)


UPLOAD_FOLDER = os.path.join(os.getcwd(), "uploads")
GRAPHS_FOLDER = os.path.join(os.getcwd(), "static", "graphs")

# In-memory store for latest detection results to support /api/chat explanations
DETECTION_MEMORY: Dict[str, Any] = {
    "transactions": {},  # keyed by run_id
    "phishing": {},      # keyed by run_id
}


def create_app() -> Flask:
    app = Flask(__name__)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(GRAPHS_FOLDER, exist_ok=True)

    api = Blueprint("api", __name__, url_prefix="/api")

    def make_response(status: str, message: str = "", data: Optional[Dict[str, Any]] = None, http_code: int = 200):
        payload = {
            "status": status,
            "message": message,
            "data": data or {},
        }
        return jsonify(payload), http_code

    @api.route("/health", methods=["GET"])
    def health_check():
        """Health check endpoint for backend connectivity testing"""
        return make_response("success", "Backend is running", {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "version": "1.0.0"
        })

    @api.route("/test", methods=["GET"])
    def test_endpoint():
        """Simple test endpoint for basic connectivity"""
        return jsonify({
            "message": "Backend is accessible",
            "timestamp": datetime.utcnow().isoformat()
        })

    @api.route("/upload-transactions", methods=["POST"])
    @optional_jwt_required
    def upload_transactions():
        try:
            if "file" not in request.files:
                return make_response("error", "No file part in request", http_code=400)
            file = request.files["file"]
            if file.filename == "":
                return make_response("error", "No selected file", http_code=400)
            if not file.filename.lower().endswith(".csv"):
                return make_response("error", "Invalid file type. Only CSV allowed.", http_code=400)

            contents = file.read()
            if len(contents) == 0:
                return make_response("error", "Empty file uploaded", http_code=400)
            if len(contents) > 25 * 1024 * 1024:
                return make_response("error", "File too large (max 25MB)", http_code=413)

            timestamp_str = datetime.utcnow().strftime("%Y%m%dT%H%M%S%fZ")
            upload_path = os.path.join(UPLOAD_FOLDER, f"transactions_{timestamp_str}.csv")
            with open(upload_path, "wb") as f:
                f.write(contents)

            df = parse_transactions_csv(io.BytesIO(contents))

            graph = build_transaction_graph(df)

            communities = detect_communities_with_fallback(graph)
            clusters_detected = len(communities)

            run_id = f"txn_{timestamp_str}"
            fraud_nodes, method_used, viz_data = detect_fraud_nodes_quantum_fallback(graph, communities, run_id)

            graph_filename = f"transactions_graph_{timestamp_str}.html"
            graph_filepath = os.path.join(GRAPHS_FOLDER, graph_filename)
            visual_graph_url = save_graph_visualization(graph, fraud_nodes, graph_filepath)

            DETECTION_MEMORY["transactions"][run_id] = {
                "clusters_detected": clusters_detected,
                "fraud_nodes": list(fraud_nodes),
                "method_used": method_used,
                "visual_graph_url": visual_graph_url,
                "summary": {
                    "num_nodes": graph.number_of_nodes(),
                    "num_edges": graph.number_of_edges(),
                },
                "fraud_analysis": viz_data.get("fraud_analysis", {}),
                "optimization_summary": viz_data.get("optimization_summary", {})
            }

            data = {
                "run_id": run_id,
                "clusters_detected": clusters_detected,
                "fraud_nodes": list(fraud_nodes),
                "visual_graph_url": visual_graph_url,
                "method_used": method_used,
                "quantum_visualizations": viz_data,
                "fraud_analysis": viz_data.get("fraud_analysis", {}),
                "optimization_summary": viz_data.get("optimization_summary", {})
            }
            return make_response("success", "Transactions processed", data)
        except Exception as exc:
            traceback.print_exc()
            return make_response("error", f"Failed to process transactions: {exc}", http_code=500)

    @api.route("/upload-url-file", methods=["POST"])
    @optional_jwt_required
    def upload_url_file():
        try:
            if "file" not in request.files:
                return make_response("error", "No file part in request", http_code=400)
            file = request.files["file"]
            if file.filename == "":
                return make_response("error", "No selected file", http_code=400)
            if not file.filename.lower().endswith(".csv"):
                return make_response("error", "Invalid file type. Only CSV allowed.", http_code=400)

            contents = file.read()
            if len(contents) == 0:
                return make_response("error", "Empty file uploaded", http_code=400)
            if len(contents) > 25 * 1024 * 1024:
                return make_response("error", "File too large (max 25MB)", http_code=413)

            timestamp_str = datetime.utcnow().strftime("%Y%m%dT%H%M%S%fZ")
            upload_path = os.path.join(UPLOAD_FOLDER, f"urls_{timestamp_str}.csv")
            with open(upload_path, "wb") as f:
                f.write(contents)

            model, feature_names = load_or_create_phishing_model()

            results = score_urls_with_model(io.BytesIO(contents), model, feature_names)

            run_id = f"url_{timestamp_str}"
            DETECTION_MEMORY["phishing"][run_id] = {
                "results": results,
            }

            data = {
                "run_id": run_id,
                "results": results,
            }
            return make_response("success", "URL file processed", data)
        except Exception as exc:
            traceback.print_exc()
            return make_response("error", f"Failed to process URL file: {exc}", http_code=500)

    @api.route("/check-url", methods=["POST"])
    @optional_jwt_required
    def check_url():
        try:
            payload = request.get_json(silent=True) or {}
            url_value = payload.get("url")
            if not url_value:
                return make_response("error", "Missing 'url' in request body", http_code=400)

            model, feature_names = load_or_create_phishing_model()
            features = extract_url_features(url_value)
            vector = [features.get(name, 0.0) for name in feature_names]
            risk_score = float(model.predict_proba([vector])[0][1]) if hasattr(model, "predict_proba") else float(model.predict([vector])[0])
            prediction = "phishing" if risk_score >= 0.5 else "legit"

            explanation = f"URL length={features['length']}, has_ip={bool(features['has_ip'])}, keywords={int(features['suspicious_keywords'])}, digits={features['num_digits']}"

            data = {
                "url": url_value,
                "risk_score": risk_score,
                "prediction": prediction,
                "explanation": explanation,
            }
            return make_response("success", "URL scored", data)
        except Exception as exc:
            traceback.print_exc()
            return make_response("error", f"Failed to score URL: {exc}", http_code=500)

    @api.route("/chat", methods=["POST"])
    @optional_jwt_required
    def chat():
        try:
            payload = request.get_json(silent=True) or {}
            message = payload.get("message", "")
            if not message:
                return make_response("error", "Missing 'message' in request body", http_code=400)

            response_text = answer_with_llm(message, DETECTION_MEMORY)

            return make_response("success", "OK", {"response": response_text})
        except Exception as exc:
            traceback.print_exc()
            return make_response("error", f"Failed to process chat: {exc}", http_code=500)

    # Authentication endpoints
    @api.route("/register", methods=["POST"])
    def register():
        """Register a new user account"""
        try:
            payload = request.get_json(silent=True) or {}
            username = payload.get("username")
            email = payload.get("email")
            password = payload.get("password")
            
            if not all([username, email, password]):
                return make_response("error", "Missing required fields: username, email, password", http_code=400)
            
            if len(password) < 6:
                return make_response("error", "Password must be at least 6 characters long", http_code=400)
            
            result = create_user(username, email, password)
            
            if result["success"]:
                return make_response("success", "User registered successfully", {
                    "user_id": result["user_id"],
                    "username": result["username"],
                    "email": result["email"]
                })
            else:
                return make_response("error", result["message"], http_code=400)
                
        except Exception as exc:
            traceback.print_exc()
            return make_response("error", f"Registration failed: {exc}", http_code=500)

    @api.route("/login", methods=["POST"])
    def login():
        """Authenticate user and return JWT token"""
        try:
            payload = request.get_json(silent=True) or {}
            username = payload.get("username")
            password = payload.get("password")
            
            if not all([username, password]):
                return make_response("error", "Missing username or password", http_code=400)
            
            user_data = authenticate_user(username, password)
            
            if user_data:
                token = generate_jwt_token(user_data)
                return make_response("success", "Login successful", {
                    "token": token,
                    "user": {
                        "id": user_data["id"],
                        "username": user_data["username"],
                        "email": user_data["email"],
                        "role": user_data["role"]
                    }
                })
            else:
                return make_response("error", "Invalid username or password", http_code=401)
                
        except Exception as exc:
            traceback.print_exc()
            return make_response("error", f"Login failed: {exc}", http_code=500)

    @api.route("/profile", methods=["GET"])
    @jwt_required
    def get_profile():
        """Get current user profile"""
        try:
            user_id = request.current_user["user_id"]
            user_data = get_user_by_id(user_id)
            
            if user_data:
                return make_response("success", "Profile retrieved", user_data)
            else:
                return make_response("error", "User not found", http_code=404)
                
        except Exception as exc:
            traceback.print_exc()
            return make_response("error", f"Failed to get profile: {exc}", http_code=500)

    @api.route("/activity", methods=["GET"])
    @jwt_required
    def get_user_activity_log():
        """Get user activity history"""
        try:
            user_id = request.current_user["user_id"]
            limit = request.args.get("limit", 50, type=int)
            
            activities = get_user_activity(user_id, limit)
            return make_response("success", "Activity log retrieved", {"activities": activities})
            
        except Exception as exc:
            traceback.print_exc()
            return make_response("error", f"Failed to get activity log: {exc}", http_code=500)

    @api.route("/quantum-dashboard/<run_id>", methods=["GET"])
    def get_quantum_dashboard(run_id: str):
        """Get quantum optimization dashboard for a specific run"""
        try:
            # Check if run exists in memory
            if run_id not in DETECTION_MEMORY.get("transactions", {}):
                return make_response("error", f"Run {run_id} not found", http_code=404)
            
            txn_data = DETECTION_MEMORY["transactions"][run_id]
            quantum_viz = txn_data.get("quantum_visualizations", {})
            
            if not quantum_viz:
                return make_response("error", "No quantum visualizations available for this run", http_code=404)
            
            return make_response("success", "Quantum dashboard data retrieved", {
                "run_id": run_id,
                "dashboard_url": quantum_viz.get("dashboard_viz", ""),
                "circuit_url": quantum_viz.get("circuit_viz", ""),
                "progress_url": quantum_viz.get("progress_viz", ""),
                "state_url": quantum_viz.get("state_viz", ""),
                "optimization_summary": quantum_viz.get("optimization_summary", {})
            })
        except Exception as exc:
            traceback.print_exc()
            return make_response("error", f"Failed to get quantum dashboard: {exc}", http_code=500)

    @api.route("/quantum-animation/<run_id>", methods=["GET"])
    def get_quantum_animation(run_id: str):
        """Get quantum circuit animation for a specific run"""
        try:
            from utils.quantum_viz import create_quantum_animation
            from qiskit import QuantumCircuit
            
            # Create a sample circuit for animation
            circuit = QuantumCircuit(2)
            circuit.h(0)
            circuit.cx(0, 1)
            circuit.measure_all()
            
            animation_url = create_quantum_animation(circuit, run_id)
            
            if animation_url:
                return make_response("success", "Quantum animation created", {
                    "run_id": run_id,
                    "animation_url": animation_url
                })
            else:
                return make_response("error", "Failed to create quantum animation", http_code=500)
        except Exception as exc:
            traceback.print_exc()
            return make_response("error", f"Failed to create quantum animation: {exc}", http_code=500)

    # Register the API blueprint after all routes are defined
    app.register_blueprint(api)

    # Health check route
    @app.route("/health")
    def health():
        return jsonify({"status": "ok", "message": "Quantum Fraud Detection Backend running", "data": {}})

    # Add static file serving routes
    @app.route("/static/graphs/<path:filename>")
    def serve_graph(filename: str):
        return send_from_directory(GRAPHS_FOLDER, filename)

    @app.route("/static/quantum_viz/<path:filename>")
    def serve_quantum_viz(filename: str):
        return send_from_directory("static/quantum_viz", filename)

    # Add routes for main frontend pages
    @app.route("/")
    def root():
        """Root route - redirect to login"""
        return send_from_directory("static", "login.html")

    @app.route("/login")
    def login_page():
        """Login page"""
        return send_from_directory("static", "login.html")

    @app.route("/ui")
    def main_interface():
        """Main 2D interface"""
        return send_from_directory("static", "index.html")

    @app.route("/debug")
    def debug_page():
        """Debug page for testing frontend-backend connection"""
        return send_from_directory("static", "debug.html")

    @app.route("/static/<path:filename>")
    def serve_static(filename: str):
        """Serve static files from static directory"""
        return send_from_directory("static", filename)

    return app


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app = create_app()
    app.run(host="0.0.0.0", port=port, debug=True)
