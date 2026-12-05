"""Step 1: no tools. Ask the room to predict: what will the model say about an order it cannot see?"""
from common import get_client, get_model

response = get_client().responses.create(model=get_model(), input="Where is my order A-1042?")
print(response.output_text)
