import pickle
import numpy as np
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
import re
import os

class PhishingDetector:
    def __init__(self, model_path='phishing_model.pkl', scaler_path='scaler.pkl'):
        self.model_path = model_path
        self.scaler_path = scaler_path
        self.model = None
        self.scaler = None
        self.load_model()

    def load_model(self):
        """Load pre-trained model and scaler, or train new ones if not available"""
        if os.path.exists(self.model_path) and os.path.exists(self.scaler_path):
            with open(self.model_path, 'rb') as f:
                self.model = pickle.load(f)
            with open(self.scaler_path, 'rb') as f:
                self.scaler = pickle.load(f)
        else:
            self.train_model()

    def extract_features(self, text):
        """Extract features from text for phishing detection"""
        features = []
        
        # 1. URL/Email length
        features.append(len(text))
        
        # 2. Presence of suspicious keywords
        suspicious_keywords = ['verify', 'confirm', 'urgent', 'click', 'update', 'act now', 
                              'secure', 'account', 'login', 'password', 'suspended', 'payment',
                              'limited time', 'reactivate', 'unusual activity']
        keyword_count = sum(1 for keyword in suspicious_keywords if keyword.lower() in text.lower())
        features.append(keyword_count)
        
        # 3. Number of special characters
        special_chars = len(re.findall(r'[!@#$%^&*()_+=\-\[\]{};:\'",.<>?/\\|`~]', text))
        features.append(special_chars)
        
        # 4. Number of numbers
        numbers = len(re.findall(r'\d', text))
        features.append(numbers)
        
        # 5. Presence of URLs
        url_count = len(re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', text))
        features.append(url_count)
        
        # 6. Presence of IP addresses
        ip_count = len(re.findall(r'\b(?:\d{1,3}\.){3}\d{1,3}\b', text))
        features.append(ip_count)
        
        # 7. Presence of misspelled common brands
        brand_misspells = ['gmai', 'yahooo', 'amazion', 'facebok', 'micros0ft', 'banck']
        brand_count = sum(1 for brand in brand_misspells if brand.lower() in text.lower())
        features.append(brand_count)
        
        # 8. Uppercase ratio
        if len(text) > 0:
            uppercase_ratio = sum(1 for c in text if c.isupper()) / len(text)
        else:
            uppercase_ratio = 0
        features.append(uppercase_ratio)
        
        # 9. Punctuation density
        punctuation = len(re.findall(r'[.!?,;:]', text))
        features.append(punctuation)
        
        # 10. Presence of urgency indicators
        urgency_words = ['immediate', 'asap', 'urgent', 'quickly', 'right now', 'do not delay']
        urgency_count = sum(1 for word in urgency_words if word.lower() in text.lower())
        features.append(urgency_count)
        
        return np.array(features).reshape(1, -1)

    def train_model(self):
        """Train the phishing detection model on sample data"""
        # Training data: emails/text samples with labels (0=legitimate, 1=phishing)
        # Phishing samples (CLASS 1)
        phishing_samples = [
            "Click verify your account now! Your Amazon account has been suspended due to unusual activity.",
            "URGENT: Confirm your PayPal password immediately at http://secure-paypal.ru/login",
            "Dear customer, update your bank details before your account is locked! Act now!!!",
            "Microsoft has detected a virus - click here to secure your device immediately",
            "Your Apple ID security alert: Unusual signin. Confirm email here http://app1e-id.info",
            "PayPal urgent action required - verify account at http://194.168.1.1/paypal",
            "CONFIRM PAYMENT NOW: Your credit card has been declined. Click urgently.",
            "LIMITED TIME: Reactivate your Facebook account http://facebbok-login.ru",
            "IMMEDIATE ACTION NEEDED: Suspicious login detected in your Gmail account",
            "Your account will be suspended! Verify now at this secure link immediately",
            "Your Amazon account has been locked due to unusual activity. Act now!",
            "IMMEDIATE ACTION REQUIRED: Your account will be closed immediately!",
            "Urgent: verify your account NOW or it will be suspended!!!",
            "Your bank account has been compromised. Update password urgently at secure-banking.ru",
            "Facebook security alert: Confirm your identity immediately to avoid account suspension",
            "Click here immediately to update your payment method before charges fail",
            "WARNING: Unusual login attempt detected. Verify your account now to restore access.",
            "Your Gmail account requires immediate action. Confirm your password for security.",
            "URGENT SECURITY ALERT: Click here to verify your identity and secure your account.",
            "Your Gmai account has been compromised. Update at http://gmai-secure.ru",
            "Confirm payment at http://192.168.1.1/bank/confirm",
            "Verify your account at http://172.16.0.1/verify-identity",
            "VERIFY your account NOW",
            "verify your account now",
        ]
        
        # Legitimate samples (CLASS 0) - includes URLs and mixed case
        legitimate_samples = [
            "Hi John, this is your monthly statement from your bank.",
            "Welcome to our service. You have successfully registered your account.",
            "Your package has been shipped and will arrive in 3-5 business days.",
            "Thank you for your purchase. Your order number is 12345.",
            "We have received your support ticket and will respond within 24 hours.",
            "Your subscription has been renewed. Next renewal date: March 8, 2026.",
            "Thank you for completing your profile. You can now access all features.",
            "Your booking confirmation: Hotel reservation for March 15 to March 20.",
            "We appreciate your feedback on our service. It helps us improve.",
            "Your password has been changed successfully. If you didn't make this change, contact us.",
            "Thank you for your purchase. Track your order here: https://shop.example.com/tracking/123",
            "Thank you for subscribing to our newsletter. You'll receive updates every week.",
            "Your delivery is on the way. Track your package using the tracking number here: https://tracking.example.com",
            "We're excited to announce your new membership is now active.",
            "Your appointment reminder: Dentist appointment on March 15 at 2pm.",
            "Thank you for attending our webinar. Here are the slides: https://webinar.example.com/slides",
            "Your invoice is ready. Download from your account dashboard: https://account.example.com/invoices",
            "Welcome aboard! Your onboarding guide has been sent to your email.",
            "Your annual membership renewal is complete. Enjoy continued access.",
            "Thank you for your patience. Your refund has been processed successfully.",
            "hi there, thanks for joining us today.",
            "your order confirmation is attached below.",
            "we look forward to seeing you soon at the event.",
        ]
        
        # Combine samples and labels
        training_samples = phishing_samples + legitimate_samples
        labels = [1] * len(phishing_samples) + [0] * len(legitimate_samples)
        
        # Extract features
        features = np.vstack([self.extract_features(sample) for sample in training_samples])
        
        # Scale features
        self.scaler = StandardScaler()
        features_scaled = self.scaler.fit_transform(features)
        
        # Train SVM model with adjusted parameters
        self.model = SVC(
            kernel='rbf',
            C=1.0,
            gamma='scale',
            probability=True,
            random_state=42
        )
        self.model.fit(features_scaled, labels)
        
        # Save model and scaler
        with open(self.model_path, 'wb') as f:
            pickle.dump(self.model, f)
        with open(self.scaler_path, 'wb') as f:
            pickle.dump(self.scaler, f)

    def predict(self, text):
        """Predict if text is phishing or legitimate
        
        Returns:
            dict: {
                'is_phishing': bool,
                'confidence': float (0-100),
                'risk_level': str ('LOW', 'MEDIUM', 'HIGH'),
                'explanation': str
            }
        """
        if self.model is None or self.scaler is None:
            return {'error': 'Model not loaded'}
        
        # Get ML prediction
        features = self.extract_features(text)
        features_scaled = self.scaler.transform(features)
        
        # Get prediction and confidence
        prediction = self.model.predict(features_scaled)[0]
        confidence = max(self.model.predict_proba(features_scaled)[0]) * 100
        
        # Apply heuristic boosting for strong phishing indicators
        heuristic_score = self._calculate_heuristic_score(text)
        if heuristic_score > 7:  # Strong phishing indicators
            confidence = min(100, confidence + (heuristic_score - 7) * 10)
            prediction = 1
        
        # Determine risk level
        if confidence > 80:
            risk_level = 'HIGH'
        elif confidence > 60:
            risk_level = 'MEDIUM'
        else:
            risk_level = 'LOW'
        
        # Generate explanation
        explanation = self._get_explanation(text, prediction, confidence)
        
        return {
            'is_phishing': bool(prediction),
            'confidence': round(confidence, 2),
            'risk_level': risk_level,
            'explanation': explanation
        }

    def _get_explanation(self, text, prediction, confidence):
        """Generate an explanation for the prediction"""
        reasons = []
        text_lower = text.lower()
        
        suspicious_keywords = ['verify', 'confirm', 'urgent', 'click', 'update', 'act now', 
                              'secure', 'account', 'login', 'password', 'suspended', 'payment',
                              'limited time', 'reactivate', 'unusual activity']
        keyword_count = sum(1 for keyword in suspicious_keywords if keyword in text_lower)
        
        if keyword_count > 2:
            reasons.append(f"Multiple suspicious keywords detected ({keyword_count})")
        
        if re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', text):
            reasons.append("Contains URLs")
        
        if re.findall(r'\b(?:\d{1,3}\.){3}\d{1,3}\b', text):
            reasons.append("Contains IP addresses")
        
        urgency_words = ['immediate', 'asap', 'urgent', 'quickly', 'right now', 'do not delay']
        if any(word in text_lower for word in urgency_words):
            reasons.append("Uses urgency language")
        
        brand_misspells = ['gmai', 'yahooo', 'amazion', 'facebok', 'micros0ft', 'banck', 'paypa1']
        if any(brand in text_lower for brand in brand_misspells):
            reasons.append("Brand misspellings detected")
        
        if len(text) > 200:
            reasons.append("Longer than typical legitimate messages")
        
        if prediction == 1:
            return "⚠️ " + " | ".join(reasons) if reasons else "Matches phishing patterns"
        else:
            return "✓ Appears to be legitimate" + (" | " + " | ".join(reasons[:2]) if reasons else "")

    def _calculate_heuristic_score(self, text):
        """Calculate heuristic phishing score based on strong indicators"""
        score = 0
        text_lower = text.lower()
        
        # Urgency indicators (2 points each)
        urgent_indicators = ['immediate', 'urgent', 'immediately', 'asap', 'quickly', 
                           'right now', 'do not delay', 'act now', 'act immediately']
        score += sum(2 for phrase in urgent_indicators if phrase in text_lower)
        
        # Account action keywords (1.5 points each)
        action_keywords = ['verify ', 'confirm ', 'update ', 'click ', 'reactivate', 'restore', 'unlock']
        score += sum(1.5 for keyword in action_keywords if keyword in text_lower)
        
        # Threat keywords (2.5 points each)
        threat_keywords = ['suspended', 'locked', 'disabled', 'compromised', 'unusual activity']
        score += sum(2.5 for keyword in threat_keywords if keyword in text_lower)
        
        # Misspelled brands (3 points each)
        brand_misspells = ['gmai', 'yahooo', 'amazion', 'facebok', 'micros0ft', 'banck', 'paypa1']
        score += sum(3 for brand in brand_misspells if brand in text_lower)
        
        # IP addresses instead of domains (2.5 points)
        if re.findall(r'\b(?:\d{1,3}\.){3}\d{1,3}\b', text):
            score += 2.5
        
        # Suspicious URL patterns - only count if combined with keywords
        if any(phrase in text_lower for phrase in ['verify ', 'confirm ', 'urgent', 'immediate']):
            suspicious_patterns = ['.ru', '.xyz', '.tk', 'secure-', 'account-', 'verify-', 'paypa']
            score += sum(1.5 for pattern in suspicious_patterns if pattern in text_lower)
        
        return score
