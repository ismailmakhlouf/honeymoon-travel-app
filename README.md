# Honeymoon Travel Planner

A sophisticated travel planning application built with FastAPI and Databricks Lakehouse architecture. Compare multi-destination honeymoon options across Maldives, Thailand, and Seychelles with true cost analysis, bundle deconstruction, and personalized weighted scoring.

## Technologies Used

- **FastAPI**: High-performance async web framework for the REST API
- **Uvicorn**: ASGI server for running the FastAPI application
- **Python-dotenv**: Environment variable management
- **Databricks SDK**: Integration with Databricks Lakebase for data storage
- **PostgreSQL (via psycopg2)**: Database backend through Databricks Lakebase
- **Pydantic**: Data validation and serialization
- **Vanilla JavaScript**: Modern, responsive frontend with no framework dependencies

## Features

### Price Normalization & True Cost Analysis
- Compare flight prices across different websites (Agoda, Booking, Luxury Escapes, etc.)
- Calculate **true total cost** by including hidden fees:
  - Transfer costs (speedboat vs seaplane)
  - Food/beverage costs at resorts
  - Excursion costs
  - Other mandatory fees

### Bundle Deconstruction
- Separate actual value of bundled flights and hotels
- Calculate real savings vs. marketing claims
- Track individual component values for accurate comparison

### Promotion Analysis
- Verify authenticity of "Black Friday" and time-sensitive promotions
- Compare against historical low prices
- Flag potentially inflated original prices
- Track verified vs. unverified deals

### Operator Comparison
- Systematically compare offers from different travel operators
- Track operator reliability scores
- Centralized view across all booking platforms

### Inclusion Standardization
- Normalize board basis options (Breakfast Only, Half Board, Full Board, All-Inclusive)
- Account for food costs when comparing different meal plans
- Standardize room type comparisons

### Metadata Integration
- **Maldives-specific**: Distance from Malé, transfer type (speedboat/seaplane), transfer costs
- **Room amenities**: Overwater villas, beachfront, private pool, jacuzzi
- Scraped metadata support for free-form text descriptions

### Weighted Scoring System
- Customizable priority weights:
  - **Cost Priority**: Emphasize budget-friendly options
  - **Luxury Priority**: Prioritize amenities and star ratings
  - **Accessibility Priority**: Favor shorter/easier transfers
  - **Points Value Priority**: Optimize for loyalty program value
- Real-time score recalculation

### Loyalty Program Optimization
- Track multiple loyalty programs (credit cards, airlines, hotels)
- Calculate point balances and USD values
- Factor in earn rates and redemption rates
- Account for annual fees

## Getting Started

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set up environment variables:
   - Copy `example.env` to `.env`
   - Fill in your Databricks credentials:
     - `DATABRICKS_HOST`
     - `DATABRICKS_CLIENT_ID`
     - `DATABRICKS_CLIENT_SECRET`
     - `LAKEBASE_INSTANCE_NAME`
     - `LAKEBASE_DB_NAME`
     - `MY_EMAIL` (your email for schema derivation)

3. Run the application:
   ```bash
   python app.py
   ```

4. Open your browser to `http://localhost:8000`

5. Click **"Initialize Data"** to set up the database schema and load sample data

## API Endpoints

### Travel Options
- `GET /api/travel/options` - Get all travel options with full details
- `POST /api/travel/options` - Create a new travel option
- `GET /api/travel/comparison` - Get normalized apples-to-apples comparison table
- `GET /api/travel/scores` - Get weighted scores for all options

### Destinations & Operators
- `GET /api/travel/destinations` - Get all available destinations
- `GET /api/travel/operators` - Get all travel operators

### Promotions
- `GET /api/travel/promotions` - Get all promotions with verification status

### Loyalty Programs
- `GET /api/travel/loyalty` - Get all loyalty programs
- `POST /api/travel/loyalty` - Add a new loyalty program

### User Preferences
- `GET /api/travel/preferences` - Get user scoring preferences
- `PUT /api/travel/preferences` - Update priority weights

### System
- `GET /health` - Health check endpoint
- `POST /api/travel/initialize` - Initialize database and seed sample data

## Database Architecture

### Schema Derivation
The app automatically creates user-specific database schemas based on email addresses:
- Email: `john.doe@company.com` → Schema: `john_doe`

### Tables
- `operators` - Travel booking platforms
- `destinations` - Honeymoon destinations
- `accommodations` - Hotels/resorts with amenities
- `flights` - Flight options
- `travel_options` - Main comparison data
- `promotions` - Deals and discounts
- `loyalty_programs` - User's reward programs
- `user_preferences` - Scoring weights
- `option_scores` - Calculated scores

### Connection Management
- **Singleton Pattern**: Efficient connection with automatic token refresh
- **OAuth Integration**: Seamless Databricks authentication
- **Auto-refresh**: Connection renewal every 59 minutes

## Sample Data

The application comes with sample data including:
- **7 travel operators**: Agoda, Booking.com, Luxury Escapes, Expedia, Hotels.com, Direct Hotel, Direct Airline
- **6 destinations**: Malé, Baa Atoll (Maldives), Phuket, Krabi (Thailand), Mahé, Praslin (Seychelles)
- **7 luxury accommodations**: Soneva Fushi, Gili Lankanfushi, Anantara Kihavah, Amanpuri, Trisara, Four Seasons, Raffles
- **Sample promotions**: Black Friday, Early Bird, Flash Sales
- **5 loyalty programs**: Amex Platinum, Chase Sapphire, Marriott Bonvoy, Emirates Skywards, Singapore KrisFlyer

## Security Note

⚠️ **SECURITY WARNING**: This demo uses f-string SQL queries for simplicity. In production, always use parameterized queries to prevent SQL injection attacks.
