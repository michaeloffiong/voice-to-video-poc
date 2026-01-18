
import streamlit as st
from openai import OpenAI
from io import BytesIO
#import requests
#import time
import os
#import base64

#DID_API_KEY = "bW9mZmlvbmcwNEBnbWFpbC5jb20:KnI8wOLqv3fJdPZxVBCXi"
#encoded_key = base64.b64encode(DID_API_KEY.encode()).decode()

client = OpenAI()


def format_script(text):
    return f"""
{text}
"""

import requests
import time
import base64

def generate_did_video(script_text):
    
    # Check if text is empty
    
    script_text = script_text.strip()
    if not script_text:
        raise ValueError("Error: The text you are sending is empty!")
    
    print("SCRIPT TEXT BEING SENT:")
    print(script_text)
    print("SCRIPT LENGTH:", len(script_text), "\n")

    
  
    DID_API_KEY = "bW9mZmlvbmcwNEBnbWFpbC5jb20:LCFHHyEpgnXFRJa8I1KZn" 
    encoded_key = base64.b64encode(DID_API_KEY.encode()).decode()

    headers = {
        "Authorization": f"Basic {encoded_key}",
        "Content-Type": "application/json"
    }

    print("REQUEST HEADERS:")
    print(headers, "\n")

    
    #Prepare payload
   
    payload = {
        "source_url": "https://portraitpal.ai/wp-content/uploads/2024/08/corporate-headshot.jpg",
        "script": {
            "type": "text",
            "input": script_text,
            "provider": {
                "type": "microsoft",
                "voice_id": "en-US-JennyNeural"
            }
        }
    }

    print("REQUEST PAYLOAD:")
    print(payload, "\n")

    
    #Sending request to D-ID
   
    response = requests.post(
        "https://api.d-id.com/talks",
        headers=headers,
        json=payload,
        timeout=30
    )

    print("POST STATUS CODE:", response.status_code)
    print("POST RAW RESPONSE:")
    print(response.text, "\n")

    try:
        print("POST JSON RESPONSE:")
        print(response.json(), "\n")
    except Exception:
        print("POST RESPONSE IS NOT JSON\n")


    
    #Print response for debugging
   
#    print("STATUS CODE:", response.status_code)
 #   print("RESPONSE TEXT:", response.text)

    # Raise error if still failing
    response.raise_for_status()

    
    #  Get talk ID
   
    talk_id = response.json()["id"]
    print("TALK ID RECEIVED:", talk_id, "\n")


    status_url = f"https://api.d-id.com/talks/{talk_id}"

    
    #  Poll until video is ready
    
    while True:
        print("CHECKING VIDEO STATUS")
        status_response = requests.get(status_url, headers=headers)

        print("STATUS CHECK CODE:", status_response.status_code)
        print("STATUS RAW RESPONSE:")
        print(status_response.text, "\n")

        try:
            status_json = status_response.json()
            print("STATUS JSON RESPONSE:")
            print(status_json, "\n")
        except Exception:
            print("STATUS RESPONSE IS NOT JSON\n")

        status_response.raise_for_status()

        if status_json.get("status") == "done":
            print("✅ VIDEO GENERATION COMPLETE")
            print("VIDEO URL:", status_json.get("result_url"))
            print("\n========== D-ID DEBUG END ==========\n")
            return status_json.get("result_url")

        print("Video not ready yet, waiting 2 seconds...\n")
        time.sleep(2)
     #   result = status_response.json()

     #   if result.get("status") == "done":
      #      return result.get("result_url")

      #  print("Video not ready yet, waiting 2 seconds...")
     #   time.sleep(2)



# STREAMLIT UI

st.title("Voice → Text → Video POC")

st.subheader("Option 1: Record your voice")
audio = st.audio_input("Click to record")

st.subheader("Option 2: Upload a text file")
uploaded_file = st.file_uploader("Upload a .txt file", type=["txt"])

final_text = ""


# TEXT INPUT HANDLING

if audio is not None:
    st.write("Transcribing audio...")

    audio_bytes = audio.read()
    audio_file = BytesIO(audio_bytes)
    audio_file.name = "audio.webm"

    transcript = client.audio.transcriptions.create(
        model="whisper-1",
        file=audio_file
    )

    final_text = transcript.text

elif uploaded_file is not None:
    final_text = uploaded_file.read().decode("utf-8")
    st.success("Text file loaded")


# SHOW OUTPUT

if final_text:
    st.subheader("Transcript / Input Text")
    st.write(final_text)

    script = format_script(final_text)

    st.subheader("Formatted Script")
    st.text(script)

    if st.button("Generate AI Video"):
        with st.spinner("Generating video with D-ID..."):
            video_url = generate_did_video(script)

        st.success("Video Generated")
        st.video(video_url)
