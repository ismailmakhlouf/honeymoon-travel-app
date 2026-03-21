"""
Honeymoon Travel Planner Application

A Databricks Apps application for multi-destination honeymoon planning
with price normalization, bundle deconstruction, and weighted scoring.
"""

import os
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="Honeymoon Travel Planner",
    description="Plan your perfect honeymoon across Maldives, Thailand, and Seychelles",
    version="1.0.0"
)

# Import and include routes
from routes.travel import router as travel_router
from routes.youtube import router as youtube_router
app.include_router(travel_router)
app.include_router(youtube_router)


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "app": "Honeymoon Travel Planner"}


@app.get("/", response_class=HTMLResponse)
def serve_frontend():
    """Serve the main application frontend."""
    return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Honeymoon Travel Planner</title>
    <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;500;600;700&family=Crimson+Pro:wght@300;400;500&display=swap" rel="stylesheet">
    <style>
        :root {
            --deep-ocean: #0a1628;
            --midnight: #162447;
            --coral: #e85a4f;
            --sand: #f4e4bc;
            --turquoise: #2ec4b6;
            --pearl: #fefefe;
            --gold: #d4a574;
            --lagoon: #0077b6;
            --sunset: #ff6b6b;
            --palm: #2d6a4f;
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Crimson Pro', Georgia, serif;
            background: var(--deep-ocean);
            color: var(--pearl);
            min-height: 100vh;
            overflow-x: hidden;
        }

        /* Animated background */
        .bg-pattern {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: -1;
            background: 
                radial-gradient(ellipse at 20% 80%, rgba(46, 196, 182, 0.15) 0%, transparent 50%),
                radial-gradient(ellipse at 80% 20%, rgba(0, 119, 182, 0.15) 0%, transparent 50%),
                radial-gradient(ellipse at 50% 50%, rgba(212, 165, 116, 0.08) 0%, transparent 60%),
                linear-gradient(180deg, var(--deep-ocean) 0%, var(--midnight) 100%);
        }

        .wave-decoration {
            position: fixed;
            bottom: 0;
            left: 0;
            width: 100%;
            height: 200px;
            background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1440 320'%3E%3Cpath fill='%232ec4b6' fill-opacity='0.1' d='M0,96L48,112C96,128,192,160,288,186.7C384,213,480,235,576,213.3C672,192,768,128,864,128C960,128,1056,192,1152,208C1248,224,1344,192,1392,176L1440,160L1440,320L1392,320C1344,320,1248,320,1152,320C1056,320,960,320,864,320C768,320,672,320,576,320C480,320,384,320,288,320C192,320,96,320,48,320L0,320Z'%3E%3C/path%3E%3C/svg%3E") no-repeat bottom;
            background-size: cover;
            pointer-events: none;
            animation: wave 15s ease-in-out infinite;
        }

        @keyframes wave {
            0%, 100% { transform: translateX(0); }
            50% { transform: translateX(-20px); }
        }

        /* Header */
        header {
            padding: 2rem 4rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid rgba(212, 165, 116, 0.2);
            backdrop-filter: blur(10px);
            position: sticky;
            top: 0;
            z-index: 100;
            background: rgba(10, 22, 40, 0.8);
        }

        .logo {
            display: flex;
            align-items: center;
            gap: 1rem;
        }

        .logo-icon {
            width: 48px;
            height: 48px;
            background: linear-gradient(135deg, var(--turquoise), var(--lagoon));
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.5rem;
        }

        .logo h1 {
            font-family: 'Playfair Display', serif;
            font-size: 1.75rem;
            font-weight: 600;
            background: linear-gradient(135deg, var(--sand), var(--gold));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .header-actions {
            display: flex;
            gap: 1rem;
        }

        .btn {
            padding: 0.75rem 1.5rem;
            border-radius: 8px;
            border: none;
            cursor: pointer;
            font-family: 'Crimson Pro', serif;
            font-size: 1rem;
            font-weight: 500;
            transition: all 0.3s ease;
        }

        .btn-primary {
            background: linear-gradient(135deg, var(--turquoise), var(--lagoon));
            color: var(--pearl);
        }

        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(46, 196, 182, 0.3);
        }

        .btn-secondary {
            background: transparent;
            border: 1px solid var(--gold);
            color: var(--gold);
        }

        .btn-secondary:hover {
            background: rgba(212, 165, 116, 0.1);
        }

        /* Main content */
        main {
            padding: 2rem 4rem 6rem;
            max-width: 1600px;
            margin: 0 auto;
        }

        /* Hero section */
        .hero {
            text-align: center;
            padding: 3rem 0 4rem;
        }

        .hero h2 {
            font-family: 'Playfair Display', serif;
            font-size: 3.5rem;
            font-weight: 400;
            margin-bottom: 1rem;
            line-height: 1.2;
        }

        .hero h2 span {
            background: linear-gradient(135deg, var(--turquoise), var(--coral));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .hero p {
            font-size: 1.25rem;
            color: rgba(254, 254, 254, 0.7);
            max-width: 700px;
            margin: 0 auto;
            line-height: 1.8;
        }

        /* Destination pills */
        .destinations-bar {
            display: flex;
            justify-content: center;
            gap: 1rem;
            margin: 2rem 0 3rem;
            flex-wrap: wrap;
        }

        .destination-pill {
            padding: 0.5rem 1.5rem;
            background: rgba(46, 196, 182, 0.15);
            border: 1px solid rgba(46, 196, 182, 0.3);
            border-radius: 50px;
            color: var(--turquoise);
            font-size: 0.95rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        /* Tabs */
        .tabs {
            display: flex;
            gap: 0.5rem;
            background: rgba(22, 36, 71, 0.5);
            padding: 0.5rem;
            border-radius: 12px;
            margin-bottom: 2rem;
            overflow-x: auto;
        }

        .tab {
            padding: 1rem 1.5rem;
            background: transparent;
            border: none;
            color: rgba(254, 254, 254, 0.6);
            cursor: pointer;
            border-radius: 8px;
            font-family: 'Crimson Pro', serif;
            font-size: 1rem;
            white-space: nowrap;
            transition: all 0.3s ease;
        }

        .tab.active {
            background: linear-gradient(135deg, var(--turquoise), var(--lagoon));
            color: var(--pearl);
        }

        .tab:hover:not(.active) {
            background: rgba(46, 196, 182, 0.1);
            color: var(--turquoise);
        }

        /* Tab content */
        .tab-content {
            display: none;
        }

        .tab-content.active {
            display: block;
            animation: fadeIn 0.5s ease;
        }

        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }

        /* Cards grid */
        .cards-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(380px, 1fr));
            gap: 1.5rem;
            margin-bottom: 2rem;
        }

        .card {
            background: linear-gradient(145deg, rgba(22, 36, 71, 0.8), rgba(10, 22, 40, 0.9));
            border: 1px solid rgba(212, 165, 116, 0.15);
            border-radius: 16px;
            padding: 1.5rem;
            transition: all 0.3s ease;
        }

        .card:hover {
            transform: translateY(-4px);
            border-color: rgba(46, 196, 182, 0.3);
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
        }

        .card-header {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            margin-bottom: 1rem;
        }

        .card-title {
            font-family: 'Playfair Display', serif;
            font-size: 1.25rem;
            font-weight: 500;
            color: var(--sand);
        }

        .card-badge {
            padding: 0.25rem 0.75rem;
            border-radius: 50px;
            font-size: 0.75rem;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .badge-maldives { background: rgba(0, 119, 182, 0.3); color: #4da6ff; }
        .badge-thailand { background: rgba(232, 90, 79, 0.3); color: #ff8a80; }
        .badge-seychelles { background: rgba(45, 106, 79, 0.3); color: #6fcf97; }

        .card-operator {
            font-size: 0.9rem;
            color: rgba(254, 254, 254, 0.5);
            margin-bottom: 1rem;
        }

        .card-details {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 0.75rem;
            margin-bottom: 1.25rem;
        }

        .detail-item {
            display: flex;
            flex-direction: column;
            gap: 0.25rem;
        }

        .detail-label {
            font-size: 0.75rem;
            color: rgba(254, 254, 254, 0.4);
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .detail-value {
            font-size: 1rem;
            color: var(--pearl);
        }

        .amenities {
            display: flex;
            gap: 0.5rem;
            flex-wrap: wrap;
            margin-bottom: 1rem;
        }

        .amenity {
            padding: 0.25rem 0.5rem;
            background: rgba(46, 196, 182, 0.1);
            border: 1px solid rgba(46, 196, 182, 0.2);
            border-radius: 4px;
            font-size: 0.75rem;
            color: var(--turquoise);
        }

        .price-section {
            display: flex;
            justify-content: space-between;
            align-items: flex-end;
            padding-top: 1rem;
            border-top: 1px solid rgba(212, 165, 116, 0.1);
        }

        .listed-price {
            font-size: 0.9rem;
            color: rgba(254, 254, 254, 0.4);
            text-decoration: line-through;
        }

        .true-price {
            font-family: 'Playfair Display', serif;
            font-size: 1.75rem;
            font-weight: 600;
            color: var(--turquoise);
        }

        .per-night {
            font-size: 0.85rem;
            color: rgba(254, 254, 254, 0.5);
        }

        /* Comparison Table */
        .comparison-table-wrapper {
            overflow-x: auto;
            border-radius: 16px;
            background: linear-gradient(145deg, rgba(22, 36, 71, 0.8), rgba(10, 22, 40, 0.9));
            border: 1px solid rgba(212, 165, 116, 0.15);
        }

        .comparison-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 0.9rem;
        }

        .comparison-table th {
            padding: 1rem;
            text-align: left;
            background: rgba(10, 22, 40, 0.5);
            color: var(--gold);
            font-family: 'Playfair Display', serif;
            font-weight: 500;
            white-space: nowrap;
            position: sticky;
            top: 0;
        }

        .comparison-table td {
            padding: 1rem;
            border-bottom: 1px solid rgba(212, 165, 116, 0.1);
            vertical-align: middle;
        }

        .comparison-table tr:hover td {
            background: rgba(46, 196, 182, 0.05);
        }

        .comparison-table .highlight {
            color: var(--turquoise);
            font-weight: 500;
        }

        .comparison-table .warning {
            color: var(--coral);
        }

        /* Scores Table */
        .scores-section {
            margin-top: 2rem;
        }

        .score-card {
            background: linear-gradient(145deg, rgba(22, 36, 71, 0.8), rgba(10, 22, 40, 0.9));
            border: 1px solid rgba(212, 165, 116, 0.15);
            border-radius: 16px;
            padding: 1.5rem;
            margin-bottom: 1rem;
            display: grid;
            grid-template-columns: auto 1fr auto;
            gap: 1.5rem;
            align-items: center;
        }

        .score-rank {
            width: 60px;
            height: 60px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-family: 'Playfair Display', serif;
            font-size: 1.5rem;
            font-weight: 600;
        }

        .rank-1 { background: linear-gradient(135deg, #ffd700, #ffb347); color: #1a1a2e; }
        .rank-2 { background: linear-gradient(135deg, #c0c0c0, #a8a8a8); color: #1a1a2e; }
        .rank-3 { background: linear-gradient(135deg, #cd7f32, #8b4513); color: white; }
        .rank-other { background: rgba(46, 196, 182, 0.2); color: var(--turquoise); }

        .score-info h4 {
            font-family: 'Playfair Display', serif;
            font-size: 1.25rem;
            color: var(--sand);
            margin-bottom: 0.5rem;
        }

        .score-bars {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 1rem;
        }

        .score-bar-item {
            display: flex;
            flex-direction: column;
            gap: 0.25rem;
        }

        .score-bar-label {
            font-size: 0.7rem;
            color: rgba(254, 254, 254, 0.5);
            text-transform: uppercase;
        }

        .score-bar-track {
            height: 6px;
            background: rgba(254, 254, 254, 0.1);
            border-radius: 3px;
            overflow: hidden;
        }

        .score-bar-fill {
            height: 100%;
            border-radius: 3px;
            transition: width 0.5s ease;
        }

        .score-bar-fill.cost { background: var(--turquoise); }
        .score-bar-fill.luxury { background: var(--gold); }
        .score-bar-fill.access { background: var(--lagoon); }
        .score-bar-fill.points { background: var(--coral); }

        .total-score {
            text-align: center;
        }

        .total-score-value {
            font-family: 'Playfair Display', serif;
            font-size: 2.5rem;
            font-weight: 600;
            background: linear-gradient(135deg, var(--turquoise), var(--gold));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .total-score-label {
            font-size: 0.75rem;
            color: rgba(254, 254, 254, 0.5);
            text-transform: uppercase;
        }

        /* Preferences Panel */
        .preferences-panel {
            background: linear-gradient(145deg, rgba(22, 36, 71, 0.8), rgba(10, 22, 40, 0.9));
            border: 1px solid rgba(212, 165, 116, 0.15);
            border-radius: 16px;
            padding: 2rem;
            margin-bottom: 2rem;
        }

        .preferences-panel h3 {
            font-family: 'Playfair Display', serif;
            font-size: 1.5rem;
            color: var(--sand);
            margin-bottom: 1.5rem;
        }

        .sliders-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1.5rem;
            margin-bottom: 1.5rem;
        }

        .slider-group {
            display: flex;
            flex-direction: column;
            gap: 0.5rem;
        }

        .slider-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .slider-label {
            font-size: 0.9rem;
            color: rgba(254, 254, 254, 0.8);
        }

        .slider-value {
            font-family: 'Playfair Display', serif;
            font-size: 1.1rem;
            color: var(--turquoise);
        }

        input[type="range"] {
            width: 100%;
            height: 8px;
            border-radius: 4px;
            background: rgba(254, 254, 254, 0.1);
            outline: none;
            -webkit-appearance: none;
        }

        input[type="range"]::-webkit-slider-thumb {
            -webkit-appearance: none;
            width: 20px;
            height: 20px;
            border-radius: 50%;
            background: var(--turquoise);
            cursor: pointer;
            box-shadow: 0 4px 10px rgba(46, 196, 182, 0.3);
        }

        /* Promotions */
        .promo-card {
            background: linear-gradient(145deg, rgba(232, 90, 79, 0.1), rgba(22, 36, 71, 0.8));
            border: 1px solid rgba(232, 90, 79, 0.3);
        }

        .promo-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            padding: 0.5rem 1rem;
            background: rgba(232, 90, 79, 0.2);
            border-radius: 50px;
            color: var(--coral);
            font-size: 0.85rem;
            margin-bottom: 1rem;
        }

        .promo-verified {
            display: inline-flex;
            align-items: center;
            gap: 0.25rem;
            padding: 0.25rem 0.75rem;
            border-radius: 50px;
            font-size: 0.75rem;
        }

        .verified-true {
            background: rgba(46, 196, 182, 0.2);
            color: var(--turquoise);
        }

        .verified-false {
            background: rgba(254, 254, 254, 0.1);
            color: rgba(254, 254, 254, 0.5);
        }

        .genuine-true {
            background: rgba(45, 106, 79, 0.3);
            color: #6fcf97;
        }

        .genuine-false {
            background: rgba(232, 90, 79, 0.2);
            color: var(--coral);
        }

        /* Loyalty Programs */
        .loyalty-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 1.5rem;
        }

        .loyalty-card {
            background: linear-gradient(145deg, rgba(22, 36, 71, 0.8), rgba(10, 22, 40, 0.9));
            border: 1px solid rgba(212, 165, 116, 0.15);
            border-radius: 16px;
            padding: 1.5rem;
        }

        .loyalty-type-badge {
            padding: 0.25rem 0.75rem;
            border-radius: 4px;
            font-size: 0.7rem;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .type-credit_card { background: rgba(212, 165, 116, 0.2); color: var(--gold); }
        .type-hotel { background: rgba(0, 119, 182, 0.2); color: #4da6ff; }
        .type-airline { background: rgba(46, 196, 182, 0.2); color: var(--turquoise); }

        .points-balance {
            font-family: 'Playfair Display', serif;
            font-size: 2rem;
            color: var(--turquoise);
            margin: 1rem 0 0.5rem;
        }

        .points-value {
            color: rgba(254, 254, 254, 0.5);
            font-size: 0.9rem;
        }

        /* Loading state */
        .loading {
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 4rem;
        }

        .spinner {
            width: 50px;
            height: 50px;
            border: 3px solid rgba(46, 196, 182, 0.2);
            border-top-color: var(--turquoise);
            border-radius: 50%;
            animation: spin 1s linear infinite;
        }

        @keyframes spin {
            to { transform: rotate(360deg); }
        }

        /* Alert */
        .alert {
            padding: 1rem 1.5rem;
            border-radius: 8px;
            margin-bottom: 1.5rem;
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }

        .alert-success {
            background: rgba(45, 106, 79, 0.2);
            border: 1px solid rgba(45, 106, 79, 0.3);
            color: #6fcf97;
        }

        .alert-error {
            background: rgba(232, 90, 79, 0.2);
            border: 1px solid rgba(232, 90, 79, 0.3);
            color: var(--coral);
        }

        .alert-info {
            background: rgba(0, 119, 182, 0.2);
            border: 1px solid rgba(0, 119, 182, 0.3);
            color: #4da6ff;
        }

        /* Responsive */
        @media (max-width: 768px) {
            header {
                padding: 1rem 1.5rem;
                flex-direction: column;
                gap: 1rem;
            }

            main {
                padding: 1.5rem;
            }

            .hero h2 {
                font-size: 2rem;
            }

            .cards-grid {
                grid-template-columns: 1fr;
            }

            .score-card {
                grid-template-columns: 1fr;
                text-align: center;
            }

            .score-bars {
                grid-template-columns: repeat(2, 1fr);
            }
        }

        /* Chat Panel */
        .chat-panel {
            position: fixed;
            bottom: 20px;
            right: 20px;
            width: 420px;
            max-height: 600px;
            background: linear-gradient(145deg, rgba(22, 36, 71, 0.98), rgba(10, 22, 40, 0.98));
            border: 1px solid rgba(212, 165, 116, 0.3);
            border-radius: 16px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.5);
            display: flex;
            flex-direction: column;
            z-index: 1000;
            transition: all 0.3s ease;
        }

        .chat-panel.minimized {
            height: 60px;
            max-height: 60px;
            overflow: hidden;
        }

        .chat-header {
            padding: 1rem 1.25rem;
            background: linear-gradient(135deg, var(--turquoise), var(--lagoon));
            border-radius: 16px 16px 0 0;
            display: flex;
            justify-content: space-between;
            align-items: center;
            cursor: pointer;
        }

        .chat-header h4 {
            margin: 0;
            font-family: 'Playfair Display', serif;
            font-size: 1.1rem;
            color: white;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        .chat-toggle {
            background: none;
            border: none;
            color: white;
            font-size: 1.5rem;
            cursor: pointer;
            transition: transform 0.3s ease;
        }

        .chat-panel.minimized .chat-toggle {
            transform: rotate(180deg);
        }

        .chat-messages {
            flex: 1;
            overflow-y: auto;
            padding: 1rem;
            display: flex;
            flex-direction: column;
            gap: 0.75rem;
            max-height: 400px;
        }

        .chat-message {
            padding: 0.75rem 1rem;
            border-radius: 12px;
            max-width: 90%;
            line-height: 1.5;
            font-size: 0.9rem;
        }

        .chat-message.user {
            background: linear-gradient(135deg, var(--turquoise), var(--lagoon));
            color: white;
            align-self: flex-end;
            border-bottom-right-radius: 4px;
        }

        .chat-message.assistant {
            background: rgba(254, 254, 254, 0.1);
            color: var(--pearl);
            align-self: flex-start;
            border-bottom-left-radius: 4px;
            white-space: pre-wrap;
        }

        .chat-message.system {
            background: rgba(212, 165, 116, 0.2);
            color: var(--gold);
            align-self: center;
            font-size: 0.8rem;
            text-align: center;
        }

        .chat-input-area {
            padding: 1rem;
            border-top: 1px solid rgba(212, 165, 116, 0.2);
            display: flex;
            gap: 0.5rem;
        }

        .chat-input {
            flex: 1;
            padding: 0.75rem 1rem;
            background: rgba(254, 254, 254, 0.1);
            border: 1px solid rgba(212, 165, 116, 0.2);
            border-radius: 8px;
            color: var(--pearl);
            font-family: 'Crimson Pro', serif;
            font-size: 0.95rem;
            outline: none;
            transition: border-color 0.3s ease;
        }

        .chat-input:focus {
            border-color: var(--turquoise);
        }

        .chat-input::placeholder {
            color: rgba(254, 254, 254, 0.4);
        }

        .chat-send {
            padding: 0.75rem 1.25rem;
            background: linear-gradient(135deg, var(--turquoise), var(--lagoon));
            border: none;
            border-radius: 8px;
            color: white;
            cursor: pointer;
            font-size: 1.1rem;
            transition: transform 0.2s ease;
        }

        .chat-send:hover {
            transform: scale(1.05);
        }

        .chat-suggestions {
            padding: 0.5rem 1rem;
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            border-top: 1px solid rgba(212, 165, 116, 0.1);
        }

        .chat-suggestion {
            padding: 0.4rem 0.75rem;
            background: rgba(46, 196, 182, 0.1);
            border: 1px solid rgba(46, 196, 182, 0.2);
            border-radius: 20px;
            color: var(--turquoise);
            font-size: 0.75rem;
            cursor: pointer;
            transition: all 0.2s ease;
        }

        .chat-suggestion:hover {
            background: rgba(46, 196, 182, 0.2);
        }

        /* Active filters display */
        .active-filters {
            padding: 0.75rem 1rem;
            background: rgba(232, 90, 79, 0.1);
            border-bottom: 1px solid rgba(232, 90, 79, 0.2);
            display: flex;
            align-items: center;
            gap: 0.5rem;
            flex-wrap: wrap;
        }

        .filter-tag {
            padding: 0.25rem 0.75rem;
            background: rgba(232, 90, 79, 0.2);
            border-radius: 20px;
            color: var(--coral);
            font-size: 0.75rem;
            display: flex;
            align-items: center;
            gap: 0.25rem;
        }

        .filter-tag .remove {
            cursor: pointer;
            font-weight: bold;
        }

        @media (max-width: 768px) {
            .chat-panel {
                width: calc(100% - 40px);
                right: 20px;
                left: 20px;
            }
        }
    </style>
</head>
<body>
    <div class="bg-pattern"></div>
    <div class="wave-decoration"></div>

    <header>
        <div class="logo">
            <div class="logo-icon">🌴</div>
            <h1>Honeymoon Planner</h1>
        </div>
        <div class="header-actions">
            <button class="btn btn-secondary" onclick="initializeData()">Initialize Data</button>
            <button class="btn btn-primary" onclick="refreshAll()">Refresh All</button>
        </div>
    </header>

    <main>
        <section class="hero">
            <h2>Plan Your <span>Perfect Honeymoon</span></h2>
            <p>Compare travel options across Maldives, Thailand, and Seychelles with true cost analysis, bundle deconstruction, and personalized scoring.</p>
            
            <div class="destinations-bar">
                <div class="destination-pill">
                    <span>🏝️</span> Maldives
                </div>
                <div class="destination-pill">
                    <span>🛕</span> Thailand
                </div>
                <div class="destination-pill">
                    <span>🐢</span> Seychelles
                </div>
            </div>
        </section>

        <div id="alert-container"></div>

        <div class="tabs">
            <button class="tab active" data-tab="comparison">Comparison Table</button>
            <button class="tab" data-tab="scores">Weighted Scores</button>
            <button class="tab" data-tab="options">All Options</button>
            <button class="tab" data-tab="promotions">Promotions</button>
            <button class="tab" data-tab="loyalty">Loyalty Programs</button>
        </div>

        <!-- Comparison Tab -->
        <div id="comparison-tab" class="tab-content active">
            <div id="comparison-content">
                <div class="loading"><div class="spinner"></div></div>
            </div>
        </div>

        <!-- Scores Tab -->
        <div id="scores-tab" class="tab-content">
            <div class="preferences-panel">
                <h3>Customize Your Priorities</h3>
                <div class="sliders-grid">
                    <div class="slider-group">
                        <div class="slider-header">
                            <span class="slider-label">Cost Priority</span>
                            <span class="slider-value" id="cost-value">30%</span>
                        </div>
                        <input type="range" id="weight-cost" min="0" max="100" value="30" oninput="updateSliders()">
                    </div>
                    <div class="slider-group">
                        <div class="slider-header">
                            <span class="slider-label">Luxury Priority</span>
                            <span class="slider-value" id="luxury-value">25%</span>
                        </div>
                        <input type="range" id="weight-luxury" min="0" max="100" value="25" oninput="updateSliders()">
                    </div>
                    <div class="slider-group">
                        <div class="slider-header">
                            <span class="slider-label">Accessibility Priority</span>
                            <span class="slider-value" id="access-value">20%</span>
                        </div>
                        <input type="range" id="weight-accessibility" min="0" max="100" value="20" oninput="updateSliders()">
                    </div>
                    <div class="slider-group">
                        <div class="slider-header">
                            <span class="slider-label">Points Value Priority</span>
                            <span class="slider-value" id="points-value">25%</span>
                        </div>
                        <input type="range" id="weight-points" min="0" max="100" value="25" oninput="updateSliders()">
                    </div>
                </div>
                <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 1rem;">
                    <div id="weight-total" style="font-size: 1.1rem;">
                        Total: <span id="total-value" style="font-weight: 600; color: var(--turquoise);">100%</span>
                        <span id="total-status" style="margin-left: 0.5rem;"></span>
                    </div>
                    <button class="btn btn-primary" onclick="savePreferences()">Apply & Recalculate Scores</button>
                </div>
            </div>
            <div id="scores-content">
                <div class="loading"><div class="spinner"></div></div>
            </div>
        </div>

        <!-- Options Tab -->
        <div id="options-tab" class="tab-content">
            <div id="options-content">
                <div class="loading"><div class="spinner"></div></div>
            </div>
        </div>

        <!-- Promotions Tab -->
        <div id="promotions-tab" class="tab-content">
            <div id="promotions-content">
                <div class="loading"><div class="spinner"></div></div>
            </div>
        </div>

        <!-- Loyalty Tab -->
        <div id="loyalty-tab" class="tab-content">
            <div id="loyalty-content">
                <div class="loading"><div class="spinner"></div></div>
            </div>
        </div>
    </main>

    <!-- Chat Panel -->
    <div class="chat-panel" id="chat-panel">
        <div class="chat-header" onclick="toggleChat()">
            <h4>💬 Travel Assistant</h4>
            <button class="chat-toggle">▼</button>
        </div>
        <div id="active-filters" class="active-filters" style="display: none;">
            <span style="color: rgba(254,254,254,0.5); font-size: 0.75rem;">Active filters:</span>
        </div>
        <div class="chat-messages" id="chat-messages">
            <div class="chat-message assistant">
                Hi! I'm your travel planning assistant. I can help you:
                
• Filter options by destination, price, or amenities
• Find the best value or cheapest options
• Sort and compare travel packages
• Add new listings

Try asking me something like "Show me Maldives options" or "What's under $10,000?"
            </div>
        </div>
        <div class="chat-suggestions">
            <span class="chat-suggestion" onclick="sendSuggestion('Show Maldives options')">🏝️ Maldives</span>
            <span class="chat-suggestion" onclick="sendSuggestion('Show under $10000')">💰 Under $10k</span>
            <span class="chat-suggestion" onclick="sendSuggestion('Best value')">⭐ Best value</span>
            <span class="chat-suggestion" onclick="sendSuggestion('Show overwater villas')">🌊 Overwater</span>
            <span class="chat-suggestion" onclick="sendSuggestion('Show all')">🔄 Reset</span>
        </div>
        <div class="chat-input-area">
            <input type="text" class="chat-input" id="chat-input" placeholder="Ask me anything..." onkeypress="handleChatKeypress(event)">
            <button class="chat-send" onclick="sendChatMessage()">➤</button>
        </div>
    </div>

    <script>
        // Tab switching
        document.querySelectorAll('.tab').forEach(tab => {
            tab.addEventListener('click', () => {
                document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
                document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
                tab.classList.add('active');
                document.getElementById(tab.dataset.tab + '-tab').classList.add('active');
            });
        });

        // Show alert
        function showAlert(message, type = 'info') {
            const container = document.getElementById('alert-container');
            container.innerHTML = `<div class="alert alert-${type}">${message}</div>`;
            setTimeout(() => container.innerHTML = '', 5000);
        }

        // Format currency
        function formatCurrency(value) {
            if (value === null || value === undefined) return '-';
            return '$' + Number(value).toLocaleString('en-US', { minimumFractionDigits: 0, maximumFractionDigits: 0 });
        }

        // Get destination badge class
        function getDestinationBadge(country) {
            const badges = {
                'Maldives': 'badge-maldives',
                'Thailand': 'badge-thailand',
                'Seychelles': 'badge-seychelles'
            };
            return badges[country] || 'badge-maldives';
        }

        // Selected loyalty programs storage
        let selectedLoyaltyPrograms = [];
        let loyaltyProgramsData = [];

        // Toggle loyalty program selection
        function toggleLoyaltyProgram(programId) {
            const idx = selectedLoyaltyPrograms.indexOf(programId);
            if (idx > -1) {
                selectedLoyaltyPrograms.splice(idx, 1);
            } else {
                selectedLoyaltyPrograms.push(programId);
            }
            // Save to localStorage
            localStorage.setItem('selectedLoyaltyPrograms', JSON.stringify(selectedLoyaltyPrograms));
            // Re-render loyalty cards and comparison table
            renderLoyaltyCards();
            loadComparison();
        }

        // Calculate points earned for a booking
        function calculatePointsEarned(optionId, totalCost) {
            if (selectedLoyaltyPrograms.length === 0 || loyaltyProgramsData.length === 0) {
                return '<span style="color: rgba(254,254,254,0.4);">Select programs</span>';
            }
            
            let html = '<div style="font-size: 0.8rem;">';
            let totalValue = 0;
            
            selectedLoyaltyPrograms.forEach(progId => {
                const program = loyaltyProgramsData.find(p => p.id === progId);
                if (program) {
                    const pointsEarned = Math.round(Number(totalCost) * Number(program.earn_rate_per_dollar));
                    const pointsValue = pointsEarned * Number(program.points_value_usd);
                    totalValue += pointsValue;
                    html += `<div style="margin-bottom: 2px;"><span style="color: var(--turquoise);">${pointsEarned.toLocaleString()}</span> <span style="color: rgba(254,254,254,0.5);">${program.program_name.split(' ')[0]}</span></div>`;
                }
            });
            
            html += `<div style="margin-top: 4px; color: var(--gold);">≈ ${formatCurrency(totalValue)}</div>`;
            html += '</div>';
            return html;
        }

        // Initialize database
        async function initializeData() {
            try {
                const res = await fetch('/api/travel/initialize', { method: 'POST' });
                const data = await res.json();
                if (res.ok) {
                    showAlert('Database initialized successfully!', 'success');
                    refreshAll();
                } else {
                    showAlert(data.detail || 'Failed to initialize', 'error');
                }
            } catch (e) {
                showAlert('Error: ' + e.message, 'error');
            }
        }

        // Load comparison table (wrapper for compatibility)
        async function loadComparison() {
            return loadComparisonWithStorage();
        }

        // Load scores
        async function loadScores() {
            try {
                const res = await fetch('/api/travel/scores');
                const data = await res.json();

                if (data.length === 0) {
                    document.getElementById('scores-content').innerHTML = `
                        <div class="alert alert-info">No scores to display. Initialize data first.</div>
                    `;
                    return;
                }

                let html = '';
                data.forEach(score => {
                    const rankClass = score.rank <= 3 ? `rank-${score.rank}` : 'rank-other';
                    html += `
                        <div class="score-card">
                            <div class="score-rank ${rankClass}">#${score.rank}</div>
                            <div class="score-info">
                                <h4>${score.option_name}</h4>
                                <div style="color: rgba(254,254,254,0.5); margin-bottom: 1rem">
                                    ${score.operator} · ${score.destination} · ${formatCurrency(score.total_true_cost_usd)}
                                </div>
                                <div class="score-bars">
                                    <div class="score-bar-item">
                                        <span class="score-bar-label">Cost (${Math.round(Number(score.cost_score))})</span>
                                        <div class="score-bar-track">
                                            <div class="score-bar-fill cost" style="width: ${Number(score.cost_score)}%"></div>
                                        </div>
                                    </div>
                                    <div class="score-bar-item">
                                        <span class="score-bar-label">Luxury (${Math.round(Number(score.luxury_score))})</span>
                                        <div class="score-bar-track">
                                            <div class="score-bar-fill luxury" style="width: ${Number(score.luxury_score)}%"></div>
                                        </div>
                                    </div>
                                    <div class="score-bar-item">
                                        <span class="score-bar-label">Access (${Math.round(Number(score.accessibility_score))})</span>
                                        <div class="score-bar-track">
                                            <div class="score-bar-fill access" style="width: ${Number(score.accessibility_score)}%"></div>
                                        </div>
                                    </div>
                                    <div class="score-bar-item">
                                        <span class="score-bar-label">Points (${Math.round(Number(score.points_value_score))})</span>
                                        <div class="score-bar-track">
                                            <div class="score-bar-fill points" style="width: ${Number(score.points_value_score)}%"></div>
                                        </div>
                                    </div>
                                </div>
                            </div>
                            <div class="total-score">
                                <div class="total-score-value">${Number(score.weighted_score).toFixed(1)}</div>
                                <div class="total-score-label">Weighted Score</div>
                                <div style="margin-top: 0.5rem; font-size: 0.85rem; color: var(--gold)">
                                    Value: ${score.value_score ? Number(score.value_score).toFixed(1) : '-'}
                                </div>
                            </div>
                        </div>
                    `;
                });

                document.getElementById('scores-content').innerHTML = html;
            } catch (e) {
                document.getElementById('scores-content').innerHTML = `
                    <div class="alert alert-error">Failed to load scores: ${e.message}</div>
                `;
            }
        }

        // Load options
        async function loadOptions() {
            try {
                const res = await fetch('/api/travel/options');
                const data = await res.json();

                if (data.length === 0) {
                    document.getElementById('options-content').innerHTML = `
                        <div class="alert alert-info">No travel options found. Click "Initialize Data" to load sample data.</div>
                    `;
                    return;
                }

                let html = '<div class="cards-grid">';
                data.forEach(opt => {
                    const amenities = [];
                    if (opt.is_overwater) amenities.push('Overwater');
                    if (opt.is_beachfront) amenities.push('Beachfront');
                    if (opt.has_private_pool) amenities.push('Private Pool');
                    if (opt.has_jacuzzi) amenities.push('Jacuzzi');

                    html += `
                        <div class="card">
                            <div class="card-header">
                                <div>
                                    <div class="card-title">${opt.option_name}</div>
                                    <div class="card-operator">${opt.operator_name}</div>
                                </div>
                                <span class="card-badge ${getDestinationBadge(opt.destination_country)}">${opt.destination_country}</span>
                            </div>
                            <div class="card-details">
                                <div class="detail-item">
                                    <span class="detail-label">Hotel</span>
                                    <span class="detail-value">${opt.accommodation_name || '-'}</span>
                                </div>
                                <div class="detail-item">
                                    <span class="detail-label">Room</span>
                                    <span class="detail-value">${opt.room_type || '-'}</span>
                                </div>
                                <div class="detail-item">
                                    <span class="detail-label">Board</span>
                                    <span class="detail-value">${opt.board_basis || '-'}</span>
                                </div>
                                <div class="detail-item">
                                    <span class="detail-label">Nights</span>
                                    <span class="detail-value">${opt.nights}</span>
                                </div>
                                <div class="detail-item">
                                    <span class="detail-label">Transfer</span>
                                    <span class="detail-value">${opt.transfer_type || '-'} (${opt.distance_from_airport_km || '-'} km)</span>
                                </div>
                                <div class="detail-item">
                                    <span class="detail-label">Stars</span>
                                    <span class="detail-value">${opt.star_rating ? '⭐'.repeat(Math.round(opt.star_rating)) : '-'}</span>
                                </div>
                            </div>
                            ${amenities.length > 0 ? `
                                <div class="amenities">
                                    ${amenities.map(a => `<span class="amenity">${a}</span>`).join('')}
                                </div>
                            ` : ''}
                            <div class="price-section">
                                <div>
                                    <div class="listed-price">Listed: ${formatCurrency(opt.listed_price_usd)}</div>
                                    <div class="per-night">${formatCurrency(opt.cost_per_night)} / night</div>
                                </div>
                                <div class="true-price">${formatCurrency(opt.total_true_cost_usd)}</div>
                            </div>
                        </div>
                    `;
                });
                html += '</div>';

                document.getElementById('options-content').innerHTML = html;
            } catch (e) {
                document.getElementById('options-content').innerHTML = `
                    <div class="alert alert-error">Failed to load options: ${e.message}</div>
                `;
            }
        }

        // Load promotions
        async function loadPromotions() {
            try {
                const res = await fetch('/api/travel/promotions');
                const data = await res.json();

                if (data.length === 0) {
                    document.getElementById('promotions-content').innerHTML = `
                        <div class="alert alert-info">No promotions found.</div>
                    `;
                    return;
                }

                let html = '<div class="cards-grid">';
                data.forEach(promo => {
                    const genuineClass = promo.is_genuine_savings === true ? 'genuine-true' : 
                                        promo.is_genuine_savings === false ? 'genuine-false' : 'verified-false';
                    const genuineText = promo.is_genuine_savings === true ? 'Genuine Savings' :
                                       promo.is_genuine_savings === false ? 'Inflated Original' : 'Unverified';

                    html += `
                        <div class="card promo-card">
                            <div class="promo-badge">
                                🔥 ${promo.promo_type.replace('_', ' ').toUpperCase()}
                            </div>
                            <div class="card-title">${promo.promo_name}</div>
                            <div class="card-operator">${promo.operator} · ${promo.option_name}</div>
                            
                            <div style="margin: 1rem 0; display: flex; gap: 0.5rem; flex-wrap: wrap">
                                <span class="promo-verified ${promo.is_verified ? 'verified-true' : 'verified-false'}">
                                    ${promo.is_verified ? '✓ Verified' : '? Unverified'}
                                </span>
                                <span class="promo-verified ${genuineClass}">
                                    ${genuineText}
                                </span>
                            </div>
                            
                            <div class="card-details">
                                <div class="detail-item">
                                    <span class="detail-label">Original Price</span>
                                    <span class="detail-value">${formatCurrency(promo.original_price_usd)}</span>
                                </div>
                                <div class="detail-item">
                                    <span class="detail-label">Promo Price</span>
                                    <span class="detail-value highlight">${formatCurrency(promo.promo_price_usd)}</span>
                                </div>
                                <div class="detail-item">
                                    <span class="detail-label">Actual Discount</span>
                                    <span class="detail-value">${formatCurrency(promo.actual_discount)}</span>
                                </div>
                                <div class="detail-item">
                                    <span class="detail-label">Historical Low</span>
                                    <span class="detail-value">${formatCurrency(promo.historical_low_price_usd) || '-'}</span>
                                </div>
                            </div>
                            
                            ${promo.vs_historical_low !== null ? `
                                <div style="margin-top: 1rem; padding: 0.75rem; background: rgba(232, 90, 79, 0.1); border-radius: 8px">
                                    <span style="color: ${promo.vs_historical_low > 0 ? 'var(--coral)' : 'var(--turquoise)'}">
                                        ${promo.vs_historical_low > 0 ? '⚠️ ' + formatCurrency(promo.vs_historical_low) + ' above historical low' : 
                                          '✓ At or below historical low'}
                                    </span>
                                </div>
                            ` : ''}
                        </div>
                    `;
                });
                html += '</div>';

                document.getElementById('promotions-content').innerHTML = html;
            } catch (e) {
                document.getElementById('promotions-content').innerHTML = `
                    <div class="alert alert-error">Failed to load promotions: ${e.message}</div>
                `;
            }
        }

        // Load loyalty programs
        async function loadLoyalty() {
            try {
                const res = await fetch('/api/travel/loyalty');
                const data = await res.json();
                
                // Store data globally for points calculation
                loyaltyProgramsData = data;
                
                // Load saved selections from localStorage
                const saved = localStorage.getItem('selectedLoyaltyPrograms');
                if (saved) {
                    selectedLoyaltyPrograms = JSON.parse(saved);
                }

                if (data.length === 0) {
                    document.getElementById('loyalty-content').innerHTML = `
                        <div class="alert alert-info">No loyalty programs found.</div>
                    `;
                    return;
                }

                renderLoyaltyCards();
            } catch (e) {
                document.getElementById('loyalty-content').innerHTML = `
                    <div class="alert alert-error">Failed to load loyalty programs: ${e.message}</div>
                `;
            }
        }
        
        // Render loyalty cards with selection state
        function renderLoyaltyCards() {
            const data = loyaltyProgramsData;
            if (!data || data.length === 0) return;
            
            let html = `
                <div class="alert alert-info" style="margin-bottom: 1.5rem;">
                    <strong>Select your loyalty programs:</strong> Click cards to select/deselect. Selected programs will show estimated points earned in the Comparison Table.
                    <br><span style="color: var(--turquoise);">Currently selected: ${selectedLoyaltyPrograms.length} program(s)</span>
                    <br><small style="color: rgba(254,254,254,0.6); margin-top: 0.5rem; display: block;">
                        ⚠️ <strong>Note:</strong> Points are calculated using the earn rates shown below (e.g., "5x per $" means 5 points per dollar spent). 
                        These are sample values - update them in the database with your actual program earn rates for accurate calculations.
                    </small>
                </div>
            `;
            html += '<div class="loyalty-grid">';
            data.forEach(program => {
                const isSelected = selectedLoyaltyPrograms.includes(program.id);
                const selectedStyle = isSelected 
                    ? 'border: 2px solid var(--turquoise); box-shadow: 0 0 20px rgba(46, 196, 182, 0.3);' 
                    : '';
                const selectedBadge = isSelected 
                    ? '<span style="position: absolute; top: 10px; right: 10px; background: var(--turquoise); color: var(--deep-ocean); padding: 2px 8px; border-radius: 4px; font-size: 0.7rem; font-weight: 600;">✓ SELECTED</span>' 
                    : '';
                    
                html += `
                    <div class="loyalty-card" onclick="toggleLoyaltyProgram(${program.id})" style="cursor: pointer; position: relative; transition: all 0.3s ease; ${selectedStyle}">
                        ${selectedBadge}
                        <div class="card-header">
                            <div class="card-title">${program.program_name}</div>
                            <span class="loyalty-type-badge type-${program.program_type}">${program.program_type.replace('_', ' ')}</span>
                        </div>
                        <div class="card-operator">${program.provider}</div>
                        <div class="points-balance">${Number(program.current_points_balance).toLocaleString()} pts</div>
                        <div class="points-value">≈ ${formatCurrency(program.balance_value_usd)} value</div>
                        
                        <div class="card-details" style="margin-top: 1rem">
                            <div class="detail-item">
                                <span class="detail-label">Point Value</span>
                                <span class="detail-value">$${Number(program.points_value_usd).toFixed(4)}</span>
                            </div>
                            <div class="detail-item">
                                <span class="detail-label">Earn Rate</span>
                                <span class="detail-value">${Number(program.earn_rate_per_dollar)}x per $</span>
                            </div>
                            <div class="detail-item">
                                <span class="detail-label">Redemption</span>
                                <span class="detail-value">${(Number(program.redemption_rate) * 100).toFixed(2)}%</span>
                            </div>
                            <div class="detail-item">
                                <span class="detail-label">Annual Fee</span>
                                <span class="detail-value">${formatCurrency(program.annual_fee_usd)}</span>
                            </div>
                        </div>
                    </div>
                `;
            });
            html += '</div>';

            document.getElementById('loyalty-content').innerHTML = html;
        }

        // Update slider values
        function updateSliders() {
            const cost = parseInt(document.getElementById('weight-cost').value);
            const luxury = parseInt(document.getElementById('weight-luxury').value);
            const access = parseInt(document.getElementById('weight-accessibility').value);
            const points = parseInt(document.getElementById('weight-points').value);
            
            document.getElementById('cost-value').textContent = cost + '%';
            document.getElementById('luxury-value').textContent = luxury + '%';
            document.getElementById('access-value').textContent = access + '%';
            document.getElementById('points-value').textContent = points + '%';
            
            // Update total
            const total = cost + luxury + access + points;
            document.getElementById('total-value').textContent = total + '%';
            
            const statusEl = document.getElementById('total-status');
            if (total === 100) {
                statusEl.innerHTML = '<span style="color: var(--turquoise);">✓ Perfect!</span>';
                document.getElementById('total-value').style.color = 'var(--turquoise)';
            } else if (total < 100) {
                statusEl.innerHTML = `<span style="color: var(--gold);">↑ Need ${100 - total}% more</span>`;
                document.getElementById('total-value').style.color = 'var(--gold)';
            } else {
                statusEl.innerHTML = `<span style="color: var(--coral);">↓ ${total - 100}% over</span>`;
                document.getElementById('total-value').style.color = 'var(--coral)';
            }
        }

        // Save preferences
        async function savePreferences() {
            const weights = {
                weight_cost: parseFloat(document.getElementById('weight-cost').value) / 100,
                weight_luxury: parseFloat(document.getElementById('weight-luxury').value) / 100,
                weight_accessibility: parseFloat(document.getElementById('weight-accessibility').value) / 100,
                weight_points_value: parseFloat(document.getElementById('weight-points').value) / 100
            };

            const total = weights.weight_cost + weights.weight_luxury + weights.weight_accessibility + weights.weight_points_value;
            if (Math.abs(total - 1.0) > 0.01) {
                showAlert(`Weights must sum to 100%. Current sum: ${Math.round(total * 100)}%`, 'error');
                return;
            }

            try {
                const res = await fetch('/api/travel/preferences', {
                    method: 'PUT',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(weights)
                });

                if (res.ok) {
                    showAlert('Preferences saved! Recalculating scores...', 'success');
                    loadScores();
                } else {
                    const data = await res.json();
                    showAlert(data.detail || 'Failed to save preferences', 'error');
                }
            } catch (e) {
                showAlert('Error: ' + e.message, 'error');
            }
        }

        // Refresh all data
        function refreshAll() {
            loadComparisonWithStorage();
            loadScores();
            loadOptions();
            loadPromotions();
            loadLoyalty();
        }

        // Load preferences
        async function loadPreferences() {
            try {
                const res = await fetch('/api/travel/preferences');
                const data = await res.json();
                if (data.weight_cost !== undefined) {
                    document.getElementById('weight-cost').value = Math.round(parseFloat(data.weight_cost) * 100);
                    document.getElementById('weight-luxury').value = Math.round(parseFloat(data.weight_luxury) * 100);
                    document.getElementById('weight-accessibility').value = Math.round(parseFloat(data.weight_accessibility) * 100);
                    document.getElementById('weight-points').value = Math.round(parseFloat(data.weight_points_value) * 100);
                    updateSliders();
                }
            } catch (e) {
                console.log('No preferences loaded:', e);
            }
        }

        // =====================
        // CHAT FUNCTIONALITY
        // =====================
        
        let currentFilters = {};
        let allComparisonData = [];
        
        // Toggle chat panel
        function toggleChat() {
            const panel = document.getElementById('chat-panel');
            panel.classList.toggle('minimized');
        }
        
        // Handle keypress in chat input
        function handleChatKeypress(event) {
            if (event.key === 'Enter') {
                sendChatMessage();
            }
        }
        
        // Send suggestion as message
        function sendSuggestion(text) {
            document.getElementById('chat-input').value = text;
            sendChatMessage();
        }
        
        // Add message to chat
        function addChatMessage(text, type = 'assistant') {
            const messages = document.getElementById('chat-messages');
            const msg = document.createElement('div');
            msg.className = `chat-message ${type}`;
            msg.textContent = text;
            messages.appendChild(msg);
            messages.scrollTop = messages.scrollHeight;
        }
        
        // Update active filters display
        function updateFiltersDisplay() {
            const container = document.getElementById('active-filters');
            if (Object.keys(currentFilters).length === 0) {
                container.style.display = 'none';
                return;
            }
            
            container.style.display = 'flex';
            let html = '<span style="color: rgba(254,254,254,0.5); font-size: 0.75rem;">Active filters:</span>';
            
            for (const [key, value] of Object.entries(currentFilters)) {
                html += `<span class="filter-tag">${key}: ${value} <span class="remove" onclick="removeFilter('${key}')">×</span></span>`;
            }
            
            container.innerHTML = html;
        }
        
        // Remove a filter
        function removeFilter(key) {
            delete currentFilters[key];
            updateFiltersDisplay();
            // Reload with remaining filters or show all
            if (Object.keys(currentFilters).length === 0) {
                loadComparison();
            } else {
                applyFilters();
            }
            addChatMessage(`Removed ${key} filter.`, 'system');
        }
        
        // Apply current filters to data
        function applyFilters() {
            let filtered = [...allComparisonData];
            
            if (currentFilters.destination) {
                filtered = filtered.filter(o => o.destination === currentFilters.destination);
            }
            if (currentFilters.max_price) {
                filtered = filtered.filter(o => Number(o.true_total) < currentFilters.max_price);
            }
            if (currentFilters.min_price) {
                filtered = filtered.filter(o => Number(o.true_total) > currentFilters.min_price);
            }
            if (currentFilters.amenity) {
                filtered = filtered.filter(o => 
                    (o.amenities || '').toLowerCase().includes(currentFilters.amenity.toLowerCase()) ||
                    (o.location_type || '').toLowerCase().includes(currentFilters.amenity.toLowerCase())
                );
            }
            
            renderComparisonTable(filtered);
        }
        
        // Render comparison table with data
        function renderComparisonTable(data) {
            if (!data || data.length === 0) {
                document.getElementById('comparison-content').innerHTML = `
                    <div class="alert alert-info">No options match your criteria. Try different filters or <a href="#" onclick="sendSuggestion('Show all'); return false;" style="color: var(--turquoise);">show all options</a>.</div>
                `;
                return;
            }

            let html = `
                <div style="margin-bottom: 1rem; padding: 1rem; background: rgba(46, 196, 182, 0.1); border-radius: 8px; font-size: 0.9rem;">
                    <strong>True Total</strong> = Listed Price + Transfer + Food + Other Hidden Fees - Promo Discount
                    <br><small style="color: rgba(254,254,254,0.6);">Showing ${data.length} option(s). All prices normalized for apples-to-apples comparison.</small>
                </div>
                <div class="comparison-table-wrapper">
                    <table class="comparison-table">
                        <thead>
                            <tr>
                                <th>Option</th>
                                <th>Destination</th>
                                <th>Hotel</th>
                                <th>Room</th>
                                <th>Board</th>
                                <th>Nights</th>
                                <th>Listed</th>
                                <th>Promo Discount</th>
                                <th>Transfer</th>
                                <th>Food</th>
                                <th>Other</th>
                                <th>True Total</th>
                                <th>Per Night</th>
                                <th>Points Earned</th>
                            </tr>
                        </thead>
                        <tbody>
            `;

            data.forEach(opt => {
                // Calculate true total WITH promo discount applied
                let finalTotal = Number(opt.true_total);
                let promoHtml = '-';
                let priceDisplay = '';
                
                if (opt.promo_name && opt.promo_discount) {
                    const discount = Number(opt.promo_discount);
                    finalTotal = finalTotal - discount;
                    
                    const genuineClass = opt.is_genuine_savings ? 'highlight' : 'warning';
                    const genuineIcon = opt.is_genuine_savings ? '✓' : '⚠️';
                    promoHtml = `
                        <div style="font-size: 0.85rem;">
                            <span class="${genuineClass}">${genuineIcon} -${formatCurrency(discount)}</span>
                            <br><small style="color: rgba(254,254,254,0.5)">${Number(opt.promo_discount_pct || 0).toFixed(0)}% off</small>
                            <br><small style="color: var(--gold)">${opt.promo_name}</small>
                        </div>
                    `;
                    priceDisplay = `
                        <div>
                            <span style="text-decoration: line-through; color: rgba(254,254,254,0.4);">${formatCurrency(opt.true_total)}</span>
                            <br><strong class="highlight">${formatCurrency(finalTotal)}</strong>
                        </div>
                    `;
                } else {
                    priceDisplay = `<strong>${formatCurrency(finalTotal)}</strong>`;
                }
                
                const perNight = Math.round(finalTotal / opt.nights);
                const pointsHtml = calculatePointsEarned(opt.id, finalTotal);
                
                html += `
                    <tr>
                        <td>
                            <strong>${opt.option_name}</strong>
                            <br><small style="color: rgba(254,254,254,0.5)">${opt.operator}</small>
                        </td>
                        <td><span class="card-badge ${getDestinationBadge(opt.destination)}">${opt.destination}</span></td>
                        <td>${opt.hotel || '-'}</td>
                        <td>${opt.room_type || '-'}</td>
                        <td>${opt.board_basis || '-'}</td>
                        <td>${opt.nights}</td>
                        <td>${formatCurrency(opt.listed_price)}</td>
                        <td>${promoHtml}</td>
                        <td class="${Number(opt.transfer_cost) > 0 ? 'warning' : ''}">${formatCurrency(opt.transfer_cost)}</td>
                        <td class="${Number(opt.food_cost) > 0 ? 'warning' : ''}">${formatCurrency(opt.food_cost)}</td>
                        <td>${formatCurrency(opt.other_fees)}</td>
                        <td class="highlight">${priceDisplay}</td>
                        <td>${formatCurrency(perNight)}</td>
                        <td>${pointsHtml}</td>
                    </tr>
                `;
            });

            html += `</tbody></table></div>`;
            document.getElementById('comparison-content').innerHTML = html;
        }
        
        // Send chat message
        async function sendChatMessage() {
            const input = document.getElementById('chat-input');
            const message = input.value.trim();
            if (!message) return;
            
            // Add user message
            addChatMessage(message, 'user');
            input.value = '';
            
            try {
                const res = await fetch('/api/travel/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message })
                });
                
                const result = await res.json();
                
                if (res.ok) {
                    // Add assistant response
                    addChatMessage(result.response, 'assistant');
                    
                    // Handle action
                    if (result.action === 'filter' || result.action === 'sort') {
                        if (result.filters) {
                            currentFilters = { ...currentFilters, ...result.filters };
                        }
                        updateFiltersDisplay();
                        if (result.data) {
                            renderComparisonTable(result.data);
                        }
                        // Switch to comparison tab
                        document.querySelector('[data-tab="comparison"]').click();
                    } else if (result.action === 'reset') {
                        currentFilters = {};
                        updateFiltersDisplay();
                        loadComparison();
                        document.querySelector('[data-tab="comparison"]').click();
                    } else if (result.action === 'add_form') {
                        // Could show an add form modal here
                        showAlert('Add new listing feature coming soon!', 'info');
                    }
                } else {
                    addChatMessage('Sorry, I encountered an error. Please try again.', 'assistant');
                }
            } catch (e) {
                addChatMessage(`Error: ${e.message}`, 'assistant');
            }
        }
        
        // Modified loadComparison to store data
        async function loadComparisonWithStorage() {
            try {
                const res = await fetch('/api/travel/comparison');
                const data = await res.json();
                allComparisonData = data; // Store for filtering
                
                if (data.length === 0) {
                    document.getElementById('comparison-content').innerHTML = `
                        <div class="alert alert-info">No travel options found. Click "Initialize Data" to load sample data.</div>
                    `;
                    return;
                }

                renderComparisonTable(data);
            } catch (e) {
                document.getElementById('comparison-content').innerHTML = `
                    <div class="alert alert-error">Failed to load comparison: ${e.message}</div>
                `;
            }
        }

        // Initialize on page load
        document.addEventListener('DOMContentLoaded', () => {
            refreshAll();
            loadPreferences();
        });
    </script>
</body>
</html>
"""


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

