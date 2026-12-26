import ollama

# Change to llama3.2:1b if you downloaded the 1B model
MODEL = "llama3.2:3b"

response = ollama.chat(
    model=MODEL,
    messages=[
        {
            "role": "user",
            "content": "What is GPA in a university?"
        }
    ]
)

print("\nUniCare AI Response:\n")
print(response["message"]["content"])