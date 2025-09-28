#!/usr/bin/env python3
"""
Create a new dispatch rule for English healthcare agent with specific phone number
"""
import asyncio
import os
import json
from livekit import api
from dotenv import load_dotenv
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("create-dispatch")

async def create_en_healthcare_dispatch():
    load_dotenv()
    
    livekit_api = api.LiveKitAPI(
        url=os.getenv("LIVEKIT_URL"),
        api_key=os.getenv("LIVEKIT_API_KEY"),
        api_secret=os.getenv("LIVEKIT_API_SECRET")
    )
    
    try:
        # Create new dispatch rule for your specific phone number
        logger.info("Creating new English healthcare dispatch rule for +number...")
        
        # Create dispatch rule with phone number matching
        rule = api.SIPDispatchRule(
            dispatch_rule_individual=api.SIPDispatchRuleIndividual(
                room_prefix="inbound-healthcare-en-",
                pin=""
            ),
        )
        
        agent = api.RoomAgentDispatch(
            agent_name="inbound-healthcare-agent-en",  # Match your inbound_en_agent.py
            metadata=json.dumps({
                "agent_name": "healthcare_customer_care_en",
                "phone_number": "$caller_number",
                "call_type": "inbound",
                "source": "sip_dispatch_rule",
                "target_number": "+number",
                "debug": "english_inbound_agent"
            })
        )
        
        room_config = api.RoomConfiguration(
            agents=[agent],
            max_participants=10,
            empty_timeout=60,
            departure_timeout=30,
        )
        
        request = api.CreateSIPDispatchRuleRequest(
            trunk_ids=[os.getenv("SIP_EN_INBOUND_TRUNK_ID")],  # Use your English trunk ID
            rule=rule,
            room_config=room_config,
        )
        
        response = await livekit_api.sip.create_sip_dispatch_rule(request)
        
        logger.info("✅ New English healthcare dispatch rule created!")
        logger.info(f"   Rule ID: {response.sip_dispatch_rule_id}")
        logger.info(f"   Trunk ID: {os.getenv('SIP_EN_INBOUND_TRUNK_ID')}")
        logger.info(f"   Target Number: +number")
        logger.info(f"   Agent: inbound-healthcare-agent-en")
        
        print("\n🎉 English healthcare inbound dispatch rule created!")
        print("   Phone number: +number")
        print("   Agent: inbound_en_agent.py")
        print("   Ready for testing!")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to create dispatch rule: {e}")
        return False
    finally:
        await livekit_api.aclose()

if __name__ == "__main__":
    success = asyncio.run(create_en_healthcare_dispatch())
    if success:
        print("\n✅ Dispatch rule created! Try calling +number now.")
    else:
        print("\n❌ Failed to create dispatch rule.")