# Configuration setup for project
import os
from dotenv import load_dotenv
from openai import OpenAI
from elevenlabs import ElevenLabs

load_dotenv(override=True)

# Read API Keys
GEMINI_API_KEY=os.getenv('GEMINI_API_KEY')
ELEVENLABS_API_KEY=os.getenv('ELEVENLABS_API_KEY')
ELEVENLABS_AGENT_ID=os.getenv('ELEVENLABS_AGENT_ID')
ELEVENLABS_PHONE_NUMBER_ID=os.getenv('ELEVENLABS_PHONE_NUMBER_ID')
MONGODB_USERNAME=os.getenv('MONGODB_USERNAME')
MONGODB_PASSWORD=os.getenv('MONGODB_PASSWORD')
MONGODB_CLUSTER=os.getenv('MONGODB_CLUSTER')

MONGODB_URI=f'mongodb+srv://{MONGODB_USERNAME}:{MONGODB_PASSWORD}@{MONGODB_CLUSTER}'
DB_Name='delegate_ai'

# LLM settings (Gemini through its OpenAI-compatible endpoint)
GEMINI_BASE_URL='https://generativelanguage.googleapis.com/v1beta/openai/'
LLM_MODEL='gemini-3.5-flash-lite'
openai_client=OpenAI(api_key=GEMINI_API_KEY, base_url=GEMINI_BASE_URL, timeout=30, max_retries=1)

elevenlabs_client=ElevenLabs(api_key=ELEVENLABS_API_KEY)