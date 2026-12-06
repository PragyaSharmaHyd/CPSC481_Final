from app.services.llm_service import llm_service

query = "I want a psychological thriller with plot twists and a dark atmosphere."

result = llm_service.interpret_query(query)

print(result)