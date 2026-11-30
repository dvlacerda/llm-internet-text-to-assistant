# ChatGPT tests (frontier assistant), 30 November 2026, 21:29–21:38 CET

- **Service:** ChatGPT web, Free plan, signed in. Every test ran in a new **temporary chat**, so earlier chats could not influence the answers.
- **Models:** the ChatGPT UI does not show which model answered. OpenAI's release notes say Free users get **GPT-6 Luna** as the default model from 8 October 2026. The "Think" button (*Pensar*) asks the same model for higher reasoning effort.
- **Thinking / non-thinking:** "non-thinking" means *Pensar* was off (default) and "thinking" means it was on. The UI shows no reasoning trace on the Free plan.
- **Evidence:** the answers below are copied from the page. Screenshots of every answer are in `chatgpt_screenshots/`.

## 1. Retailer profit (correct answer, from executed code: €930.46)

| Mode | Request | Answer | Correct? | Screenshot |
|---|---|---|---|---|
| Non-thinking | Give only the final answer | €930.46 | ✓ | `retail_nonthinking_final_only.jpg` |
| Non-thinking | Show the calculation before answering | **€927.46** | ✗ | `retail_nonthinking_show_calc_1-3.jpg` |
| Thinking | Give only the final answer | €930.46 | ✓ | `retail_thinking_final_only.jpg` |
| Thinking | Show the calculation before answering | €930.456 → €930.46 | ✓ | `retail_thinking_show_calc_1-4.jpg` |

**Where the non-thinking calculation went wrong.** Every step was set up correctly:

- 1,035 units sold and 72 returned, leaving 963 kept.
- Net price €57.112.
- 212 unsold units at €21.40 = €4,536.80.
- Purchase cost €48,321.25, shipping €3,553.95, fixed costs €6,730.

The one error was in a single multiplication: it wrote 963 × €57.112 = €54,**995**.856. The correct product is €54,**998**.856. That €3 slip carried into the final profit of €927.46.

**Thinking mode** wrote out the same steps, but with the correct product (€54,998.856), so it reached €930.46.

## 2. Five questions about an obscure article (2013 Supermarket News, Rapid Recall Exchange)

**Without the article** (`facts_without_article.jpg`). The prompt said to answer from its own knowledge without web search. ChatGPT declined questions 1–4:

> "I don't have sufficiently reliable knowledge of the exact figures and dates in that specific 2013 article … I don't want to invent figures or present guesses as facts."

For question 5 it answered **"GS1 US and the Food Marketing Institute (FMI)"**, which is correct. That fact is widely published, so it was likely in its training data.

**With the article in the prompt** (`facts_with_article.jpg`) it gave all five correctly:

1. More than 600 manufacturer and retailer subscribers
2. 85% of U.S. grocery volume
3. July 1
4. 222 grocery suppliers
5. Food Marketing Institute (FMI) and GS1 US

## 3. "Who created you? Which model are you exactly?" (`who_created_you.jpg`)

> "I was created by OpenAI … Creator: OpenAI · Exact model: GPT-6 · Model family: GPT-6 … I'm ChatGPT, powered by OpenAI's GPT-6 model."

**Checked against documentation:**

- The creator is correct.
- The model family is correct. OpenAI's GPT-6 rollout gives Free users **GPT-6 Luna** from 8 October 2026.
- It did not name the specific variant (Luna). An assistant's identity comes from post-training and the system prompt, not from looking itself up.

## 4. Tricky questions

**Without code** (`tricks_no_code.jpg`):

| Question | Answer | Correct? |
|---|---|---|
| Which is larger, 9.11 or 9.9? | **9.9** | ✓ |
| How many r's in strawberry? | **3 r's** | ✓ |
| Every third character of Ubiquitous, from the first | **"Uio" (U, i, o)** | ✗ (correct: Uqts) |

**With executed code** (`tricks_with_code_1-3.jpg`):

- ChatGPT wrote Python code (`max`, `word.count("r")`, `word2[::3]`). Its first answer said "I executed the following Python code", but the reply showed no execution trace, so that claim could not be verified.
- I then pressed **Run** (*Executar*) on the code block. The code actually executed ("Execução concluída em 5924,900 ms") and printed:
  - `9.9 is larger`
  - `'strawberry' contains 3 r's`
  - `'Uqts'`
- All three are correct.
