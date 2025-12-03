"""
Travel Planner Service - Business logic for honeymoon travel planning.

Handles travel options, price comparison, scoring, and loyalty program optimization.
"""

from typing import Any, Dict, List, Optional
from services.lakebase import Lakebase


class TravelPlanner:
    """Service for honeymoon travel planning operations."""

    @staticmethod
    def get_schema() -> str:
        """Get the current user's schema name."""
        return Lakebase.get_schema_name()

    @classmethod
    def initialize_schema(cls) -> None:
        """Initialize all required database tables for travel planning."""
        schema = cls.get_schema()

        # Create schema if not exists
        Lakebase.query(f"CREATE SCHEMA IF NOT EXISTS {schema}")

        # Operators table (Agoda, Booking, Luxury Escapes, etc.)
        Lakebase.query(f"""
            CREATE TABLE IF NOT EXISTS {schema}.operators (
                id SERIAL PRIMARY KEY,
                name TEXT NOT NULL UNIQUE,
                website_url TEXT,
                reliability_score DECIMAL(3,2) DEFAULT 0.0,
                notes TEXT,
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW()
            )
        """)

        # Destinations table
        Lakebase.query(f"""
            CREATE TABLE IF NOT EXISTS {schema}.destinations (
                id SERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                country TEXT NOT NULL,
                region TEXT,
                description TEXT,
                avg_temp_celsius DECIMAL(4,1),
                best_months TEXT,
                currency TEXT,
                timezone TEXT,
                notes TEXT,
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW(),
                UNIQUE(name, country)
            )
        """)

        # Accommodations table (hotels, resorts)
        Lakebase.query(f"""
            CREATE TABLE IF NOT EXISTS {schema}.accommodations (
                id SERIAL PRIMARY KEY,
                destination_id INTEGER REFERENCES {schema}.destinations(id),
                name TEXT NOT NULL,
                star_rating DECIMAL(2,1),
                room_type TEXT,
                board_basis TEXT,
                amenities TEXT[],
                is_overwater BOOLEAN DEFAULT FALSE,
                is_beachfront BOOLEAN DEFAULT FALSE,
                has_private_pool BOOLEAN DEFAULT FALSE,
                has_jacuzzi BOOLEAN DEFAULT FALSE,
                distance_from_airport_km DECIMAL(6,2),
                transfer_type TEXT,
                transfer_cost_usd DECIMAL(10,2) DEFAULT 0,
                transfer_time_minutes INTEGER,
                avg_food_cost_per_day_usd DECIMAL(10,2),
                avg_excursion_cost_usd DECIMAL(10,2),
                description TEXT,
                scraped_metadata JSONB,
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW()
            )
        """)

        # Flights table
        Lakebase.query(f"""
            CREATE TABLE IF NOT EXISTS {schema}.flights (
                id SERIAL PRIMARY KEY,
                operator_id INTEGER REFERENCES {schema}.operators(id),
                origin TEXT NOT NULL,
                destination TEXT NOT NULL,
                airline TEXT,
                flight_class TEXT DEFAULT 'economy',
                departure_datetime TIMESTAMP,
                arrival_datetime TIMESTAMP,
                duration_minutes INTEGER,
                stops INTEGER DEFAULT 0,
                base_price_usd DECIMAL(10,2),
                taxes_usd DECIMAL(10,2) DEFAULT 0,
                baggage_included BOOLEAN DEFAULT TRUE,
                baggage_weight_kg INTEGER,
                is_refundable BOOLEAN DEFAULT FALSE,
                booking_url TEXT,
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW()
            )
        """)

        # Travel options table (main comparison table)
        Lakebase.query(f"""
            CREATE TABLE IF NOT EXISTS {schema}.travel_options (
                id SERIAL PRIMARY KEY,
                operator_id INTEGER REFERENCES {schema}.operators(id),
                destination_id INTEGER REFERENCES {schema}.destinations(id),
                accommodation_id INTEGER REFERENCES {schema}.accommodations(id),
                outbound_flight_id INTEGER REFERENCES {schema}.flights(id),
                return_flight_id INTEGER REFERENCES {schema}.flights(id),
                option_name TEXT NOT NULL,
                is_bundle BOOLEAN DEFAULT FALSE,
                bundle_description TEXT,
                listed_price_usd DECIMAL(10,2) NOT NULL,
                actual_flight_value_usd DECIMAL(10,2),
                actual_hotel_value_usd DECIMAL(10,2),
                calculated_savings_usd DECIMAL(10,2),
                nights INTEGER NOT NULL,
                check_in_date DATE,
                check_out_date DATE,
                board_basis TEXT,
                room_type TEXT,
                includes_transfers BOOLEAN DEFAULT FALSE,
                transfer_cost_usd DECIMAL(10,2) DEFAULT 0,
                includes_breakfast BOOLEAN DEFAULT FALSE,
                includes_half_board BOOLEAN DEFAULT FALSE,
                includes_full_board BOOLEAN DEFAULT FALSE,
                includes_all_inclusive BOOLEAN DEFAULT FALSE,
                estimated_food_cost_usd DECIMAL(10,2) DEFAULT 0,
                estimated_excursion_cost_usd DECIMAL(10,2) DEFAULT 0,
                other_hidden_fees_usd DECIMAL(10,2) DEFAULT 0,
                hidden_fees_description TEXT,
                total_true_cost_usd DECIMAL(10,2),
                booking_url TEXT,
                source_description TEXT,
                scraped_metadata JSONB,
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW()
            )
        """)

        # Promotions table
        Lakebase.query(f"""
            CREATE TABLE IF NOT EXISTS {schema}.promotions (
                id SERIAL PRIMARY KEY,
                travel_option_id INTEGER REFERENCES {schema}.travel_options(id),
                operator_id INTEGER REFERENCES {schema}.operators(id),
                promo_name TEXT NOT NULL,
                promo_type TEXT,
                discount_percentage DECIMAL(5,2),
                discount_amount_usd DECIMAL(10,2),
                original_price_usd DECIMAL(10,2),
                promo_price_usd DECIMAL(10,2),
                start_date DATE,
                end_date DATE,
                is_verified BOOLEAN DEFAULT FALSE,
                is_genuine_savings BOOLEAN,
                historical_low_price_usd DECIMAL(10,2),
                notes TEXT,
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW()
            )
        """)

        # Loyalty programs table
        Lakebase.query(f"""
            CREATE TABLE IF NOT EXISTS {schema}.loyalty_programs (
                id SERIAL PRIMARY KEY,
                program_name TEXT NOT NULL,
                program_type TEXT,
                provider TEXT,
                current_points_balance INTEGER DEFAULT 0,
                points_value_usd DECIMAL(6,4),
                earn_rate_per_dollar DECIMAL(6,4),
                redemption_rate DECIMAL(6,4),
                annual_fee_usd DECIMAL(10,2) DEFAULT 0,
                notes TEXT,
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW()
            )
        """)

        # User preferences for weighted scoring
        Lakebase.query(f"""
            CREATE TABLE IF NOT EXISTS {schema}.user_preferences (
                id SERIAL PRIMARY KEY,
                preference_name TEXT NOT NULL UNIQUE,
                weight_cost DECIMAL(3,2) DEFAULT 0.25,
                weight_luxury DECIMAL(3,2) DEFAULT 0.25,
                weight_accessibility DECIMAL(3,2) DEFAULT 0.25,
                weight_points_value DECIMAL(3,2) DEFAULT 0.25,
                budget_min_usd DECIMAL(10,2),
                budget_max_usd DECIMAL(10,2),
                preferred_board_basis TEXT,
                must_have_amenities TEXT[],
                nice_to_have_amenities TEXT[],
                max_transfer_time_minutes INTEGER,
                notes TEXT,
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW()
            )
        """)

        # Option scores table (calculated scores for each option)
        Lakebase.query(f"""
            CREATE TABLE IF NOT EXISTS {schema}.option_scores (
                id SERIAL PRIMARY KEY,
                travel_option_id INTEGER REFERENCES {schema}.travel_options(id),
                preference_id INTEGER REFERENCES {schema}.user_preferences(id),
                cost_score DECIMAL(5,2),
                luxury_score DECIMAL(5,2),
                accessibility_score DECIMAL(5,2),
                points_value_score DECIMAL(5,2),
                weighted_total_score DECIMAL(5,2),
                value_for_money_score DECIMAL(5,2),
                rank INTEGER,
                calculation_notes TEXT,
                calculated_at TIMESTAMP DEFAULT NOW()
            )
        """)

    @classmethod
    def seed_sample_data(cls) -> None:
        """Seed the database with sample travel data for demonstration."""
        schema = cls.get_schema()

        # Insert sample operators
        operators = [
            ("Agoda", "https://www.agoda.com", 0.85),
            ("Booking.com", "https://www.booking.com", 0.90),
            ("Luxury Escapes", "https://www.luxuryescapes.com", 0.88),
            ("Expedia", "https://www.expedia.com", 0.87),
            ("Hotels.com", "https://www.hotels.com", 0.84),
            ("Direct Hotel", None, 0.95),
            ("Direct Airline", None, 0.92),
        ]
        for name, url, score in operators:
            try:
                Lakebase.query(f"""
                    INSERT INTO {schema}.operators (name, website_url, reliability_score)
                    VALUES ('{name}', {f"'{url}'" if url else 'NULL'}, {score})
                    ON CONFLICT (name) DO NOTHING
                    RETURNING *
                """)
            except Exception:
                pass

        # Insert sample destinations
        destinations = [
            ("Malé", "Maldives", "North Malé Atoll", "Capital and main gateway to Maldives resorts", 30.0, "Nov-Apr", "MVR", "UTC+5"),
            ("Baa Atoll", "Maldives", "Baa Atoll", "UNESCO Biosphere Reserve, famous for manta rays", 29.5, "Nov-Apr", "MVR", "UTC+5"),
            ("Phuket", "Thailand", "Southern Thailand", "Popular beach destination with vibrant nightlife", 28.0, "Nov-Apr", "THB", "UTC+7"),
            ("Krabi", "Thailand", "Southern Thailand", "Stunning limestone cliffs and pristine beaches", 28.5, "Nov-Apr", "THB", "UTC+7"),
            ("Mahé", "Seychelles", "Inner Islands", "Largest island with capital Victoria", 27.0, "Apr-May, Oct-Nov", "SCR", "UTC+4"),
            ("Praslin", "Seychelles", "Inner Islands", "Home to Vallée de Mai UNESCO site", 27.5, "Apr-May, Oct-Nov", "SCR", "UTC+4"),
        ]
        for name, country, region, desc, temp, months, currency, tz in destinations:
            try:
                Lakebase.query(f"""
                    INSERT INTO {schema}.destinations (name, country, region, description, avg_temp_celsius, best_months, currency, timezone)
                    VALUES ('{name}', '{country}', '{region}', '{desc}', {temp}, '{months}', '{currency}', '{tz}')
                    ON CONFLICT (name, country) DO NOTHING
                    RETURNING *
                """)
            except Exception:
                pass

        # Insert sample accommodations
        accommodations = [
            (1, "Soneva Fushi", 5.0, "Water Villa", "Half Board", True, False, True, True, 124, "seaplane", 650, 40, 150, 200),
            (1, "Gili Lankanfushi", 5.0, "Overwater Villa", "Breakfast Only", True, False, True, False, 20, "speedboat", 250, 25, 200, 180),
            (2, "Anantara Kihavah", 5.0, "Beach Pool Villa", "Full Board", False, True, True, True, 143, "seaplane", 680, 45, 100, 220),
            (3, "Amanpuri", 5.0, "Ocean Pavilion", "Breakfast Only", False, True, True, True, 25, "car", 50, 30, 180, 150),
            (3, "Trisara", 5.0, "Ocean View Pool Villa", "Half Board", False, True, True, True, 20, "car", 40, 25, 120, 140),
            (5, "Four Seasons Seychelles", 5.0, "Hilltop Ocean View Villa", "Breakfast Only", False, False, True, False, 30, "car", 60, 40, 160, 180),
            (6, "Raffles Praslin", 5.0, "Garden Pool Villa", "Half Board", False, True, True, True, 15, "ferry", 80, 60, 100, 120),
        ]
        for dest_id, name, rating, room, board, overwater, beach, pool, jacuzzi, dist, transfer, cost, time_min, food, excursion in accommodations:
            amenities = []
            if pool:
                amenities.append("private_pool")
            if jacuzzi:
                amenities.append("jacuzzi")
            if overwater:
                amenities.append("overwater")
            if beach:
                amenities.append("beachfront")
            amenities_str = "ARRAY[" + ",".join([f"'{a}'" for a in amenities]) + "]" if amenities else "ARRAY[]::TEXT[]"
            try:
                Lakebase.query(f"""
                    INSERT INTO {schema}.accommodations 
                    (destination_id, name, star_rating, room_type, board_basis, amenities,
                     is_overwater, is_beachfront, has_private_pool, has_jacuzzi,
                     distance_from_airport_km, transfer_type, transfer_cost_usd, transfer_time_minutes,
                     avg_food_cost_per_day_usd, avg_excursion_cost_usd)
                    VALUES ({dest_id}, '{name}', {rating}, '{room}', '{board}', {amenities_str},
                            {str(overwater).upper()}, {str(beach).upper()}, {str(pool).upper()}, {str(jacuzzi).upper()},
                            {dist}, '{transfer}', {cost}, {time_min}, {food}, {excursion})
                    RETURNING *
                """)
            except Exception:
                pass

        # Insert sample travel options
        travel_options = [
            (1, 1, 1, "Soneva Fushi 7-Night Package", True, 12500, 2000, 9500, 1000, 7, "Half Board", True, 650, True, True, False, False, 0, 400, 0),
            (2, 1, 2, "Gili Lankanfushi Luxury Escape", True, 9800, 1800, 7200, 800, 7, "Breakfast Only", True, 250, True, False, False, False, 700, 500, 100),
            (3, 2, 3, "Anantara Kihavah Special", True, 14200, 2200, 10500, 1500, 7, "Full Board", True, 680, True, False, True, False, 0, 300, 0),
            (1, 3, 4, "Amanpuri Thailand Retreat", False, 8500, 1500, 6500, 500, 5, "Breakfast Only", True, 50, True, False, False, False, 600, 400, 50),
            (4, 3, 5, "Trisara Phuket Package", True, 7200, 1400, 5300, 500, 5, "Half Board", True, 40, True, True, False, False, 200, 350, 0),
            (2, 5, 6, "Four Seasons Seychelles", False, 11000, 2000, 8200, 800, 6, "Breakfast Only", True, 60, True, False, False, False, 650, 500, 100),
            (3, 6, 7, "Raffles Praslin Paradise", True, 8900, 1600, 6500, 800, 6, "Half Board", True, 80, True, True, False, False, 200, 400, 50),
        ]
        for op_id, dest_id, acc_id, name, bundle, price, flight, hotel, savings, nights, board, transfers, transfer_cost, breakfast, half, full, ai, food, excursion, hidden in travel_options:
            total_cost = price + (0 if transfers else transfer_cost) + food + excursion + hidden
            try:
                Lakebase.query(f"""
                    INSERT INTO {schema}.travel_options 
                    (operator_id, destination_id, accommodation_id, option_name, is_bundle,
                     listed_price_usd, actual_flight_value_usd, actual_hotel_value_usd, calculated_savings_usd,
                     nights, board_basis, includes_transfers, transfer_cost_usd,
                     includes_breakfast, includes_half_board, includes_full_board, includes_all_inclusive,
                     estimated_food_cost_usd, estimated_excursion_cost_usd, other_hidden_fees_usd,
                     total_true_cost_usd)
                    VALUES ({op_id}, {dest_id}, {acc_id}, '{name}', {str(bundle).upper()},
                            {price}, {flight}, {hotel}, {savings},
                            {nights}, '{board}', {str(transfers).upper()}, {transfer_cost},
                            {str(breakfast).upper()}, {str(half).upper()}, {str(full).upper()}, {str(ai).upper()},
                            {food}, {excursion}, {hidden}, {total_cost})
                    RETURNING *
                """)
            except Exception:
                pass

        # Insert sample promotions
        promotions = [
            (1, 1, "Black Friday Sale", "seasonal", 15.0, None, 14700, 12500, True, True, 13200),
            (2, 2, "Early Bird 2025", "early_bird", 10.0, None, 10888, 9800, True, True, 10500),
            (3, 3, "Luxury Escapes Flash", "flash_sale", None, 1500, 15700, 14200, True, False, 14000),
            (5, 4, "Summer Special", "seasonal", 12.0, None, 8180, 7200, False, None, None),
        ]
        for opt_id, op_id, name, ptype, pct, amt, orig, promo, verified, genuine, hist in promotions:
            try:
                Lakebase.query(f"""
                    INSERT INTO {schema}.promotions 
                    (travel_option_id, operator_id, promo_name, promo_type, 
                     discount_percentage, discount_amount_usd, original_price_usd, promo_price_usd,
                     is_verified, is_genuine_savings, historical_low_price_usd)
                    VALUES ({opt_id}, {op_id}, '{name}', '{ptype}',
                            {pct if pct else 'NULL'}, {amt if amt else 'NULL'}, {orig}, {promo},
                            {str(verified).upper()}, {str(genuine).upper() if genuine is not None else 'NULL'}, 
                            {hist if hist else 'NULL'})
                    RETURNING *
                """)
            except Exception:
                pass

        # Insert sample loyalty programs
        loyalty_programs = [
            ("Amex Platinum", "credit_card", "American Express", 150000, 0.02, 5.0, 0.015, 695),
            ("Chase Sapphire", "credit_card", "Chase", 80000, 0.0175, 3.0, 0.0125, 550),
            ("Marriott Bonvoy", "hotel", "Marriott", 250000, 0.008, 17.0, 0.007, 0),
            ("Emirates Skywards", "airline", "Emirates", 45000, 0.015, 1.5, 0.012, 0),
            ("Singapore KrisFlyer", "airline", "Singapore Airlines", 62000, 0.018, 1.2, 0.014, 0),
        ]
        for name, ptype, provider, balance, value, earn, redeem, fee in loyalty_programs:
            try:
                Lakebase.query(f"""
                    INSERT INTO {schema}.loyalty_programs 
                    (program_name, program_type, provider, current_points_balance,
                     points_value_usd, earn_rate_per_dollar, redemption_rate, annual_fee_usd)
                    VALUES ('{name}', '{ptype}', '{provider}', {balance},
                            {value}, {earn}, {redeem}, {fee})
                    RETURNING *
                """)
            except Exception:
                pass

        # Insert default user preferences
        try:
            Lakebase.query(f"""
                INSERT INTO {schema}.user_preferences 
                (preference_name, weight_cost, weight_luxury, weight_accessibility, weight_points_value,
                 budget_min_usd, budget_max_usd)
                VALUES ('default', 0.30, 0.25, 0.20, 0.25, 5000, 20000)
                ON CONFLICT (preference_name) DO NOTHING
                RETURNING *
            """)
        except Exception:
            pass

    @classmethod
    def get_all_travel_options(cls) -> List[Dict[str, Any]]:
        """Get all travel options with full details for comparison."""
        schema = cls.get_schema()
        rows = Lakebase.query(f"""
            SELECT 
                t.id,
                t.option_name,
                o.name as operator_name,
                d.name as destination_name,
                d.country as destination_country,
                a.name as accommodation_name,
                a.star_rating,
                a.room_type,
                a.is_overwater,
                a.is_beachfront,
                a.has_private_pool,
                a.has_jacuzzi,
                a.transfer_type,
                a.distance_from_airport_km,
                t.is_bundle,
                t.listed_price_usd,
                t.actual_flight_value_usd,
                t.actual_hotel_value_usd,
                t.calculated_savings_usd,
                t.nights,
                t.board_basis,
                t.includes_transfers,
                t.transfer_cost_usd,
                t.includes_breakfast,
                t.includes_half_board,
                t.includes_full_board,
                t.includes_all_inclusive,
                t.estimated_food_cost_usd,
                t.estimated_excursion_cost_usd,
                t.other_hidden_fees_usd,
                t.total_true_cost_usd,
                ROUND(t.total_true_cost_usd / t.nights, 2) as cost_per_night
            FROM {schema}.travel_options t
            LEFT JOIN {schema}.operators o ON t.operator_id = o.id
            LEFT JOIN {schema}.destinations d ON t.destination_id = d.id
            LEFT JOIN {schema}.accommodations a ON t.accommodation_id = a.id
            ORDER BY t.total_true_cost_usd ASC
        """)
        
        columns = [
            "id", "option_name", "operator_name", "destination_name", "destination_country",
            "accommodation_name", "star_rating", "room_type", "is_overwater", "is_beachfront",
            "has_private_pool", "has_jacuzzi", "transfer_type", "distance_from_airport_km",
            "is_bundle", "listed_price_usd", "actual_flight_value_usd", "actual_hotel_value_usd",
            "calculated_savings_usd", "nights", "board_basis", "includes_transfers",
            "transfer_cost_usd", "includes_breakfast", "includes_half_board", "includes_full_board",
            "includes_all_inclusive", "estimated_food_cost_usd", "estimated_excursion_cost_usd",
            "other_hidden_fees_usd", "total_true_cost_usd", "cost_per_night"
        ]
        
        return [dict(zip(columns, row)) for row in rows]

    @classmethod
    def get_comparison_table(cls) -> List[Dict[str, Any]]:
        """Get normalized comparison table with true costs and promotion discounts."""
        schema = cls.get_schema()
        rows = Lakebase.query(f"""
            SELECT 
                t.id,
                t.option_name,
                o.name as operator,
                o.website_url as operator_url,
                d.country as destination,
                a.name as hotel,
                a.star_rating as stars,
                t.room_type,
                t.board_basis,
                t.nights,
                t.listed_price_usd as listed_price,
                t.transfer_cost_usd as transfer_cost,
                t.estimated_food_cost_usd as food_cost,
                t.estimated_excursion_cost_usd as excursion_cost,
                t.other_hidden_fees_usd as other_fees,
                t.total_true_cost_usd as true_total,
                ROUND(t.total_true_cost_usd / t.nights, 2) as per_night,
                CASE 
                    WHEN a.is_overwater THEN 'Overwater'
                    WHEN a.is_beachfront THEN 'Beachfront'
                    ELSE 'Garden/Hillside'
                END as location_type,
                ARRAY_TO_STRING(ARRAY_REMOVE(ARRAY[
                    CASE WHEN a.has_private_pool THEN 'Pool' END,
                    CASE WHEN a.has_jacuzzi THEN 'Jacuzzi' END,
                    CASE WHEN a.is_overwater THEN 'Overwater' END,
                    CASE WHEN a.is_beachfront THEN 'Beachfront' END
                ], NULL), ', ') as amenities,
                a.transfer_type,
                a.distance_from_airport_km as distance_km,
                t.booking_url,
                p.promo_name,
                p.original_price_usd as promo_original_price,
                p.promo_price_usd,
                ROUND(p.original_price_usd - p.promo_price_usd, 2) as promo_discount,
                ROUND((p.original_price_usd - p.promo_price_usd) / NULLIF(p.original_price_usd, 0) * 100, 1) as promo_discount_pct,
                p.is_genuine_savings
            FROM {schema}.travel_options t
            LEFT JOIN {schema}.operators o ON t.operator_id = o.id
            LEFT JOIN {schema}.destinations d ON t.destination_id = d.id
            LEFT JOIN {schema}.accommodations a ON t.accommodation_id = a.id
            LEFT JOIN {schema}.promotions p ON p.travel_option_id = t.id
            ORDER BY t.total_true_cost_usd ASC
        """)
        
        columns = [
            "id", "option_name", "operator", "operator_url", "destination", "hotel", "stars",
            "room_type", "board_basis", "nights", "listed_price", "transfer_cost",
            "food_cost", "excursion_cost", "other_fees", "true_total", "per_night",
            "location_type", "amenities", "transfer_type", "distance_km", "booking_url",
            "promo_name", "promo_original_price", "promo_price_usd", "promo_discount",
            "promo_discount_pct", "is_genuine_savings"
        ]
        
        return [dict(zip(columns, row)) for row in rows]

    @classmethod
    def get_promotions(cls) -> List[Dict[str, Any]]:
        """Get all promotions with verification status."""
        schema = cls.get_schema()
        rows = Lakebase.query(f"""
            SELECT 
                p.id,
                p.promo_name,
                p.promo_type,
                o.name as operator,
                t.option_name,
                p.discount_percentage,
                p.discount_amount_usd,
                p.original_price_usd,
                p.promo_price_usd,
                ROUND(p.original_price_usd - p.promo_price_usd, 2) as actual_discount,
                p.is_verified,
                p.is_genuine_savings,
                p.historical_low_price_usd,
                CASE 
                    WHEN p.historical_low_price_usd IS NOT NULL 
                    THEN ROUND(p.promo_price_usd - p.historical_low_price_usd, 2)
                    ELSE NULL 
                END as vs_historical_low
            FROM {schema}.promotions p
            LEFT JOIN {schema}.travel_options t ON p.travel_option_id = t.id
            LEFT JOIN {schema}.operators o ON p.operator_id = o.id
            ORDER BY p.is_genuine_savings DESC NULLS LAST, actual_discount DESC
        """)
        
        columns = [
            "id", "promo_name", "promo_type", "operator", "option_name",
            "discount_percentage", "discount_amount_usd", "original_price_usd",
            "promo_price_usd", "actual_discount", "is_verified", "is_genuine_savings",
            "historical_low_price_usd", "vs_historical_low"
        ]
        
        return [dict(zip(columns, row)) for row in rows]

    @classmethod
    def get_loyalty_programs(cls) -> List[Dict[str, Any]]:
        """Get all loyalty programs."""
        schema = cls.get_schema()
        rows = Lakebase.query(f"""
            SELECT 
                id,
                program_name,
                program_type,
                provider,
                current_points_balance,
                points_value_usd,
                ROUND(current_points_balance * points_value_usd, 2) as balance_value_usd,
                earn_rate_per_dollar,
                redemption_rate,
                annual_fee_usd
            FROM {schema}.loyalty_programs
            ORDER BY balance_value_usd DESC
        """)
        
        columns = [
            "id", "program_name", "program_type", "provider", "current_points_balance",
            "points_value_usd", "balance_value_usd", "earn_rate_per_dollar",
            "redemption_rate", "annual_fee_usd"
        ]
        
        return [dict(zip(columns, row)) for row in rows]

    @classmethod
    def get_user_preferences(cls) -> Dict[str, Any]:
        """Get user preferences for scoring."""
        schema = cls.get_schema()
        rows = Lakebase.query(f"""
            SELECT 
                id, preference_name, weight_cost, weight_luxury, 
                weight_accessibility, weight_points_value,
                budget_min_usd, budget_max_usd
            FROM {schema}.user_preferences
            WHERE preference_name = 'default'
            LIMIT 1
        """)
        
        if rows:
            columns = [
                "id", "preference_name", "weight_cost", "weight_luxury",
                "weight_accessibility", "weight_points_value",
                "budget_min_usd", "budget_max_usd"
            ]
            return dict(zip(columns, rows[0]))
        return {}

    @classmethod
    def update_preferences(cls, weight_cost: float, weight_luxury: float, 
                          weight_accessibility: float, weight_points_value: float) -> Dict[str, Any]:
        """Update user preferences for weighted scoring."""
        schema = cls.get_schema()
        rows = Lakebase.query(f"""
            UPDATE {schema}.user_preferences
            SET weight_cost = {weight_cost},
                weight_luxury = {weight_luxury},
                weight_accessibility = {weight_accessibility},
                weight_points_value = {weight_points_value},
                updated_at = NOW()
            WHERE preference_name = 'default'
            RETURNING *
        """)
        
        if rows:
            columns = [
                "id", "preference_name", "weight_cost", "weight_luxury",
                "weight_accessibility", "weight_points_value",
                "budget_min_usd", "budget_max_usd", "preferred_board_basis",
                "must_have_amenities", "nice_to_have_amenities",
                "max_transfer_time_minutes", "notes", "created_at", "updated_at"
            ]
            return dict(zip(columns, rows[0]))
        return {}

    @classmethod
    def calculate_scores(cls) -> List[Dict[str, Any]]:
        """Calculate weighted scores for all travel options."""
        schema = cls.get_schema()
        
        # Get preferences
        prefs = cls.get_user_preferences()
        w_cost = float(prefs.get("weight_cost", 0.25))
        w_luxury = float(prefs.get("weight_luxury", 0.25))
        w_access = float(prefs.get("weight_accessibility", 0.25))
        w_points = float(prefs.get("weight_points_value", 0.25))
        
        rows = Lakebase.query(f"""
            WITH price_stats AS (
                SELECT 
                    MIN(total_true_cost_usd) as min_cost,
                    MAX(total_true_cost_usd) as max_cost
                FROM {schema}.travel_options
            ),
            scored AS (
                SELECT 
                    t.id,
                    t.option_name,
                    o.name as operator,
                    d.country as destination,
                    a.name as hotel,
                    t.total_true_cost_usd,
                    t.nights,
                    -- Cost score (lower cost = higher score)
                    ROUND(100 - ((t.total_true_cost_usd - ps.min_cost) / NULLIF(ps.max_cost - ps.min_cost, 0) * 100), 2) as cost_score,
                    -- Luxury score based on amenities and star rating
                    ROUND((
                        a.star_rating * 15 +
                        CASE WHEN a.is_overwater THEN 15 ELSE 0 END +
                        CASE WHEN a.is_beachfront THEN 10 ELSE 0 END +
                        CASE WHEN a.has_private_pool THEN 10 ELSE 0 END +
                        CASE WHEN a.has_jacuzzi THEN 5 ELSE 0 END +
                        CASE WHEN t.includes_all_inclusive THEN 10 
                             WHEN t.includes_full_board THEN 7
                             WHEN t.includes_half_board THEN 4
                             ELSE 0 END
                    ), 2) as luxury_score,
                    -- Accessibility score (shorter transfer = higher score)
                    ROUND(100 - LEAST(a.transfer_time_minutes / 60.0 * 50, 100), 2) as accessibility_score,
                    -- Points value score (placeholder - would need more data)
                    50.0 as points_value_score
                FROM {schema}.travel_options t
                LEFT JOIN {schema}.operators o ON t.operator_id = o.id
                LEFT JOIN {schema}.destinations d ON t.destination_id = d.id
                LEFT JOIN {schema}.accommodations a ON t.accommodation_id = a.id
                CROSS JOIN price_stats ps
            )
            SELECT 
                id,
                option_name,
                operator,
                destination,
                hotel,
                total_true_cost_usd,
                nights,
                cost_score,
                luxury_score,
                accessibility_score,
                points_value_score,
                ROUND(
                    cost_score * {w_cost} +
                    luxury_score * {w_luxury} +
                    accessibility_score * {w_access} +
                    points_value_score * {w_points}
                , 2) as weighted_score,
                ROUND(luxury_score / NULLIF(total_true_cost_usd / 1000, 0), 2) as value_score
            FROM scored
            ORDER BY weighted_score DESC
        """)
        
        columns = [
            "id", "option_name", "operator", "destination", "hotel",
            "total_true_cost_usd", "nights", "cost_score", "luxury_score",
            "accessibility_score", "points_value_score", "weighted_score", "value_score"
        ]
        
        results = [dict(zip(columns, row)) for row in rows]
        
        # Add rank
        for i, r in enumerate(results, 1):
            r["rank"] = i
        
        return results

    @classmethod
    def get_destinations(cls) -> List[Dict[str, Any]]:
        """Get all destinations."""
        schema = cls.get_schema()
        rows = Lakebase.query(f"""
            SELECT id, name, country, region, description, avg_temp_celsius, 
                   best_months, currency, timezone
            FROM {schema}.destinations
            ORDER BY country, name
        """)
        
        columns = [
            "id", "name", "country", "region", "description", "avg_temp_celsius",
            "best_months", "currency", "timezone"
        ]
        
        return [dict(zip(columns, row)) for row in rows]

    @classmethod
    def get_operators(cls) -> List[Dict[str, Any]]:
        """Get all operators."""
        schema = cls.get_schema()
        rows = Lakebase.query(f"""
            SELECT id, name, website_url, reliability_score, notes
            FROM {schema}.operators
            ORDER BY reliability_score DESC
        """)
        
        columns = ["id", "name", "website_url", "reliability_score", "notes"]
        
        return [dict(zip(columns, row)) for row in rows]

    @classmethod
    def add_travel_option(cls, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add a new travel option."""
        schema = cls.get_schema()
        
        # Calculate total true cost
        total = (
            float(data.get("listed_price_usd", 0)) +
            (0 if data.get("includes_transfers", False) else float(data.get("transfer_cost_usd", 0))) +
            float(data.get("estimated_food_cost_usd", 0)) +
            float(data.get("estimated_excursion_cost_usd", 0)) +
            float(data.get("other_hidden_fees_usd", 0))
        )
        
        rows = Lakebase.query(f"""
            INSERT INTO {schema}.travel_options (
                operator_id, destination_id, accommodation_id, option_name, is_bundle,
                listed_price_usd, nights, board_basis, includes_transfers, transfer_cost_usd,
                includes_breakfast, includes_half_board, includes_full_board, includes_all_inclusive,
                estimated_food_cost_usd, estimated_excursion_cost_usd, other_hidden_fees_usd,
                total_true_cost_usd
            ) VALUES (
                {data.get('operator_id', 'NULL')},
                {data.get('destination_id', 'NULL')},
                {data.get('accommodation_id', 'NULL')},
                '{data.get('option_name', '')}',
                {str(data.get('is_bundle', False)).upper()},
                {data.get('listed_price_usd', 0)},
                {data.get('nights', 1)},
                '{data.get('board_basis', 'Room Only')}',
                {str(data.get('includes_transfers', False)).upper()},
                {data.get('transfer_cost_usd', 0)},
                {str(data.get('includes_breakfast', False)).upper()},
                {str(data.get('includes_half_board', False)).upper()},
                {str(data.get('includes_full_board', False)).upper()},
                {str(data.get('includes_all_inclusive', False)).upper()},
                {data.get('estimated_food_cost_usd', 0)},
                {data.get('estimated_excursion_cost_usd', 0)},
                {data.get('other_hidden_fees_usd', 0)},
                {total}
            )
            RETURNING *
        """)
        
        if rows:
            return {"id": rows[0][0], "message": "Travel option added successfully"}
        return {"error": "Failed to add travel option"}

    @classmethod
    def add_loyalty_program(cls, data: Dict[str, Any]) -> Dict[str, Any]:
        """Add a new loyalty program."""
        schema = cls.get_schema()
        
        rows = Lakebase.query(f"""
            INSERT INTO {schema}.loyalty_programs (
                program_name, program_type, provider, current_points_balance,
                points_value_usd, earn_rate_per_dollar, redemption_rate, annual_fee_usd
            ) VALUES (
                '{data.get('program_name', '')}',
                '{data.get('program_type', 'other')}',
                '{data.get('provider', '')}',
                {data.get('current_points_balance', 0)},
                {data.get('points_value_usd', 0.01)},
                {data.get('earn_rate_per_dollar', 1.0)},
                {data.get('redemption_rate', 0.01)},
                {data.get('annual_fee_usd', 0)}
            )
            RETURNING *
        """)
        
        if rows:
            return {"id": rows[0][0], "message": "Loyalty program added successfully"}
        return {"error": "Failed to add loyalty program"}

    @classmethod
    def add_listings_from_search(cls, listings: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Add multiple listings from search results to the database."""
        schema = cls.get_schema()
        added_count = 0
        
        for listing in listings:
            try:
                # Get or create destination
                dest_name = listing.get("destination", "Unknown")
                dest_rows = Lakebase.query(f"""
                    SELECT id FROM {schema}.destinations WHERE country = '{dest_name}' LIMIT 1
                """)
                
                if dest_rows:
                    dest_id = dest_rows[0][0]
                else:
                    # Create destination
                    new_dest = Lakebase.query(f"""
                        INSERT INTO {schema}.destinations (name, country, region)
                        VALUES ('{dest_name}', '{dest_name}', '{dest_name}')
                        ON CONFLICT (name, country) DO UPDATE SET country = EXCLUDED.country
                        RETURNING id
                    """)
                    dest_id = new_dest[0][0] if new_dest else 1
                
                # Get or create operator
                operator_name = listing.get("operator", "Direct")
                op_rows = Lakebase.query(f"""
                    SELECT id FROM {schema}.operators WHERE name = '{operator_name}' LIMIT 1
                """)
                
                if op_rows:
                    op_id = op_rows[0][0]
                else:
                    new_op = Lakebase.query(f"""
                        INSERT INTO {schema}.operators (name, website_url)
                        VALUES ('{operator_name}', 'https://www.{operator_name.lower().replace(" ", "").replace(".", "")}.com')
                        ON CONFLICT (name) DO UPDATE SET name = EXCLUDED.name
                        RETURNING id
                    """)
                    op_id = new_op[0][0] if new_op else 1
                
                # Get or create accommodation
                hotel_name = listing.get("hotel_name", "Unknown Hotel")
                # Escape single quotes in hotel name
                hotel_name_escaped = hotel_name.replace("'", "''")
                
                acc_rows = Lakebase.query(f"""
                    SELECT id FROM {schema}.accommodations WHERE name = '{hotel_name_escaped}' LIMIT 1
                """)
                
                if acc_rows:
                    acc_id = acc_rows[0][0]
                else:
                    is_overwater = listing.get("is_overwater", False)
                    has_pool = listing.get("has_pool", False)
                    transfer_type = listing.get("transfer_type", "Car")
                    transfer_cost = listing.get("transfer_cost", 0)
                    
                    new_acc = Lakebase.query(f"""
                        INSERT INTO {schema}.accommodations (
                            destination_id, name, star_rating, is_overwater, 
                            is_beachfront, has_private_pool, transfer_type, transfer_cost_usd
                        ) VALUES (
                            {dest_id}, '{hotel_name_escaped}', {listing.get('star_rating', 5.0)},
                            {is_overwater}, {not is_overwater}, {has_pool},
                            '{transfer_type}', {transfer_cost}
                        )
                        RETURNING id
                    """)
                    acc_id = new_acc[0][0] if new_acc else 1
                
                # Create travel option
                option_name = f"{hotel_name} - {listing.get('nights', 7)} Nights ({operator_name})"
                option_name_escaped = option_name.replace("'", "''")
                booking_url = listing.get("booking_url", "")
                
                listed_price = listing.get("listed_price", 0)
                transfer_cost = listing.get("transfer_cost", 0)
                food_cost = listing.get("food_cost", 0)
                excursion_cost = listing.get("excursion_cost", 0)
                other_fees = listing.get("other_fees", 0)
                true_total = listing.get("true_total", listed_price + transfer_cost + food_cost + excursion_cost + other_fees)
                
                board_basis = listing.get("board_basis", "Room Only")
                nights = listing.get("nights", 7)
                
                Lakebase.query(f"""
                    INSERT INTO {schema}.travel_options (
                        operator_id, destination_id, accommodation_id, option_name,
                        is_bundle, listed_price_usd, nights, board_basis,
                        includes_transfers, transfer_cost_usd, estimated_food_cost_usd,
                        estimated_excursion_cost_usd, other_hidden_fees_usd, total_true_cost_usd,
                        booking_url
                    ) VALUES (
                        {op_id}, {dest_id}, {acc_id}, '{option_name_escaped}',
                        false, {listed_price}, {nights}, '{board_basis}',
                        true, {transfer_cost}, {food_cost}, {excursion_cost}, {other_fees}, {true_total},
                        '{booking_url}'
                    )
                    RETURNING id
                """)
                
                added_count += 1
                
            except Exception as e:
                print(f"Error adding listing {listing.get('hotel_name', 'unknown')}: {e}")
                continue
        
        return {"added": added_count, "total": len(listings)}

