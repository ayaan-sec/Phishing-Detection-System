import unittest
from phishing_detector import PhishingDetector

class TestPhishingDetector(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        """Initialize detector once for all tests"""
        cls.detector = PhishingDetector('test_model.pkl', 'test_scaler.pkl')
    
    def test_obvious_phishing(self):
        """Test detection of obvious phishing emails"""
        phishing_emails = [
            "URGENT: Click verify your account NOW or it will be suspended!!!",
            "Dear PayPal user, confirm your password immediately at http://paypal-secure.ru",
            "Your Amazon account has been locked due to unusual activity. Act now!",
            "LIMITED TIME: Update your payment info before card is declined urgently",
            "Microsoft alert: Reactivate your account NOW at http://194.168.1.1/secure",
        ]
        
        for email in phishing_emails:
            with self.subTest(email=email[:50]):
                result = self.detector.predict(email)
                self.assertTrue(result['is_phishing'], 
                               f"Failed to detect obvious phishing: {email}")
                self.assertGreater(result['confidence'], 50,
                                  f"Low confidence for phishing: {email}")
    
    def test_obvious_legitimate(self):
        """Test detection of obvious legitimate emails"""
        legitimate_emails = [
            "Hi John, here is your monthly bank statement.",
            "Thank you for your purchase. Your order has been shipped.",
            "Welcome to our service. Your account is ready to use.",
            "Your package delivery is scheduled for tomorrow between 9am and 5pm.",
            "We received your support request and will respond within 24 hours.",
        ]
        
        for email in legitimate_emails:
            with self.subTest(email=email[:50]):
                result = self.detector.predict(email)
                self.assertFalse(result['is_phishing'],
                                f"False positive for legitimate email: {email}")
    
    def test_phishing_with_urgency(self):
        """Test phishing detection with urgency indicators"""
        result = self.detector.predict(
            "IMMEDIATE ACTION REQUIRED: Your account will be closed immediately!"
        )
        self.assertTrue(result['is_phishing'])
        self.assertIn('urgency', result['explanation'].lower())
    
    def test_phishing_with_malicious_links(self):
        """Test detection of emails with suspicious URLs"""
        result = self.detector.predict(
            "Verify your account at http://paypa1-secure.ru/login"
        )
        self.assertTrue(result['is_phishing'])
        self.assertIn('URL', result['explanation'])
    
    def test_phishing_with_ip_address(self):
        """Test detection of emails with IP addresses instead of domain"""
        result = self.detector.predict(
            "Confirm payment at http://192.168.1.1/bank/confirm"
        )
        self.assertTrue(result['is_phishing'])
    
    def test_legitimate_with_url(self):
        """Test that legitimate emails with URLs are not always flagged"""
        result = self.detector.predict(
            "Thank you for your purchase. Track your order here: https://shop.example.com/tracking/123"
        )
        # Should be detected as legitimate despite URL
        self.assertFalse(result['is_phishing'])
    
    def test_confidence_scores(self):
        """Test that confidence scores are between 0-100"""
        test_cases = [
            "Verify your account now!!!",
            "Thank you for your business",
            "Medium confidence test with some keywords and links http://example.com"
        ]
        
        for text in test_cases:
            with self.subTest(text=text[:50]):
                result = self.detector.predict(text)
                self.assertGreaterEqual(result['confidence'], 0)
                self.assertLessEqual(result['confidence'], 100)
    
    def test_risk_levels(self):
        """Test that risk levels are assigned correctly"""
        result = self.detector.predict("Urgent: Verify NOW!! Act immediately!!!")
        self.assertIn(result['risk_level'], ['LOW', 'MEDIUM', 'HIGH'])
    
    def test_empty_input(self):
        """Test handling of empty input"""
        result = self.detector.predict("")
        self.assertIn('is_phishing', result)
        self.assertIn('confidence', result)
    
    def test_very_long_input(self):
        """Test handling of very long text"""
        long_text = "This is a legitimate email. " * 100
        result = self.detector.predict(long_text)
        self.assertIn('is_phishing', result)
        self.assertGreater(result['confidence'], 0)
    
    def test_mixed_case_input(self):
        """Test handling of mixed case input"""
        result1 = self.detector.predict("VERIFY your account NOW")
        result2 = self.detector.predict("verify your account now")
        
        # Both should detect phishing (case insensitive)
        self.assertEqual(result1['is_phishing'], result2['is_phishing'])
    
    def test_special_characters(self):
        """Test handling of special characters"""
        result = self.detector.predict(
            "URGENT!!! @@@Click Now$$$ Verify Your Account~~~ "
        )
        self.assertTrue(result['is_phishing'])
    
    def test_explanation_present(self):
        """Test that explanation is always provided"""
        test_cases = [
            "Phishing email with urgency",
            "Legitimate message"
        ]
        
        for text in test_cases:
            with self.subTest(text=text):
                result = self.detector.predict(text)
                self.assertIsNotNone(result['explanation'])
                self.assertGreater(len(result['explanation']), 0)
    
    def test_branded_misspellings(self):
        """Test detection of brand name misspellings"""
        result = self.detector.predict(
            "Your Gmai account has been compromised. Update at http://gmai-secure.ru"
        )
        self.assertTrue(result['is_phishing'])
        self.assertIn('misspell', result['explanation'].lower() or 
                     'keyword' in result['explanation'].lower())
    
    def test_response_keys(self):
        """Test that all expected keys are in response"""
        result = self.detector.predict("Test email")
        expected_keys = {'is_phishing', 'confidence', 'risk_level', 'explanation'}
        self.assertEqual(set(result.keys()), expected_keys)
    
    def test_consistency(self):
        """Test that same input produces consistent results"""
        text = "Verify your account urgently at http://paypal.ru"
        result1 = self.detector.predict(text)
        result2 = self.detector.predict(text)
        
        self.assertEqual(result1['is_phishing'], result2['is_phishing'])
        self.assertEqual(result1['confidence'], result2['confidence'])


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)
