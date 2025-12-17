"""
Dynamic Pricing Engine with Real-time Commodity Data
Fetches live copper and aluminum prices and calculates dynamic costs
"""

import requests
from datetime import datetime, timedelta
from typing import Dict, List
import json
from sqlalchemy.orm import Session
from models import RFP
import os

# API Configuration
METALS_API_KEY = os.getenv("METALS_API_KEY", "")  # Get free key from metalpriceapi.com
METALS_API_BASE = "https://api.metalpriceapi.com/v1"

class PricingEngine:
    """Dynamic pricing engine with live commodity data"""
    
    def __init__(self):
        self.cache = {}
        self.cache_duration = timedelta(hours=1)  # Cache prices for 1 hour
        
    def get_live_metal_prices(self) -> Dict[str, float]:
        """
        Fetch live metal prices (copper, aluminum)
        Falls back to mock data if API unavailable
        """
        
        # Check cache first
        if "metal_prices" in self.cache:
            cached_time, prices = self.cache["metal_prices"]
            if datetime.now() - cached_time < self.cache_duration:
                print("📦 Using cached prices")
                return prices
        
        try:
            # Try to fetch from API
            if METALS_API_KEY:
                response = requests.get(
                    f"{METALS_API_BASE}/latest",
                    params={
                        "api_key": METALS_API_KEY,
                        "base": "INR",
                        "currencies": "COPPER,ALUMINUM"
                    },
                    timeout=5
                )
                
                if response.status_code == 200:
                    data = response.json()
                    prices = {
                        "copper_per_kg": data["rates"]["COPPER"],
                        "aluminum_per_kg": data["rates"]["ALUMINUM"],
                        "timestamp": datetime.now().isoformat(),
                        "source": "Live API"
                    }
                    
                    # Cache the prices
                    self.cache["metal_prices"] = (datetime.now(), prices)
                    print("✅ Fetched live metal prices from API")
                    return prices
        
        except Exception as e:
            print(f"⚠️ API fetch failed: {str(e)}")
        
        # Fallback to realistic mock prices (INR per kg)
        print("📊 Using realistic mock prices")
        prices = {
            "copper_per_kg": 750.50,  # ₹750.50 per kg
            "aluminum_per_kg": 220.30,  # ₹220.30 per kg
            "timestamp": datetime.now().isoformat(),
            "source": "Mock Data (Realistic)"
        }
        
        self.cache["metal_prices"] = (datetime.now(), prices)
        return prices
    
    def get_price_history(self, metal: str, days: int = 30) -> List[Dict]:
        """
        Get historical price data for trend analysis
        In production, this would fetch from a database or API
        """
        
        history = []
        base_price = 750.50 if metal == "copper" else 220.30
        
        # Generate mock historical data with realistic fluctuations
        for i in range(days):
            date = datetime.now() - timedelta(days=days - i)
            # Simulate +/- 5% daily fluctuation
            fluctuation = 1.0 + ((hash(str(date)) % 100) - 50) / 1000
            price = base_price * fluctuation
            
            history.append({
                "date": date.strftime("%Y-%m-%d"),
                "price": round(price, 2)
            })
        
        return history
    
    def calculate_cable_cost(
        self,
        cable_type: str,
        length_meters: float,
        quantity: int,
        metal_prices: Dict
    ) -> Dict:
        """
        Calculate cable cost based on specifications and current metal prices
        
        Args:
            cable_type: Type of cable (e.g., "1.5mm_copper", "2.5mm_aluminum")
            length_meters: Length of cable per unit
            quantity: Number of units
            metal_prices: Current metal prices
        """
        
        # Cable specifications (kg of metal per meter)
        cable_specs = {
            "1.5mm_copper": {"metal": "copper", "kg_per_meter": 0.015},
            "2.5mm_copper": {"metal": "copper", "kg_per_meter": 0.025},
            "4.0mm_copper": {"metal": "copper", "kg_per_meter": 0.040},
            "1.5mm_aluminum": {"metal": "aluminum", "kg_per_meter": 0.012},
            "2.5mm_aluminum": {"metal": "aluminum", "kg_per_meter": 0.020},
        }
        
        if cable_type not in cable_specs:
            raise ValueError(f"Unknown cable type: {cable_type}")
        
        spec = cable_specs[cable_type]
        metal = spec["metal"]
        kg_per_meter = spec["kg_per_meter"]
        
        # Calculate metal cost
        total_length = length_meters * quantity
        total_metal_kg = total_length * kg_per_meter
        metal_price_key = f"{metal}_per_kg"
        metal_cost = total_metal_kg * metal_prices[metal_price_key]
        
        # Add manufacturing costs (30% of metal cost)
        manufacturing_cost = metal_cost * 0.30
        
        # Add overhead (15% of total)
        subtotal = metal_cost + manufacturing_cost
        overhead = subtotal * 0.15
        
        # Total cost
        total_cost = subtotal + overhead
        
        # Profit margin (20%)
        profit = total_cost * 0.20
        final_price = total_cost + profit
        
        return {
            "cable_type": cable_type,
            "quantity": quantity,
            "length_per_unit": length_meters,
            "total_length": total_length,
            "metal_used": metal,
            "metal_weight_kg": round(total_metal_kg, 2),
            "breakdown": {
                "metal_cost": round(metal_cost, 2),
                "manufacturing_cost": round(manufacturing_cost, 2),
                "overhead": round(overhead, 2),
                "profit_margin": round(profit, 2)
            },
            "total_cost": round(total_cost, 2),
            "final_price": round(final_price, 2),
            "price_per_unit": round(final_price / quantity, 2),
            "metal_price_used": metal_prices[metal_price_key],
            "timestamp": datetime.now().isoformat()
        }
    
    def analyze_price_trends(self, metal: str) -> Dict:
        """
        Analyze price trends and provide insights
        """
        
        history = self.get_price_history(metal, days=30)
        prices = [h["price"] for h in history]
        
        current_price = prices[-1]
        avg_price = sum(prices) / len(prices)
        min_price = min(prices)
        max_price = max(prices)
        
        # Calculate trend (simple linear regression slope)
        n = len(prices)
        x_avg = (n - 1) / 2
        y_avg = avg_price
        
        numerator = sum((i - x_avg) * (prices[i] - y_avg) for i in range(n))
        denominator = sum((i - x_avg) ** 2 for i in range(n))
        slope = numerator / denominator if denominator != 0 else 0
        
        trend = "Rising" if slope > 0.1 else "Falling" if slope < -0.1 else "Stable"
        
        # Generate recommendation
        if trend == "Rising":
            recommendation = "Consider buying soon as prices are increasing"
        elif trend == "Falling":
            recommendation = "Wait for better prices if possible"
        else:
            recommendation = "Stable market - good time to procure"
        
        return {
            "metal": metal,
            "current_price": round(current_price, 2),
            "average_price_30d": round(avg_price, 2),
            "min_price_30d": round(min_price, 2),
            "max_price_30d": round(max_price, 2),
            "volatility": round(max_price - min_price, 2),
            "trend": trend,
            "trend_strength": round(abs(slope), 4),
            "recommendation": recommendation,
            "price_history": history[-7:]  # Last 7 days
        }
    
    def generate_rfp_pricing(self, rfp_id: int, db: Session) -> Dict:
        """
        Generate dynamic pricing for a specific RFP
        """
        
        rfp = db.query(RFP).filter(RFP.id == rfp_id).first()
        if not rfp:
            raise ValueError(f"RFP {rfp_id} not found")
        
        # Get live metal prices
        metal_prices = self.get_live_metal_prices()
        
        # Example calculation (in production, would parse RFP requirements)
        # Assuming: 1000 units of 2.5mm copper cable, 100m each
        pricing = self.calculate_cable_cost(
            cable_type="2.5mm_copper",
            length_meters=100,
            quantity=1000,
            metal_prices=metal_prices
        )
        
        # Add market analysis
        copper_analysis = self.analyze_price_trends("copper")
        
        return {
            "rfp_id": rfp_id,
            "rfp_title": rfp.title,
            "pricing": pricing,
            "market_analysis": copper_analysis,
            "metal_prices": metal_prices,
            "generated_at": datetime.now().isoformat()
        }


# Endpoint function
def calculate_pricing(rfp_id: int, db: Session) -> Dict:
    """Calculate pricing for RFP endpoint"""
    engine = PricingEngine()
    return engine.generate_rfp_pricing(rfp_id, db)


if __name__ == "__main__":
    # Test the pricing engine
    print("\n" + "="*70)
    print("💰 DYNAMIC PRICING ENGINE - TEST")
    print("="*70 + "\n")
    
    engine = PricingEngine()
    
    # Test 1: Get live prices
    print("1️⃣ Fetching live metal prices...")
    prices = engine.get_live_metal_prices()
    print(f"   Copper: ₹{prices['copper_per_kg']}/kg")
    print(f"   Aluminum: ₹{prices['aluminum_per_kg']}/kg")
    print(f"   Source: {prices['source']}\n")
    
    # Test 2: Calculate cable cost
    print("2️⃣ Calculating cable cost...")
    cost = engine.calculate_cable_cost(
        cable_type="2.5mm_copper",
        length_meters=100,
        quantity=1000,
        metal_prices=prices
    )
    print(f"   Cable: {cost['cable_type']}")
    print(f"   Quantity: {cost['quantity']} units")
    print(f"   Total length: {cost['total_length']} meters")
    print(f"   Metal weight: {cost['metal_weight_kg']} kg")
    print(f"   Final price: ₹{cost['final_price']:,.2f}")
    print(f"   Price per unit: ₹{cost['price_per_unit']:,.2f}\n")
    
    # Test 3: Analyze trends
    print("3️⃣ Analyzing price trends...")
    analysis = engine.analyze_price_trends("copper")
    print(f"   Current price: ₹{analysis['current_price']}/kg")
    print(f"   30-day average: ₹{analysis['average_price_30d']}/kg")
    print(f"   Trend: {analysis['trend']}")
    print(f"   Recommendation: {analysis['recommendation']}\n")
    
    print("="*70 + "\n")