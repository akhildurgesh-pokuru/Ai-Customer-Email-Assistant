from app.llm.llm import get_llm


llm = get_llm()


response = llm.invoke(
    "Explain what a customer email assistant does in two sentences."
)


print("\n===== GEMINI RESPONSE =====\n")

print(response.text)


print("\n===== RESPONSE TYPE =====\n")

print(type(response))


print("\n===== TOKEN USAGE =====\n")

print(response.usage_metadata)