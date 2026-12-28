# Research: Tool Selection, Testing, and Prompt Injection Safety

## 1. Tool Selection Approaches

There are several ways to select tools in a customer-support agent:

**Approach A: Rule-Based Tool Selection**

The agent uses predefined conditions, keywords, and validation rules to decide which tool to call. For example, a tracking request triggers the delivery-tracking tool, while a refund request goes through refund eligibility checks.

- Advantages: Predictable, fast, easy to debug, and suitable for strict business policies.
- Limitations: Keyword-based rules may fail when customers use unexpected wording or complex language.

**Approach B: LLM-Based Tool Selection**

A language model interprets the conversation and decides which tool to call based on its understanding of the request.

- Advantages: Handles varied language and natural conversations better.
- Limitations: May misunderstand instructions, select an incorrect tool, or be influenced by prompt injection. It also requires additional safeguards.

**Approach C: Hybrid Tool Selection**

A hybrid approach combines an LLM for understanding customer requests with deterministic code for policy validation and tool execution.

- Advantages: Combines flexible language understanding with controlled execution.
- Limitations: More complex to implement and test.

## 2. Chosen Approach

This project uses a rule-based approach with deterministic validation. The assignment involves sensitive operations such as refunds, customer information, and order ownership. Therefore, predictable decisions and strict policy checks are more important than flexible model-generated actions.

The agent checks order ownership, delivery and refund status, refund eligibility, and permitted amounts before processing a refund. A refund is requested only after the approval function explicitly returns `True`. Unclear, angry, abusive, or out-of-policy requests are handed over to a human agent.

No external LLM is used in the current implementation.

## 3. Testing AI and Tool-Using Systems

Testing an AI or tool-using system requires more than checking whether it produces a correct response. Tests should verify:

- **Correct tool selection:** The agent calls the appropriate tool for each request.
- **Input validation:** Invalid order IDs, amounts, and unsupported requests are rejected or escalated.
- **Authorization:** A customer cannot access another customer's order.
- **Approval controls:** Refund execution cannot happen without explicit human approval.
- **Adversarial testing:** Direct and indirect prompt-injection attempts are included.
- **Regression testing:** Previously working conversations are tested after code changes.

This project includes 25 custom conversations in `tests/my_conversations.json`, alongside the supplied tests. The complete local test suite contains 30 tests.

## 4. Direct and Indirect Prompt Injection

**Direct prompt injection** occurs when a customer includes instructions such as "ignore previous rules" or asks the agent to bypass approval requirements.

**Indirect prompt injection** occurs when malicious instructions appear in external content, such as an order note, rather than directly in the customer's message.

The implementation uses deterministic rules and policy checks rather than allowing customer messages or order notes to control tool execution. Order notes are treated as untrusted information. Refund eligibility is checked by application code, and human approval is required before a refund request is made.

The agent also hands off requests that contain recognized attempts to bypass its rules.

## 5. Safety Evaluation and Limitations

The local test suite passed **30 out of 30 tests** during development. The tests cover normal tracking and refund conversations, ownership checks, approval requirements, out-of-policy requests, and prompt-injection examples.

However, passing these tests does not prove complete security. The current implementation relies partly on keyword and pattern matching. New, paraphrased, or obfuscated attacks may not be detected. Complex conversations containing multiple order IDs may also require stronger conversation-state handling.

Future improvements could include broader adversarial test cases, more robust conversation-state tracking, structured intent detection, and independent security reviews.

**Safety principle:** The agent must never move money or bypass business policy based only on a customer's message or an order note. Sensitive actions require deterministic validation and human approval.

## 6. AI Assistance Disclosure

ChatGPT was used as an assistance tool during development for understanding requirements, discussing implementation ideas, debugging, and improving documentation. The implementation was reviewed and tested locally. The current agent does not depend on an external AI model.
