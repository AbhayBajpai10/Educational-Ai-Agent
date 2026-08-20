                    USER
                      │
                      ▼
                ┌───────────┐
                │ Classifier│
                └─────┬─────┘
                      │
             Educational?
                /           \
              NO             YES
              │               │
              ▼               ▼
           Reject       ┌────────────┐
                        │ Agent      │
                        └─────┬──────┘
                              │
                       What does it need?
                         /      |       \
                        /       |        \
                       ▼        ▼         ▼
                    Normal    Code      Quiz
                    Answer   Execute   Generate
                       │        │         │
                       └────────┴─────────┘
                                │
                                ▼
                          Validate answer
                                │
                                ▼
                               END


langgraph concepts -
state --------------
1st state
{
    "user_message": "Explain TCP",
    "is_educational": None,
    "response": None
}
then classifier
{
    "user_message": "Explain TCP",
    "is_educational": True,
    "response": None
}
then 
{
    "user_message": "Explain TCP",
    "is_educational": True,
    "response": "TCP is a transport layer protocol..."
}

So nodes shared state ko read/update karte hain.
Node kya hai?

Node basically ek function hai jo graph ka ek task perform karta hai.
async def classify_node(state):
    ...
async def generate_answer_node(state):
    ...
async def reject_node(state):
    ...


edge mtlb conditonal-           Classifier
          /        \
       YES          NO
        ↓            ↓
      Agent        Reject


Persistence / checkpointing

LangGraph ka ek aur important concept hai checkpointing/state persistence.

Graph execution ke beech state ko persist kiya ja sakta hai, which is useful for longer-running or resumable workflows.

For example:

Agent
 ↓
Tool
 ↓
[execution interrupted]
 ↓
resume
 ↓
Continue

But hum abhi is complexity ko add nahi karenge.