from openai import OpenAI
import config

class NvidiaScriptGenerator:
    def __init__(self):
        try:
            self.client = OpenAI(
                base_url="https://integrate.api.nvidia.com/v1",
                api_key=config.NVIDIA_API_KEY
            )
            print("✅ Nvidia AI Brain Initialized.")
        except Exception as e:
            print(f"❌ Error initializing Nvidia Client: {e}")
            self.client = None

    def generate_script(self, raw_story):
        if not self.client:
            return None

        print("🤖 AI is formatting the viral script...")
        
        system_prompt = (
            "You are a viral YouTube Shorts and Reels content producer. "
            "Your job is to rewrite raw Reddit confessions into a highly engaging, suspenseful 50-second script. "
            "CRITICAL RULES:\n"
            "1. Start with an insane, shocking hook in the first 3 seconds.\n"
            "2. Keep sentences short, punchy, and easy to speak.\n"
            "3. NO stage directions, NO sounds, NO brackets, NO emojis. ONLY return the spoken text."
        )

        try:
            response = self.client.chat.completions.create(
                model="qwen/qwen3-next-80b-a3b-instruct", # model
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Format this story:\n\n{raw_story}"}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            script_text = response.choices[0].message.content
            print("\n📝 --- AI SCRIPT READY ---")
            print(f"{script_text[:100]}...\n--------------------------\n")
            return script_text
            
        except Exception as e:
            print(f"❌ AI Generation Error: {e}")
            return None