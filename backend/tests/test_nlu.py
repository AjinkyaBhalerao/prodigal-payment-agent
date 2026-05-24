import pytest
from app.agent import Agent

def test_successful_payment_flow():
    """Test complete successful payment flow"""
    agent = Agent()
    
    # Greeting
    r1 = agent.next("Hi")
    assert "account ID" in r1["message"].lower()
    
    # Provide account ID
    r2 = agent.next("My account ID is ACC1001")
    assert "name" in r2["message"].lower()
    
    # Provide name
    r3 = agent.next("My name is Nithin Jain")
    assert "verify" in r3["message"].lower()
    
    # Verify with DOB
    r4 = agent.next("DOB is 1990-05-14")
    assert agent.verified
    assert "verified" in r4["message"].lower()

def test_verification_failure():
    """Test verification failure with wrong name"""
    agent = Agent()
    agent.next("Hi")
    agent.next("My account ID is ACC1001")
    r = agent.next("My name is Wrong Name")
    assert "does not match" in r["message"].lower()

def test_payment_failure():
    """Test payment failure"""
    agent = Agent()
    agent.next("Hi")
    agent.next("ACC1002")
    agent.next("Rajarajeswari Balasubramaniam")
    agent.next("1985-11-23")
    r = agent.next("I want to pay 1000")  # Balance is only 540
    assert agent.step.value == "payment_collection"