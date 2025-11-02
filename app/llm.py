#from transformers import AutoModelForCausalLM, AutoTokenizer, TextStreamer
#from peft import PeftModel
#import os
#import json
import requests


def summarization(topic, description, opinions):
    print("")
    print(topic)
    print(description)
    data = {
        "topic": topic,
        "description": description,
        "opinions": opinions
    }

    url = "https://hanka123-konsultacje.hf.space/summarize"


    hf_token = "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"

    headers = {
        "Authorization": f"Bearer {hf_token}",
        "Content-Type": "application/json"
    }

    response = requests.post(url, json=data, headers=headers)
    response.raise_for_status()  

        
    summary_text = response.json().get("summary", "")
    print(summary_text)
    return summary_text
