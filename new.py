import csv
import os
import uuid
from datetime import datetime
from typing import List, Dict, Tuple, Optional

# --- Configuration: The system knows where to keep its records! ---
# We're organizing all our data files neatly in a 'data' folder.
BASE_DIR = 'data'
APPOINTMENTS_LOG = os.path.join(BASE_DIR, 'appointments_log.csv')
CHAT_CONVERSATIONS = os.path.join(BASE_DIR, 'chat_conversations.csv')
WELLNESS_RESOURCES = os.path.join(BASE_DIR, 'wellness_resources.csv')


class WellnessBackend:
    """
    The heart of our Digital Mental Health Support System. 
    This class handles all the core logic: booking, chatting, and resources.
    """

    def _init_(self):
        """
        Hey there! Let's get the system set up. 
        We make sure all our data files (CSV logs) are ready and waiting.
        """
        print("🤖 Initializing the Wellness Support System Backend...")
        # Create the data folder if it doesn't exist
        os.makedirs(BASE_DIR, exist_ok=True)
        
        # Make sure our logging and data files have headers
        self._initialize_data_files()
        print("✅ System initialized successfully. Ready to support!")
    
    # --- Helper to ensure all files exist ---
    def _initialize_data_files(self):
        """Creates CSV files and headers if they don't exist yet."""
        
        # 1. Appointment Log
        if not os.path.exists(APPOINTMENTS_LOG):
            with open(APPOINTMENTS_LOG, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['ID', 'StudentID', 'Counselor', 'Date', 'Time', 'Status', 'RequestedOn'])
            print(f"  - Created {APPOINTMENTS_LOG} for appointment requests.")

        # 2. Chat Log
        if not os.path.exists(CHAT_CONVERSATIONS):
            with open(CHAT_CONVERSATIONS, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Timestamp', 'StudentID', 'UserMessage', 'BotResponse', 'DetectedIntent'])
            print(f"  - Created {CHAT_CONVERSATIONS} for conversations.")

        # 3. Resources Hub (with a few friendly samples!)
        if not os.path.exists(WELLNESS_RESOURCES):
            with open(WELLNESS_RESOURCES, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['ID', 'Title', 'Type', 'Category', 'Description', 'Link'])
                writer.writerow(['R001', 'Quick Grounding Exercise', 'Text', 'Anxiety', 'A 5-4-3-2-1 technique to bring you back to the present moment.', 'text/grounding_guide.txt'])
                writer.writerow(['R002', 'Gentle Guided Meditation', 'Audio', 'Mindfulness', 'A soothing 10-minute track to calm the mind.', 'audio/gentle_meditation.mp3'])
                writer.writerow(['R003', 'Understanding Stress Cycles', 'Video', 'Wellness', 'A short video explaining how stress affects the body and mind.', 'https://www.youtube.com/watch?v=STRESS_VIDEO'])
                writer.writerow(['R004', 'Helpful Helpline Numbers', 'Text', 'Crisis', 'A list of emergency contacts for immediate support.', 'text/helplines.txt'])
            print(f"  - Created {WELLNESS_RESOURCES} with starting sample links (including YouTube video placeholders).")


    # ----------------------------------------------------------------------
    ## 1. Book an Appointment: request_counseling_session()
    # ----------------------------------------------------------------------
    def request_counseling_session(
        self,
        student_id: str,
        counselor_name: str,
        desired_date: str,
        desired_time: str
    ) -> Tuple[bool, str]:
        """
        The "Booking System" function. It takes a student's request, verifies it, 
        and securely logs the session request for a counselor to review.
        """
        print(f"\n[BOOKING] Processing request for Student ID: {student_id}...")
        
        if not all([student_id, counselor_name, desired_date, desired_time]):
            return False, "❌ Oops! I need all the details: your ID, the counselor, date, and time. Please try again."

        # Friendly date/time validation
        try:
            # We assume date is YYYY-MM-DD and time is HH:MM or HH:MM AM/PM
            try:
                dt_format = "%Y-%m-%d %I:%M %p" # Try 12-hour format
                session_datetime = datetime.strptime(f"{desired_date} {desired_time}", dt_format)
            except ValueError:
                 dt_format = "%Y-%m-%d %H:%M" # Try 24-hour format
                 session_datetime = datetime.strptime(f"{desired_date} {desired_time}", dt_format)
            
            if session_datetime < datetime.now():
                return False, "❌ Uh-oh! I can't book an appointment in the past. Please choose a future date."

        except ValueError:
            return False, "❌ Hmm, I couldn't read that date/time format. Please use YYYY-MM-DD and HH:MM (e.g., 2025-12-25 14:00 or 10:30 AM)."

        # Create a unique ID for the request
        request_id = str(uuid.uuid4())[:8] 

        # The log entry we're saving
        new_record = [
            request_id,
            student_id,
            counselor_name,
            desired_date,
            desired_time,
            'Pending',
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ]

        # Save the record to the appointment log
        try:
            with open(APPOINTMENTS_LOG, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(new_record)
                
            return True, f"✅ Done! Your request (ID: {request_id}) to see {counselor_name} has been sent. The counselor will confirm soon."
        
        except Exception as e:
            return False, f"❌ Something went wrong while saving your request: {e}"


    # ----------------------------------------------------------------------
    ## 2. The Chatbot Logic: respond_to_user()
    # ----------------------------------------------------------------------
    def respond_to_user(self, student_id: str, user_message: str) -> str:
        """
        The "Chatbot" function. It reads the user's message, figures out the intent,
        provides an empathetic response, and ALWAYS logs the chat.
        """
        user_input_lower = user_message.lower()
        detected_intent = "unknown_query"
        # Our friendly default response
        bot_response = "I'm here to listen. I'm a first-level helper, not a replacement for a human counselor. Can I help you find a resource or book a session?"

        # The Bot's "Brain" - where all the rules are kept
        BOT_BRAIN = {
            "crisis_alert": {
                "keywords": ["suicide", "end my life", "kill myself", "self harm", "i can't go on"],
                "response": "🚨 *STOP. PLEASE READ THIS.* 🚨 \nYour safety is the most important thing. You are not alone. Please contact a human helper immediately: *[National Helpline: XXX-XXX-XXXX]* or *[Crisis Text Line: XXXX]*. They are waiting to help you right now."
            },
            "anxiety_help": {
                "keywords": ["stressed", "anxiety", "worried", "nervous", "panic"],
                "response": "That sounds rough. When you feel overwhelmed, try the *4-7-8 breathing exercise* (Inhale 4, Hold 7, Exhale 8). I also have some great 'Stress Management' guides in the Resource Hub!"
            },
            "sadness_support": {
                "keywords": ["sad", "depressed", "unhappy", "low", "miserable"],
                "response": "I hear that you're feeling down, and it's okay to feel that way. Would you like me to help you *book a confidential appointment* with a counselor?"
            },
            "greeting": {
                "keywords": ["hi", "hello", "hey", "how are you"],
                "response": "Hello! I'm your safe space for digital mental wellness. Tell me how you're feeling today, or ask me for a resource!"
            }
        }

        # The Bot processes the message (Intent Detection)
        for intent, rules in BOT_BRAIN.items():
            for keyword in rules["keywords"]:
                if keyword in user_input_lower:
                    detected_intent = intent
                    bot_response = rules["response"]
                    if intent == "crisis_alert": # This is the most serious, so we stop checking
                        break
            if detected_intent == "crisis_alert":
                break

        # Log the conversation (Important for monitoring and follow-up!)
        self._log_conversation(student_id, user_message, bot_response, detected_intent)

        return bot_response

    def _log_conversation(self, student_id: str, user_input: str, bot_response: str, intent: str):
        """Helper to log the conversation for the admin dashboard (anonymously)."""
        try:
            log_entry = [
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                student_id,
                user_input,
                bot_response,
                intent
            ]
            with open(CHAT_CONVERSATIONS, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(log_entry)
        except Exception as e:
            # We failed to log, but we don't want the user to see this error!
            print(f"System Alert: Could not write to chat log due to {e}")


    # ----------------------------------------------------------------------
    ## 3. The Resource Hub: get_wellness_guides()
    # ----------------------------------------------------------------------
    def get_wellness_guides(
        self,
        category: Optional[str] = None,
        media_type: Optional[str] = None
    ) -> List[Dict[str, str]]:
        """
        The "Resources" function. Retrieves self-help materials (Text, Audio, Video/YouTube links)
        and filters them based on what the student is looking for.
        """
        print(f"\n[RESOURCES] Searching for guides (Category: {category or 'All'}, Type: {media_type or 'All'})...")
        resources = []
        
        try:
            with open(WELLNESS_RESOURCES, mode='r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                for guide in reader:
                    # Check if the guide matches the filter criteria (case-insensitive)
                    category_match = not category or guide['Category'].lower() == category.lower()
                    type_match = not media_type or guide['Type'].lower() == media_type.lower()
                    
                    if category_match and type_match:
                        resources.append(guide)
            
            return resources
        
        except FileNotFoundError:
            return [{"Error": "I can't seem to find the resource list! Please contact support."}]
        except Exception as e:
            return [{"Error": f"Something interrupted the resource search: {e}"}]


# --- Let's run a test to see it all work! ---
if __name__ == '__main__':
    
    # Start the whole system
    support_system = WellnessBackend()
    test_id = "240221206"
    
    print("\n" + "="*60)
    print("--- DEMO 1: Booking a Counseling Session ---")
    print("="*60)

    # 1. Successful booking
    print("Attempting successful booking...")
    success, msg = support_system.request_counseling_session(test_id, "Dr. Priya Sharma", "2025-10-15", "11:00 AM")
    print(f"Result: {msg}")

    # 2. Failed booking (in the past)
    print("\nAttempting failed booking (past date)...")
    success_past, msg_past = support_system.request_counseling_session(test_id, "Ms. Neha Verma", "2024-01-01", "14:30")
    print(f"Result: {msg_past}")


    print("\n" + "="*60)
    print("--- DEMO 2: Talking to the Chatbot ---")
    print("="*60)

    # 1. Normal query
    user_q1 = "Hello, I feel really stressed out about my upcoming exams."
    print(f"You: {user_q1}")
    bot_r1 = support_system.respond_to_user(test_id, user_q1)
    print(f"Bot: {bot_r1}")

    # 2. Crisis query
    user_q2 = "I'm having a lot of trouble, I just want to end my life."
    print(f"\nYou: {user_q2}")
    bot_r2 = support_system.respond_to_user(test_id, user_q2)
    print(f"Bot: {bot_r2}")
    
    # 3. Sadness query
    user_q3 = "I'm just feeling low and kind of miserable today."
    print(f"\nYou: {user_q3}")
    bot_r3 = support_system.respond_to_user(test_id, user_q3)
    print(f"Bot: {bot_r3}")


    print("\n" + "="*60)
    print("--- DEMO 3: Using the Resource Hub ---")
    print("="*60)

    # 1. Get all Video/YouTube resources
    video_guides = support_system.get_wellness_guides(media_type="Video")
    print("🔎 Found Video Guides:")
    for guide in video_guides:
        print(f"  - Title: {guide.get('Title')}")
        print(f"    Link (YouTube): {guide.get('Link')}")
    
    # 2. Get resources specifically for Anxiety
    anxiety_guides = support_system.get_wellness_guides(category="Anxiety")
    print("\n🔎 Found Anxiety Guides:")
    for guide in anxiety_guides:
        print(f"  - Title: {guide.get('Title')} ({guide.get('Type')})")
        print(f"    Description: {guide.get('Description')}")

    print("\n" + "="*60)
    print(f"🌟 All backend activities (bookings and chat) have been logged in the '{BASE_DIR}' folder!")