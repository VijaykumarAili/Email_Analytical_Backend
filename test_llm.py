"""
Test LLM connection and response parsing
Run this to debug LLM issues
"""

from llm_client import LLMClient
import logging

# Enable debug logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def test_basic_generation():
    """Test basic text generation"""
    print("\n" + "="*70)
    print("TEST 1: Basic Text Generation")
    print("="*70)
    
    client = LLMClient()
    
    try:
        result = client.generate(
            prompt="Say 'Hello, World!' and nothing else.",
            temperature=0.1
        )
        
        print(f"✓ SUCCESS")
        print(f"Response: {result['text']}")
        return True
    except Exception as e:
        print(f"✗ FAILED: {str(e)}")
        return False


def test_json_generation():
    """Test JSON generation"""
    print("\n" + "="*70)
    print("TEST 2: JSON Generation")
    print("="*70)
    
    client = LLMClient()
    
    try:
        result = client.generate_json(
            prompt="""Generate a JSON object with these fields:
            - name: "Test User"
            - age: 25
            - active: true
            
            Respond ONLY with the JSON object.""",
            temperature=0.3
        )
        
        print(f"✓ SUCCESS")
        print(f"Parsed JSON: {result}")
        return True
    except Exception as e:
        print(f"✗ FAILED: {str(e)}")
        return False


def test_classification():
    """Test email classification"""
    print("\n" + "="*70)
    print("TEST 3: Email Classification")
    print("="*70)
    
    client = LLMClient()
    
    system_prompt = """You are an email classification system.
Classify emails into categories: complaint, service_request, surrender, other.

Respond ONLY with valid JSON in this format:
{
    "category": "surrender",
    "confidence": 0.95,
    "reasoning": "Email mentions policy surrender"
}"""
    
    prompt = """Classify this email:

Subject: Policy Surrender Request
Body: I want to surrender my policy POL123456

Respond with ONLY the JSON object."""
    
    try:
        result = client.generate_json(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=0.3
        )
        
        print(f"✓ SUCCESS")
        print(f"Category: {result.get('category')}")
        print(f"Confidence: {result.get('confidence')}")
        print(f"Reasoning: {result.get('reasoning')}")
        return True
    except Exception as e:
        print(f"✗ FAILED: {str(e)}")
        return False


def test_connection_validation():
    """Test validate_connection method"""
    print("\n" + "="*70)
    print("TEST 4: Connection Validation")
    print("="*70)
    
    client = LLMClient()
    
    is_valid = client.validate_connection()
    
    if is_valid:
        print(f"✓ SUCCESS: LLM connection is valid")
        return True
    else:
        print(f"✗ FAILED: LLM connection is invalid")
        return False


def main():
    """Run all tests"""
    print("\n" + "="*70)
    print("LLM CONNECTION DIAGNOSTIC TESTS")
    print("="*70)
    
    tests = [
        ("Basic Generation", test_basic_generation),
        ("JSON Generation", test_json_generation),
        ("Email Classification", test_classification),
        ("Connection Validation", test_connection_validation),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            passed = test_func()
            results.append((name, passed))
        except Exception as e:
            print(f"\n✗ Test '{name}' crashed: {str(e)}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n✓ All tests passed! LLM is working correctly.")
    else:
        print("\n✗ Some tests failed. Check the errors above.")
        print("\nTroubleshooting:")
        print("1. Verify LLM_API_URL in .env file")
        print("2. Check if the LLM service is running")
        print("3. Test the endpoint manually with curl")
        print("4. Check network connectivity")


if __name__ == "__main__":
    main()