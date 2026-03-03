import redis
import os
import json

# Import the separated modules from the 'handlers' folder
from handlers import convert_excel_to_pdf
from handlers import convert_pdf_to_image
from handlers import add_value_to_excel
from handlers import add_image_to_excel

# Setup Redis connection
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = 6379
QUEUE_NAME = 'task_queue'

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0, decode_responses=True)

def discard_invalid_message(reason):
    print(f"[DISCARDED] {reason}", flush=True)

# ==========================================
# MAIN LISTENER LOOP
# ==========================================
print(f"[*] Waiting for tasks from Redis queue: '{QUEUE_NAME}'...", flush=True)

while True:
    result = r.blpop(QUEUE_NAME, timeout=0)
    
    if result:
        _, value = result
        print(f"\n[+] Received raw value: {value}", flush=True)
        
        try:
            # Parse JSON
            data_dict = json.loads(value)
            
            if not isinstance(data_dict, dict) or "action" not in data_dict:
                discard_invalid_message("Missing 'action' key or not a JSON object")
                continue
            
            action = data_dict["action"]
            payload = data_dict.get("data", {})
            
            # ==========================================
            # ROUTER USING MATCH...CASE (Python 3.10+)
            # ==========================================
            try:
                match action:
                    case "conv_excel":
                        convert_excel_to_pdf.execute(payload)
                        
                    case "conv_pdf":
                        convert_pdf_to_image.execute(payload)
                        
                    case "add_value":
                        add_value_to_excel.execute(payload)
                        
                    case "add_image":
                        add_image_to_excel.execute(payload)
                        
                    case _:
                        # Default case if action doesn't match any of the above
                        discard_invalid_message(f"Unknown action: '{action}'")
                        
            except Exception as execution_error:
                # Best Practice: Catch errors during execution so the app doesn't crash
                print(f"   [ERROR] Task execution failed: {execution_error}", flush=True)
                
                # --- RETRY MECHANISM EXAMPLE ---
                # If you want to retry, uncomment the line below to push it back to the queue
                # r.rpush(QUEUE_NAME, value) 
                
        except json.JSONDecodeError:
            discard_invalid_message("Invalid JSON format")