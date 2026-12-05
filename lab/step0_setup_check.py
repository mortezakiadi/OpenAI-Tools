"""Step 0: run before the session. Prints a pass line, or says exactly what to fix.

Most "the lab is broken" reports are setup problems. This step separates them from real lab defects.
"""
import importlib.metadata as metadata
import sys

import openai

from common import get_client, get_model, trace

if sys.version_info < (3, 11):
    sys.exit(f"Python 3.11 or newer is required. This is {sys.version.split()[0]}.")
trace("Python", sys.version.split()[0])
for package in ("openai", "openai-agents", "mcp"):
    trace(package, metadata.version(package))

client, model = get_client(), get_model()
trace("Model", model)
try:
    response = client.responses.create(model=model, input="Reply with the single word OK.")
except openai.AuthenticationError:
    sys.exit("The API key was rejected. Create a new key and export OPENAI_API_KEY again.")
except (openai.NotFoundError, openai.PermissionDeniedError):
    sys.exit(f"Model '{model}' was not found, or this key can't use it. Check OPENAI_MODEL.")
except openai.RateLimitError:
    sys.exit("Rate limited or out of credit. Check the project's usage limits and billing.")
except openai.APIConnectionError:
    sys.exit("Could not reach the API. Check your network, proxy or VPN.")

print(f"\nSetup check passed. The model replied: {response.output_text.strip()}")
