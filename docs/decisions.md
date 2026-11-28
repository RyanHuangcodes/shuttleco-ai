# Design decisions and experiments

This doc is for notes on the decisions I made while making this project. I had some ideas and tested them but my logic didnt always match the results. But always worth giving it a shot especially when it meant possibly using less tokens or saving code. But often it didnt work.

---

## Grading if an answer matches the expected output of evals: LLM judge instead of embedding similarity (phase 3)

**Question:** An eval judge as an LLM makes sense but seems like unneccesary cost when testing. So why can't i use our chroma system, and find the distance between the output and the expected output and see how close they are?


**Test (2026-11-27):** I used the same local embedding model as the RAG search (Chroma's default, all-MiniLM-L6-v2, squared Euclidean distance) and compared an expected output with a correct and a wrong reply.

| Test | Reply | Distance | Correct? |
|---|---|---|---|
| Yukon shipping | "...free once your order is above $149..." | 0.07 | Yes |
| Yukon shipping | "...free on all orders over $99" | 0.17 | No |
| Opened shuttles | "...once opened it is not returnable" | 0.20 | Yes |
| Opened shuttles | "Yes, opened tubes can be returned" | **0.03** | No |

**Result:**
- Some replies worked but a lot (2 of 4) didnt have the accuracy the LLM had in determining an accurate response. Even with attempts at refining the Chroma, the results didn't really change
- Also, no threshold works, a correct answer (0.20) was farther away than a wrong one (0.17) which doesn't make sense and shows the problem in my proposed solution

**Result**
- With the inaccuracy of the Chroma solution, and how LLMS  are not too costly in this case testing and it can't be abused by users. 
- The LLMs will be used to judge whether an output furfills the expected output.
