import requests
import json
import time

BASE_URL = "http://localhost:8000"

def print_response(title, response):
    """Pretty print API response"""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"Status Code: {response.status_code}")
    print(f"Response:")
    print(json.dumps(response.json(), indent=2))
    print(f"{'='*60}\n")

def test_health_check():
    """Test 1: Health check endpoint"""
    print("\n🧪 TEST 1: Health Check")
    response = requests.get(f"{BASE_URL}/")
    print_response("Health Check", response)
    assert response.status_code == 200
    print("✅ Health check passed!")

def test_invalid_question():
    """Test 2: Invalid question validation"""
    print("\n🧪 TEST 2: Invalid Question")
    payload = {
        "message": "hello world",
        "conversation_id": None
    }
    response = requests.post(f"{BASE_URL}/chat", json=payload)
    print_response("Invalid Question Response", response)
    
    data = response.json()
    assert response.status_code == 200
    assert data["state"] == "validating"
    print("✅ Invalid question test passed!")
    
    return data["conversation_id"]

def test_valid_question():
    """Test 3: Valid question with refinement"""
    print("\n🧪 TEST 3: Valid Question with Refinement")
    payload = {
        "message": "whats the derivitive of x squared",
        "conversation_id": None
    }
    response = requests.post(f"{BASE_URL}/chat", json=payload)
    print_response("Valid Question Response", response)
    
    data = response.json()
    assert response.status_code == 200
    assert data["state"] == "refining"
    assert data["refined_question"] is not None
    print("✅ Valid question test passed!")
    
    return data["conversation_id"]

def test_refinement_acceptance(conversation_id):
    """Test 4: Accept refinement"""
    print("\n🧪 TEST 4: Accept Refinement")
    payload = {
        "message": "yes",
        "conversation_id": conversation_id
    }
    response = requests.post(f"{BASE_URL}/chat", json=payload)
    print_response("Refinement Acceptance Response", response)
    
    data = response.json()
    assert response.status_code == 200
    assert data["state"] == "complete"
    print("✅ Refinement acceptance test passed!")
    
    if data.get("similar_questions"):
        print(f"\n📊 Found {len(data['similar_questions'])} similar questions!")
        for i, sq in enumerate(data["similar_questions"], 1):
            print(f"   {i}. [{sq['similarity_score']:.1%}] {sq['question'][:50]}...")

def test_similar_question():
    """Test 5: Question similar to existing ones"""
    print("\n🧪 TEST 5: Similar Question Detection")
    # This question is similar to one in questions.json
    payload = {
        "message": "Prove that if all eigenvalues of a linear operator have magnitude less than 1, then the operator converges to zero",
        "conversation_id": None
    }
    response = requests.post(f"{BASE_URL}/chat", json=payload)
    print_response("Similar Question Validation", response)
    
    data = response.json()
    conversation_id = data["conversation_id"]
    
    # Accept refinement
    payload = {
        "message": "yes",
        "conversation_id": conversation_id
    }
    response = requests.post(f"{BASE_URL}/chat", json=payload)
    print_response("Similarity Check Result", response)
    
    data = response.json()
    if data.get("similar_questions"):
        print(f"✅ Similar question detection works! Found {len(data['similar_questions'])} similar questions")
    else:
        print("⚠️  No similar questions found (might need threshold adjustment)")

def test_conversation_history(conversation_id):
    """Test 6: Get conversation history"""
    print("\n🧪 TEST 6: Conversation History")
    response = requests.get(f"{BASE_URL}/session/{conversation_id}")
    print_response("Conversation History", response)
    
    data = response.json()
    assert response.status_code == 200
    assert len(data["messages"]) > 0
    print(f"✅ Conversation history test passed! {len(data['messages'])} messages in history")

def test_full_workflow():
    """Test 7: Complete workflow"""
    print("\n🧪 TEST 7: Complete Workflow")
    print("Starting a complete conversation workflow...\n")
    
    # Step 1: Submit a question
    payload = {"message": "Solve x^2 + 5x + 6 = 0", "conversation_id": None}
    response = requests.post(f"{BASE_URL}/chat", json=payload)
    data = response.json()
    conversation_id = data["conversation_id"]
    print(f"Step 1: Submitted question - State: {data['state']}")
    time.sleep(0.5)
    
    # Step 2: Accept refinement
    payload = {"message": "yes", "conversation_id": conversation_id}
    response = requests.post(f"{BASE_URL}/chat", json=payload)
    data = response.json()
    print(f"Step 2: Accepted refinement - State: {data['state']}")
    
    print(f"\n✅ Complete workflow test passed!")
    print(f"Final refined question: {data.get('refined_question', 'N/A')}")

def run_all_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print("🚀 STARTING BACKEND API TESTS")
    print("="*60)
    
    try:
        # Test 1: Health check
        test_health_check()
        time.sleep(1)
        
        # Test 2: Invalid question
        conv_id_invalid = test_invalid_question()
        time.sleep(1)
        
        # Test 3 & 4: Valid question and acceptance
        conv_id_valid = test_valid_question()
        time.sleep(1)
        test_refinement_acceptance(conv_id_valid)
        time.sleep(1)
        
        # Test 5: Similar question
        test_similar_question()
        time.sleep(1)
        
        # Test 6: Conversation history
        test_conversation_history(conv_id_valid)
        time.sleep(1)
        
        # Test 7: Full workflow
        test_full_workflow()
        
        print("\n" + "="*60)
        print("✅ ALL TESTS PASSED!")
        print("="*60 + "\n")
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Cannot connect to backend server!")
        print("Make sure the server is running at http://0.0.0.0:8000")
    except Exception as e:
        print(f"\n❌ UNEXPECTED ERROR: {e}")

if __name__ == "__main__":
    print("📝 Backend API Test Suite")
    print("Make sure the backend server is running before starting tests...\n")
    input("Press Enter to start tests...")
    
    run_all_tests()

