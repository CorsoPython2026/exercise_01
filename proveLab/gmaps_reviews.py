import json
from datetime import datetime, timedelta
from collections import Counter, defaultdict
from typing import List, Dict, Any, Optional
from statistics import mean
import os

# You'll need to install: pip install google-generativeai
from google import genai

# Configure Gemini
# Set your API key: export GEMINI_API_KEY='your-key-here'
genai.configure(api_key=os.environ.get('GEMINI_API_KEY', 'your-api-key-here'))

class GeminiAnalyzer:
    """Handles all LLM-based analysis using Gemini"""
    
    def __init__(self, model_name='gemini-1.5-flash'):
        self.model = genai.GenerativeModel(model_name)
    
    def analyze_sentiment(self, reviews: List[Dict]) -> Dict[str, Any]:
        """
        Analyze overall sentiment of reviews
        Returns: sentiment score (1-10) and explanation
        """
        review_texts = [r.get('review', '') for r in reviews if r.get('review')]
        
        if not review_texts:
            return {'score': 7.0, 'explanation': 'No reviews with text to analyze'}
        
        # Take sample if too many reviews
        sample = review_texts[:50]
        
        prompt = f"""
        Analyze the sentiment of these customer reviews and provide:
        1. An overall sentiment score from 1-10 (where 1=very negative, 10=very positive)
        2. A brief explanation (2-3 sentences)
        
        Reviews:
        {json.dumps(sample, indent=2)}
        
        Return ONLY a JSON object with this structure:
        {{
            "score": 8.5,
            "explanation": "Overall positive sentiment with customers praising..."
        }}
        """
        
        try:
            response = self.model.generate_content(prompt)
            result = json.loads(response.text.strip().replace('```json', '').replace('```', ''))
            return result
        except Exception as e:
            print(f"Error in sentiment analysis: {e}")
            return {'score': 7.0, 'explanation': 'Analysis unavailable'}
    
    def analyze_operational_pillars(self, reviews: List[Dict]) -> Dict[str, Any]:
        """
        Analyze the 5 operational pillars: Food, Service, Atmosphere, Price, Cleanliness
        Returns: scores for each pillar (1-5) and insights
        """
        review_texts = [r.get('review', '') for r in reviews if r.get('review')]
        
        if not review_texts:
            return {
                'scores': {'Cibo': 0, 'Servizio': 0, 'Atmosfera': 0, 'Prezzo': 0, 'Pulizia': 0},
                'insights': {}
            }
        
        sample = review_texts[:50]
        
        prompt = f"""
        Analyze these reviews and rate the business on these 5 pillars (score 1-5 for each):
        - Cibo (Food quality)
        - Servizio (Service quality)
        - Atmosfera (Atmosphere/ambiance)
        - Prezzo (Value for money)
        - Pulizia (Cleanliness)
        
        For each pillar, provide a score and a brief insight (one sentence).
        
        Reviews:
        {json.dumps(sample, indent=2)}
        
        Return ONLY a JSON object:
        {{
            "scores": {{
                "Cibo": 4.5,
                "Servizio": 4.0,
                "Atmosfera": 4.2,
                "Prezzo": 3.8,
                "Pulizia": 4.5
            }},
            "insights": {{
                "Cibo": "Pizza quality consistently praised",
                "Servizio": "Service can be slow during peak times",
                ...
            }}
        }}
        """
        
        try:
            response = self.model.generate_content(prompt)
            result = json.loads(response.text.strip().replace('```json', '').replace('```', ''))
            return result
        except Exception as e:
            print(f"Error in pillar analysis: {e}")
            return {
                'scores': {'Cibo': 4.0, 'Servizio': 4.0, 'Atmosfera': 4.0, 'Prezzo': 4.0, 'Pulizia': 4.0},
                'insights': {}
            }
    
    def extract_keywords(self, reviews: List[Dict]) -> Dict[str, List[str]]:
        """
        Extract top positive and negative keywords
        """
        review_texts = [r.get('review', '') for r in reviews if r.get('review')]
        
        if not review_texts:
            return {'positive': [], 'negative': []}
        
        sample = review_texts[:50]
        
        prompt = f"""
        Extract the top 5 most frequent POSITIVE keywords and top 5 NEGATIVE keywords from these reviews.
        Focus on specific, actionable words (e.g., "pizza", "slow", "friendly", "expensive").
        
        Reviews:
        {json.dumps(sample, indent=2)}
        
        Return ONLY a JSON object:
        {{
            "positive": ["pizza", "friendly", "cozy", "delicious", "clean"],
            "negative": ["slow", "expensive", "wait", "crowded", "noise"]
        }}
        """
        
        try:
            response = self.model.generate_content(prompt)
            result = json.loads(response.text.strip().replace('```json', '').replace('```', ''))
            return result
        except Exception as e:
            print(f"Error in keyword extraction: {e}")
            return {'positive': [], 'negative': []}
    
    def analyze_menu_items(self, reviews: List[Dict]) -> Dict[str, Dict[str, Any]]:
        """
        Extract and analyze menu items mentioned
        """
        review_texts = [r.get('review', '') for r in reviews if r.get('review')]
        
        if not review_texts:
            return {}
        
        sample = review_texts[:50]
        
        prompt = f"""
        Identify the top 5 most mentioned menu items/dishes in these reviews.
        For each item, provide:
        - Number of positive mentions
        - Number of negative mentions
        - Brief sentiment note
        
        Reviews:
        {json.dumps(sample, indent=2)}
        
        Return ONLY a JSON object:
        {{
            "Pizza Margherita": {{
                "positive": 15,
                "negative": 2,
                "note": "Consistently praised for authenticity"
            }},
            "Tiramisu": {{
                "positive": 8,
                "negative": 0,
                "note": "Highly recommended dessert"
            }}
        }}
        """
        
        try:
            response = self.model.generate_content(prompt)
            result = json.loads(response.text.strip().replace('```json', '').replace('```', ''))
            return result
        except Exception as e:
            print(f"Error in menu analysis: {e}")
            return {}
    
    def extract_customer_suggestions(self, reviews: List[Dict]) -> List[str]:
        """
        Extract direct customer suggestions from reviews
        """
        low_rated = [r for r in reviews if r.get('review_rating', 5) <= 3 and r.get('review')]
        
        if not low_rated:
            return []
        
        review_texts = [r.get('review') for r in low_rated[:20]]
        
        prompt = f"""
        Extract 3-5 actionable customer suggestions from these critical reviews.
        Focus on concrete improvements customers are asking for.
        Write each suggestion as if the customer said it (first person or direct quote style).
        
        Reviews:
        {json.dumps(review_texts, indent=2)}
        
        Return ONLY a JSON array:
        [
            "Would love to see more vegetarian options on the menu",
            "Please add online reservation system",
            "Music volume is too loud during dinner"
        ]
        """
        
        try:
            response = self.model.generate_content(prompt)
            result = json.loads(response.text.strip().replace('```json', '').replace('```', ''))
            return result
        except Exception as e:
            print(f"Error in suggestion extraction: {e}")
            return []
    
    def generate_strengths(self, client_data: Dict, competitors_data: List[Dict]) -> List[Dict]:
        """
        Generate top 3 strengths with insights
        """
        prompt = f"""
        Based on this analysis data, identify the TOP 3 STRENGTHS of this business.
        
        Client Data:
        - Average Rating: {client_data.get('average_rating')}
        - Sentiment Score: {client_data.get('sentiment_score')}
        - Total Reviews: {client_data.get('total_reviews')}
        - Operational Pillars: {json.dumps(client_data.get('operational_pillars', {}))}
        - Positive Keywords: {client_data.get('keywords', {}).get('positive', [])}
        
        Competitor Average Rating: {mean([c.get('average_rating', 0) for c in competitors_data]) if competitors_data else 0}
        
        Return ONLY a JSON array with 3 strengths:
        [
            {{
                "title": "Exceptional Pizza Quality",
                "description": "Pizza mentioned in 45% of positive reviews with consistent 5-star ratings",
                "impact": "High",
                "evidence": "Most praised menu item across all reviews"
            }}
        ]
        """
        
        try:
            response = self.model.generate_content(prompt)
            result = json.loads(response.text.strip().replace('```json', '').replace('```', ''))
            return result
        except Exception as e:
            print(f"Error generating strengths: {e}")
            return []
    
    def generate_improvements(self, client_data: Dict, competitors_data: List[Dict]) -> List[Dict]:
        """
        Generate top 3 areas for improvement
        """
        avg_comp_response = mean([c.get('response_rate', 0) for c in competitors_data]) if competitors_data else 0.5
        
        prompt = f"""
        Based on this analysis data, identify the TOP 3 PRIORITY IMPROVEMENTS for this business.
        
        Client Data:
        - Average Rating: {client_data.get('average_rating')}
        - Response Rate: {client_data.get('response_rate')} (Competitors average: {avg_comp_response})
        - Response Time: {client_data.get('average_response_time_days')} days
        - Operational Pillars: {json.dumps(client_data.get('operational_pillars', {}))}
        - Negative Keywords: {client_data.get('keywords', {}).get('negative', [])}
        
        Return ONLY a JSON array with 3 improvements:
        [
            {{
                "title": "Improve Weekend Service Speed",
                "issue": "Wait time mentioned in 60% of weekend negative reviews",
                "priority": "High",
                "suggested_action": "Add extra staff on Fridays and Saturdays"
            }}
        ]
        """
        
        try:
            response = self.model.generate_content(prompt)
            result = json.loads(response.text.strip().replace('```json', '').replace('```', ''))
            return result
        except Exception as e:
            print(f"Error generating improvements: {e}")
            return []
    
    def generate_recommendations(self, client_data: Dict, competitors_data: List[Dict]) -> List[str]:
        """
        Generate 3 actionable strategic recommendations
        """
        prompt = f"""
        Generate 3 SPECIFIC, ACTIONABLE recommendations for this business owner.
        Each should be concrete and implementable.
        
        Business Data:
        - Response Rate: {client_data.get('response_rate')}
        - Response Time: {client_data.get('average_response_time_days')} days
        - Weakest Pillar: {min(client_data.get('operational_pillars', {}).items(), key=lambda x: x[1])[0] if client_data.get('operational_pillars') else 'N/A'}
        - Main Complaints: {client_data.get('keywords', {}).get('negative', [])}
        
        Return ONLY a JSON array of 3 strings:
        [
            "Implement a 24-hour review response policy to match competitor standards",
            "Introduce a 'Wine of the Week' promotion to address pricing concerns",
            "Add one server on weekend evenings to reduce wait times"
        ]
        """
        
        try:
            response = self.model.generate_content(prompt)
            result = json.loads(response.text.strip().replace('```json', '').replace('```', ''))
            return result
        except Exception as e:
            print(f"Error generating recommendations: {e}")
            return []
    
    def analyze_photos(self, photo_urls: List[str]) -> Dict[str, Any]:
        """
        Analyze customer photos to identify instagrammable moments
        Note: This is a placeholder - actual implementation would use Gemini Vision
        """
        if not photo_urls:
            return {'categories': {}, 'insights': []}
        
        # For actual implementation with Gemini Vision:
        # You would load images and use multimodal prompts
        # For now, returning structure
        
        return {
            'categories': {
                'Food Close-ups': len(photo_urls) // 3,
                'Ambiance Shots': len(photo_urls) // 3,
                'Group Photos': len(photo_urls) // 3
            },
            'insights': [
                'Pizza presentations are highly photographed',
                'Outdoor seating area is a popular photo spot'
            ]
        }


class PlaceAnalyzer:
    """Analyzes reviews for a single place"""
    
    def __init__(self, reviews: List[Dict], gemini_analyzer: GeminiAnalyzer):
        self.reviews = reviews
        self.gemini = gemini_analyzer
        self.place_name = reviews[0].get('place_name', 'Unknown') if reviews else 'Unknown'
    
    def analyze(self) -> Dict[str, Any]:
        """Perform comprehensive analysis using Gemini for qualitative insights"""
        if not self.reviews:
            return self._empty_analysis()
        
        print(f"Analyzing {self.place_name}...")
        
        # Basic quantitative metrics
        basic_metrics = {
            'name': self.place_name,
            'total_reviews': len(self.reviews),
            'average_rating': self._calculate_avg_rating(),
            'rating_distribution': self._get_rating_distribution(),
            'response_rate': self._calculate_response_rate(),
            'average_response_time_days': self._calculate_avg_response_time(),
        }
        
        # Gemini-powered qualitative analysis
        print("  - Analyzing sentiment...")
        sentiment_result = self.gemini.analyze_sentiment(self.reviews)
        basic_metrics['sentiment_score'] = sentiment_result.get('score', 7.0)
        basic_metrics['sentiment_explanation'] = sentiment_result.get('explanation', '')
        
        print("  - Analyzing operational pillars...")
        pillars_result = self.gemini.analyze_operational_pillars(self.reviews)
        basic_metrics['operational_pillars'] = pillars_result.get('scores', {})
        basic_metrics['pillar_insights'] = pillars_result.get('insights', {})
        
        print("  - Extracting keywords...")
        basic_metrics['keywords'] = self.gemini.extract_keywords(self.reviews)
        
        print("  - Analyzing menu items...")
        basic_metrics['menu_intelligence'] = self.gemini.analyze_menu_items(self.reviews)
        
        print("  - Extracting customer suggestions...")
        basic_metrics['direct_suggestions'] = self.gemini.extract_customer_suggestions(self.reviews)
        
        # Basic extractions (non-LLM)
        basic_metrics['top_reviews'] = self._get_top_reviews()
        basic_metrics['top_user_photos'] = self._get_top_photos()
        basic_metrics['temporal_analysis'] = self._analyze_temporal_patterns()
        
        return basic_metrics
    
    def _empty_analysis(self) -> Dict[str, Any]:
        return {
            'name': self.place_name,
            'total_reviews': 0,
            'average_rating': 0.0,
            'sentiment_score': 0.0
        }
    
    def _calculate_avg_rating(self) -> float:
        ratings = [r['review_rating'] for r in self.reviews if r.get('review_rating') is not None]
        return round(mean(ratings), 2) if ratings else 0.0
    
    def _get_rating_distribution(self) -> Dict[int, int]:
        distribution = {i: 0 for i in range(1, 6)}
        for review in self.reviews:
            rating = review.get('review_rating')
            if rating and 1 <= rating <= 5:
                distribution[rating] += 1
        return distribution
    
    def _calculate_response_rate(self) -> float:
        responded = sum(1 for r in self.reviews if r.get('response_of_owner'))
        return round(responded / len(self.reviews), 3) if self.reviews else 0.0
    
    def _calculate_avg_response_time(self) -> Optional[float]:
        response_times = []
        
        for review in self.reviews:
            if not review.get('response_of_owner') or not review.get('response_date'):
                continue
            
            try:
                review_date = datetime.fromisoformat(review['review_date'].replace('Z', '+00:00'))
                response_date = datetime.fromisoformat(review['response_date'].replace('Z', '+00:00'))
                days = (response_date - review_date).days
                if days >= 0:
                    response_times.append(days)
            except (ValueError, TypeError):
                continue
        
        return round(mean(response_times), 1) if response_times else None
    
    def _get_top_reviews(self) -> Dict[str, Optional[Dict]]:
        reviews_with_text = [r for r in self.reviews if r.get('review')]
        
        if not reviews_with_text:
            return {'best': None, 'worst': None, 'most_influential': None}
        
        best = max(reviews_with_text, key=lambda r: (r.get('review_rating', 0), len(r.get('review', ''))))
        worst = min(reviews_with_text, key=lambda r: (r.get('review_rating', 5), -len(r.get('review', ''))))
        influential = max(self.reviews, key=lambda r: (
            r.get('reviews_by_reviewer', 0),
            1 if r.get('local_guide') else 0
        ))
        
        return {
            'best': self._format_review(best),
            'worst': self._format_review(worst),
            'most_influential': self._format_review(influential)
        }
    
    def _format_review(self, review: Dict) -> Dict:
        return {
            'reviewer_name': review.get('reviewer_name'),
            'rating': review.get('review_rating'),
            'text': review.get('review'),
            'date': review.get('review_date'),
            'local_guide': review.get('local_guide', False)
        }
    
    def _get_top_photos(self) -> List[str]:
        all_photos = []
        for review in self.reviews:
            photos = review.get('photos', [])
            if photos:
                all_photos.extend(photos[:3])
        return all_photos[:12]
    
    def _analyze_temporal_patterns(self) -> Dict[str, Any]:
        monthly_ratings = defaultdict(list)
        
        for review in self.reviews:
            try:
                date = datetime.fromisoformat(review.get('review_date', '').replace('Z', '+00:00'))
                rating = review.get('review_rating')
                
                if rating:
                    month_key = date.strftime('%Y-%m')
                    monthly_ratings[month_key].append(rating)
            except (ValueError, TypeError):
                continue
        
        return {
            'monthly_trend': {month: round(mean(ratings), 2) 
                            for month, ratings in sorted(monthly_ratings.items())}
        }


class ReportGenerator:
    """Generates the final intelligence report with Gemini insights"""
    
    def __init__(self, client_reviews: List[Dict], competitors_reviews: List[List[Dict]]):
        self.gemini = GeminiAnalyzer()
        self.client_analyzer = PlaceAnalyzer(client_reviews, self.gemini)
        self.competitor_analyzers = [PlaceAnalyzer(comp, self.gemini) for comp in competitors_reviews]
    
    def generate(self) -> Dict[str, Any]:
        """Generate complete report"""
        print("\n=== Starting Report Generation ===\n")
        
        client_data = self.client_analyzer.analyze()
        competitors_data = [analyzer.analyze() for analyzer in self.competitor_analyzers]
        
        # Calculate reputation scores
        client_data['reputation_score'] = self._calculate_reputation_score(client_data)
        for comp_data in competitors_data:
            comp_data['reputation_score'] = self._calculate_reputation_score(comp_data)
        
        print("\n=== Generating Strategic Insights ===\n")
        
        return {
            'report_metadata': self._build_metadata(client_data),
            'executive_summary': self._build_executive_summary(client_data, competitors_data),
            'performance_dashboard': self._build_performance_dashboard(client_data),
            'competitive_arena': self._build_competitive_arena(client_data, competitors_data),
            'deep_dive_opportunities': self._build_deep_dive(client_data)
        }
    
    def _calculate_reputation_score(self, data: Dict) -> int:
        if not data.get('total_reviews'):
            return 0
        
        rating_component = (data.get('average_rating', 0) / 5) * 50
        sentiment_component = (data.get('sentiment_score', 0) / 10) * 30
        response_component = data.get('response_rate', 0) * 20
        
        return round(rating_component + sentiment_component + response_component)
    
    def _build_metadata(self, client_data: Dict) -> Dict[str, str]:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=365)
        
        return {
            'client_name': client_data.get('name', 'Unknown'),
            'analysis_period': f"{start_date.strftime('%d %B %Y')} - {end_date.strftime('%d %B %Y')}",
            'report_generated': datetime.now().strftime('%d %B %Y'),
            'total_reviews_analyzed': client_data.get('total_reviews', 0)
        }
    
    def _build_executive_summary(self, client: Dict, competitors: List[Dict]) -> Dict:
        print("  - Generating strengths...")
        strengths = self.gemini.generate_strengths(client, competitors)
        
        print("  - Generating improvements...")
        improvements = self.gemini.generate_improvements(client, competitors)
        
        print("  - Generating recommendations...")
        recommendations = self.gemini.generate_recommendations(client, competitors)
        
        all_places = [client] + competitors
        avg_industry_score = round(mean([p['reputation_score'] for p in all_places]), 0)
        
        return {
            'reputation_score': {
                'value': client['reputation_score'],
                'interpretation': self._interpret_score(client['reputation_score'])
            },
            'competitive_positioning': [
                {
                    'name': client['name'],
                    'score': client['reputation_score'],
                    'is_client': True
                }
            ] + [
                {
                    'name': comp['name'],
                    'score': comp['reputation_score'],
                    'is_client': False
                }
                for comp in competitors
            ],
            'industry_average': avg_industry_score,
            'top_strengths': strengths,
            'priority_improvements': improvements,
            'strategic_recommendations': recommendations
        }
    
    def _interpret_score(self, score: int) -> str:
        if score >= 85: return "Excellent - Industry Leader"
        if score >= 75: return "Good - Above Average"
        if score >= 65: return "Average - Room for Growth"
        if score >= 50: return "Below Average - Needs Attention"
        return "Critical - Immediate Action Required"
    
    def _build_performance_dashboard(self, client: Dict) -> Dict:
        return {
            'kpis': {
                'average_rating': client.get('average_rating'),
                'sentiment_score': client.get('sentiment_score'),
                'total_reviews': client.get('total_reviews'),
                'response_rate': client.get('response_rate'),
                'avg_response_time_days': client.get('average_response_time_days')
            },
            'sentiment_insight': client.get('sentiment_explanation'),
            'rating_distribution': client.get('rating_distribution', {}),
            'operational_pillars': client.get('operational_pillars', {}),
            'pillar_insights': client.get('pillar_insights', {}),
            'temporal_analysis': client.get('temporal_analysis', {}),
            'menu_intelligence': client.get('menu_intelligence', {})
        }
    
    def _build_competitive_arena(self, client: Dict, competitors: List[Dict]) -> Dict:
        return {
            'reputation_score_comparison': [
                {'name': client['name'], 'score': client['reputation_score'], 'is_client': True}
            ] + [
                {'name': c['name'], 'score': c['reputation_score'], 'is_client': False}
                for c in competitors
            ],
            'rating_benchmark': {
                'client': {
                    'name': client['name'],
                    'average_rating': client['average_rating'],
                    'total_reviews': client['total_reviews']
                },
                'competitors': [
                    {
                        'name': c['name'],
                        'average_rating': c['average_rating'],
                        'total_reviews': c['total_reviews']
                    }
                    for c in competitors
                ]
            },
            'response_management_benchmark': [
                {
                    'name': client['name'],
                    'response_rate': client['response_rate'],
                    'avg_response_time_days': client.get('average_response_time_days'),
                    'is_client': True
                }
            ] + [
                {
                    'name': c['name'],
                    'response_rate': c['response_rate'],
                    'avg_response_time_days': c.get('average_response_time_days'),
                    'is_client': False
                }
                for c in competitors
            ],
            'pillar_comparison': {
                'client': client.get('operational_pillars', {}),
                'competitors': [c.get('operational_pillars', {}) for c in competitors]
            },
            'keyword_battle': {
                'client_positive': client.get('keywords', {}).get('positive', []),
                'client_negative': client.get('keywords', {}).get('negative', []),
                'competitors_avg': self._aggregate_competitor_keywords(competitors)
            }
        }
    
    def _aggregate_competitor_keywords(self, competitors: List[Dict]) -> Dict[str, List[str]]:
        all_positive = []
        all_negative = []
        
        for comp in competitors:
            kw = comp.get('keywords', {})
            all_positive.extend(kw.get('positive', []))
            all_negative.extend(kw.get('negative', []))
        
        return {
            'positive': [word for word, _ in Counter(all_positive).most_common(5)],
            'negative': [word for word, _ in Counter(all_negative).most_common(5)]
        }
    
    def _build_deep_dive(self, client: Dict) -> Dict:
        return {
            'must_read_reviews': client.get('top_reviews', {}),
            'instagrammable_moments': {
                'photos': client.get('top_user_photos', []),
                'photo_count': len(client.get('top_user_photos', []))
            },
            'customer_voice': {
                'direct_suggestions': client.get('direct_suggestions', []),
                'menu_highlights': client.get('menu_intelligence', {})
            }
        }


# MAIN EXECUTION
if __name__ == "__main__":
    # Example usage
    client_reviews = [
        {
            "place_name": "Waterfront Botanical Gardens",
            "review_rating": 5,
            "review": "Quite lovely....We visit everytime we are in Louisville",
            "review_date": "2025-10-08T19:37:19.711Z",
            "response_of_owner": None,
            "local_guide": True,
            "reviews_by_reviewer": 21
        },
        {
            "place_name": "Waterfront Botanical Gardens",
            "review_rating": 4,
            "review": "It'll be great with time",
            "review_date": "2025-09-29T14:06:41.715Z",
            "local_guide": True,
            "reviews_by_reviewer": 25
        }
    ]
    
    competitor1_reviews = [
        {
            "place_name": "Competitor A Gardens",
            "review_rating": 5,
            "review": "Excellent service, beautiful gardens",
            "review_date": "2025-10-01T12:00:00Z",
            "response_of_owner": "Thank you!",
            "response_date": "2025-10-01T18:00:00Z"
        }
    ]
    
    # Generate report
    generator = ReportGenerator(
        client_reviews,
        [competitor1_reviews]
    )
    
    report = generator.generate()
    
    # Save to file
    with open('google_maps_intelligence_report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print("\n✅ Report generated successfully!")
    print("📄 Saved to: google_maps_intelligence_report.json")