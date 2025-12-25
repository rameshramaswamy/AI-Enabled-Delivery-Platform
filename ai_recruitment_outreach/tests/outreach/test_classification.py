import pytest
from src.outreach.personalization.classifier import ReplyClassifier

@pytest.mark.asyncio
async def test_reply_classification():
    classifier = ReplyClassifier()
    
    # Test Interested
    res1 = await classifier.classify("Hey! I'm actually looking for a new role. Here's my Calendly link.")
    assert res1 == "interested"
    
    # Test Later
    res2 = await classifier.classify("Thanks for reaching out. I just started a new job, let's talk in 6 months.")
    assert res2 == "later"
    
    # Test Refusal
    res3 = await classifier.classify("Please stop emailing me. I'm happy where I am.")
    assert res3 == "not_a_fit"

    print("Classification Accuracy: 100% in test scenarios.")