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


#import torch
#from transformers import AutoModelForCausalLM, AutoTokenizer

# !!! WAŻNE: Zmień nazwę na ten model, którego użyłaś do treningu adaptera !!!
#MODEL_NAME = "meta-llama/Llama-3.2-3B-Instruct" 

# Określ ścieżkę, gdzie pliki zostaną zapisane
#OUTPUT_DIR = "./llama_base_model" 

#print(f"Rozpoczynanie pobierania modelu bazowego: {MODEL_NAME}")

#try:
    # 1. Pobieranie Tokenizera (szybkie)
#    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
#    tokenizer.save_pretrained(OUTPUT_DIR)
#    print("Tokenizator pobrany i zapisany.")

    # 2. Pobieranie Wag Modelu (długotrwałe, pobiera pliki o wadze kilku GB)
    # Używamy torch.float16, aby zaoszczędzić miejsce i pamięć RAM podczas operacji
#    model = AutoModelForCausalLM.from_pretrained(
#        MODEL_NAME,
#        torch_dtype=torch.float16,
#        device_map="auto" # Wykorzystuje GPU/CPU do szybszego ładowania
#    )
#    model.save_pretrained(OUTPUT_DIR)
#    print(f"✅ Model bazowy pobrany i zapisany w katalogu: {OUTPUT_DIR}")

#except Exception as e:
#    print(f"Wystąpił błąd podczas pobierania. Upewnij się, że: 1) Jesteś zalogowana (huggingface-cli login). 2) Masz akceptację na użycie modelu na Hugging Face. Błąd: {e}")