import os
from typing import Dict, Any, List
import json


def answer_with_llm(message: str, detection_memory: Dict[str, Any]) -> str:
    """Generate AI response based on detection results and user query"""
    
    # Check if we have any detection results
    has_transaction_data = bool(detection_memory.get("transactions"))
    has_phishing_data = bool(detection_memory.get("phishing"))
    
    if not has_transaction_data and not has_phishing_data:
        return "I don't have any analysis results yet. Please upload some data first and run the analysis."
    
    # Simple rule-based responses for common questions
    message_lower = message.lower()
    
    # Transaction-related queries
    if any(word in message_lower for word in ['fraud', 'suspicious', 'transaction', 'account']):
        if has_transaction_data:
            return _generate_transaction_response(message, detection_memory)
        else:
            return "I don't have transaction analysis results yet. Please upload transaction data first."
    
    # Phishing-related queries
    elif any(word in message_lower for word in ['phishing', 'url', 'website', 'link']):
        if has_phishing_data:
            return _generate_phishing_response(message, detection_memory)
        else:
            return "I don't have phishing analysis results yet. Please upload URL data first."
    
    # Help explicitly requested
    elif 'help' in message_lower:
        return _generate_help_response(detection_memory)
    
    # Default: summarize latest available results
    else:
        return _generate_summary_response(detection_memory)


def _generate_transaction_response(message: str, detection_memory: Dict[str, Any]) -> str:
    """Generate response for transaction-related queries"""
    
    # Get the most recent transaction analysis
    transactions = detection_memory.get("transactions", {})
    if not transactions:
        return "No transaction analysis results available."
    
    # Get the latest run
    latest_run = list(transactions.keys())[-1]
    data = transactions[latest_run]
    
    fraud_nodes = data.get("fraud_nodes", [])
    clusters_detected = data.get("clusters_detected", 0)
    method_used = data.get("method_used", "classical")
    
    if "fraud" in message.lower() or "suspicious" in message.lower():
        if fraud_nodes:
            return f"I detected {len(fraud_nodes)} suspicious accounts: {', '.join(fraud_nodes[:5])}{'...' if len(fraud_nodes) > 5 else ''}. These were identified using {method_used} analysis across {clusters_detected} transaction clusters."
        else:
            return "No suspicious accounts were detected in the transaction data. The analysis found no clear indicators of fraud."
    
    elif "cluster" in message.lower():
        return f"The analysis identified {clusters_detected} distinct transaction clusters. This helps identify groups of accounts that frequently transact with each other, which is useful for detecting coordinated fraud patterns."
    
    elif "method" in message.lower() or "how" in message.lower():
        return f"The fraud detection used {method_used} analysis. This involves building a network graph of transactions and using community detection algorithms to identify suspicious patterns and clusters."
    
    else:
        return f"Transaction analysis summary: {clusters_detected} clusters detected, {len(fraud_nodes)} suspicious accounts identified using {method_used} analysis."


def _generate_phishing_response(message: str, detection_memory: Dict[str, Any]) -> str:
    """Generate response for phishing-related queries"""
    
    # Get the most recent phishing analysis
    phishing_data = detection_memory.get("phishing", {})
    if not phishing_data:
        return "No phishing analysis results available."
    
    # Get the latest run
    latest_run = list(phishing_data.keys())[-1]
    data = phishing_data[latest_run]
    results = data.get("results", [])
    
    if not results:
        return "No URL analysis results available."
    
    total_urls = len(results)
    phishing_count = sum(1 for r in results if r.get("prediction") == "phishing")
    legit_count = total_urls - phishing_count
    
    if "phishing" in message.lower() or "suspicious" in message.lower():
        if phishing_count > 0:
            return f"I detected {phishing_count} suspicious URLs out of {total_urls} analyzed. The phishing detection model identified these URLs as potentially malicious based on their features and patterns."
        else:
            return f"Good news! No phishing URLs were detected among the {total_urls} URLs analyzed. All URLs appear to be legitimate."
    
    elif "url" in message.lower() or "website" in message.lower():
        return f"URL analysis summary: {total_urls} URLs analyzed, {phishing_count} flagged as phishing, {legit_count} identified as legitimate."
    
    else:
        return f"Phishing analysis results: {total_urls} URLs processed, {phishing_count} suspicious URLs detected, {legit_count} legitimate URLs identified."


def _generate_help_response(detection_memory: Dict[str, Any]) -> str:
    """Generate help response"""
    
    has_transaction_data = bool(detection_memory.get("transactions"))
    has_phishing_data = bool(detection_memory.get("phishing"))
    
    help_text = "I can help you understand the fraud detection results. Here's what I can tell you about:"
    
    if has_transaction_data:
        help_text += "\n• Transaction analysis: suspicious accounts, fraud patterns, clusters"
    
    if has_phishing_data:
        help_text += "\n• Phishing detection: suspicious URLs, risk scores, predictions"
    
    help_text += "\n\nTry asking questions like:"
    help_text += "\n• 'What suspicious accounts were detected?'"
    help_text += "\n• 'How many phishing URLs were found?'"
    help_text += "\n• 'Explain the fraud detection method'"
    help_text += "\n• 'What clusters were identified?'"
    
    return help_text


def _generate_summary_response(detection_memory: Dict[str, Any]) -> str:
    """Generate a concise summary of the latest available results"""
    has_transaction_data = bool(detection_memory.get("transactions"))
    has_phishing_data = bool(detection_memory.get("phishing"))

    parts: List[str] = []

    if has_transaction_data:
        transactions = detection_memory.get("transactions", {})
        latest_run = list(transactions.keys())[-1]
        data = transactions[latest_run]
        clusters = data.get("clusters_detected", 0)
        fraud_nodes = data.get("fraud_nodes", [])
        method = data.get("method_used", "analysis")
        summary = data.get("summary", {})
        parts.append(
            f"Transactions: {clusters} clusters, {len(fraud_nodes)} suspicious accounts, "
            f"method={method}, nodes={summary.get('num_nodes', 'N/A')}, edges={summary.get('num_edges', 'N/A')}"
        )

    if has_phishing_data:
        phishing = detection_memory.get("phishing", {})
        latest_run = list(phishing.keys())[-1]
        data = phishing[latest_run]
        results = data.get("results", [])
        total = len(results)
        phishing_count = sum(1 for r in results if r.get("prediction") == "phishing")
        parts.append(
            f"URLs: {total} analyzed, {phishing_count} flagged as phishing"
        )

    if parts:
        return " | ".join(parts)
    
    return "I don't have any analysis results yet. Please upload data and run the analysis."


