
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",    
    api_key=os.environ["OPENROUTER_API_KEY"],
)

class ChatAgent:
    def __init__(self, model, N):
        self.messages = [{"role": "system", "content": "You are a helpful assistant."}]
        self.count = 0
        self.N = N
        self.model = model

    '''def call_model(self):
        response = client.chat.completions.create(
            model = self.model,
            messages = self.messages,
        )
        return response'''
    
    def call_model(self):
        stream = client.chat.completions.create(   
            model = self.model,
            messages = self.messages,
            stream = True,
        )
        full_response = ''
        print("Assistant: ",end="", flush=True)
        for chunk in stream:
            if chunk.choices:
                delta = chunk.choices[0].delta
                if delta.content:
                    print(delta.content, end="", flush=True)
                    full_response += delta.content
        print()
        return full_response

    def summarize(self):
        messages_temp = self.messages.copy()
        messages_temp.append({"role": "user", "content": "Summarize the conversation so far, keeping important facts, user preferences, and context needed for future questions."})
        response = client.chat.completions.create(
            model = self.model,
            messages = messages_temp,
        )
        self.count = 0
        summary = response.choices[0].message.content
        self.messages = [{"role": "system", "content": "You are a helpful assistant. Here is a summary of the conversation so far, use this to answer questions: " + summary}]
        return summary
    
    def reset(self):
        self.messages = [
            {
                "role": "system",
                "content": "You are a helpful assistant."
            }
        ]
        self.count = 0

    def loop(self):
        print("Chat started. Type 'exit' to quit \n")
        while True:
            if self.count >= self.N:
                summary = self.summarize()
                print("Conversation summary: " + summary)
            user_input = input("You: ")
            if user_input.lower() == "exit":
                print("Chat ended.")
                break
            if user_input.lower() == "reset":
                self.reset()
                print("chat reset")
                continue
            if user_input.lower() == "compact":
                summary = self.summarize()
                print("Conversation summary: " + summary)
                continue
            self.count += 1
            self.messages.append({"role": "user", "content": user_input})
            assistant_reply = self.call_model()
            self.messages.append({"role": "assistant", "content": assistant_reply})


if __name__ == "__main__":
    N = int(input("Enter the maximum number of messages before summarization: "))
    model = input("Enter the model to use: ")
    agent = ChatAgent(model, N)
    agent.loop()


