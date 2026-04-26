from openai import OpenAI
import time

# 🔐 your API config
client = OpenAI(
    api_key="sk-live-43eaf41857ab532f5ecf46306657ad040f37b4fcee0d35d79dca52c3a799e6c2",
    base_url="https://api.aicredits.in/v1"
)


# ----------------------------------
# 🎯 SINGLE QUERY (fallback-safe)
# ----------------------------------
def generate_visual_query(text, retries=2):
    prompt = f"""
Convert the sentence into a stock video search query.

Think: What can a camera SEE?

Rules:
- ONLY visible, physical things
- NO abstract words
- NO technical terms
- use common stock video language
- 2-3 words only
- output ONLY the query

Examples:
"AI model improves performance" → "person using laptop"
"Company announces launch" → "business presentation meeting"
"Fixing errors in system" → "person fixing computer"

Sentence:
{text}
"""

    for _ in range(retries):
        try:
            res = client.chat.completions.create(
                model="deepseek/deepseek-chat",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                max_tokens=15
            )

            query = res.choices[0].message.content.strip().lower()

            # 🚨 safety filter (avoid abstract garbage)
            bad_words = ["ai", "api", "system", "process", "data", "model"]

            if any(word in query for word in bad_words):
                return "person using laptop"

            return query

        except Exception as e:
            print("Single query failed:", e)
            time.sleep(2)

    return "people working office"


# ----------------------------------
# ⚡ SAFE BATCH (NO TOKEN SPIKES)
# ----------------------------------
def generate_queries_batch_safe(segments, batch_size=12):
    all_queries = []

    for i in range(0, len(segments), batch_size):
        batch = segments[i:i + batch_size]

        print(f"Processing batch {i//batch_size + 1}")

        prompt = """
Convert each sentence into a stock video search query.

Rules:
- 2-3 words only
- ONLY visible things (what camera can see)
- NO abstract words
- use common stock video terms
- EXACTLY one query per line

Sentences:
"""

        for idx, seg in enumerate(batch, 1):
            prompt += f"{idx}. {seg['text']}\n"

        try:
            res = client.chat.completions.create(
                model="deepseek/deepseek-chat",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                max_tokens=200
            )

            output = res.choices[0].message.content.strip()
            queries = [q.strip().lower() for q in output.split("\n") if q.strip()]

            # 🚨 mismatch protection
            if len(queries) != len(batch):
                print("Batch mismatch → fallback")

                for seg in batch:
                    q = generate_visual_query(seg["text"])
                    all_queries.append(q)
            else:
                all_queries.extend(queries)

        except Exception as e:
            print("Batch failed:", e)

            # fallback
            for seg in batch:
                q = generate_visual_query(seg["text"])
                all_queries.append(q)

    return all_queries