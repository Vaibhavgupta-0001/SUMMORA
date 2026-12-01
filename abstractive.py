
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

MODEL_NAME = "google/flan-t5-small"

tokenizer = None
model = None


def load_model():
    global tokenizer, model

    if model is None:
        torch.set_num_threads(2)

        tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

        model = AutoModelForSeq2SeqLM.from_pretrained(
            MODEL_NAME
        )

        model.eval()

    return tokenizer, model


def split_into_chunks(text, tokenizer, chunk_size=400):
    token_ids = tokenizer.encode(
        text,
        add_special_tokens=False
    )

    chunks = []

    for i in range(0, len(token_ids), chunk_size):
        chunk_ids = token_ids[i:i + chunk_size]

        chunk_text = tokenizer.decode(
            chunk_ids,
            skip_special_tokens=True
        )

        if chunk_text.strip():
            chunks.append(chunk_text)

    return chunks


def get_summary_length(length):
    lengths = {
        "short": 45,
        "medium": 80,
        "detailed": 120
    }

    return lengths.get(length, 80)


def generate_summary(text, tokenizer, model, length):
    prompt = (
        "Summarize the following text clearly and accurately. "
        "Preserve its important information:\n\n"
        + text
    )

    inputs = tokenizer(
        prompt,
        return_tensors="pt",
        truncation=True,
        max_length=480
    )

    max_tokens = get_summary_length(length)

    with torch.inference_mode():
        output = model.generate(
            **inputs,
            max_new_tokens=max_tokens,
            num_beams=2,
            do_sample=False,
            early_stopping=True
        )

    return tokenizer.decode(
        output[0],
        skip_special_tokens=True
    ).strip()


def summarize_abstractive(text, length="medium"):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Please provide valid text.")

    if length not in ["short", "medium", "detailed"]:
        raise ValueError("Invalid summary length.")

    if len(text.split()) > 1000:
        raise ValueError("Text cannot exceed 1000 words.")

    tokenizer, model = load_model()

    chunks = split_into_chunks(text, tokenizer)

    if not chunks:
        raise ValueError("Unable to process the provided text.")

    summaries = []

    for chunk in chunks:
        summary = generate_summary(
            chunk,
            tokenizer,
            model,
            length
        )

        if summary:
            summaries.append(summary)

    combined_summary = " ".join(summaries)

    if len(summaries) > 1:
        final_summary = generate_summary(
            combined_summary,
            tokenizer,
            model,
            length
        )
        return final_summary

    return combined_summary
