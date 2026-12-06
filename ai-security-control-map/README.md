# Six domains of AI security

**[Open the interactive AI Security Control Map](https://ai-security-control-map.dikshyaroy49.chatgpt.site/#scenario-lab)**

Use this field guide to review one AI workflow at a time. The six domains below are a practical way to organize controls and responsibilities; they are not an official NIST or OWASP taxonomy.

## Start with the decision

Imagine a support agent approved to read a ticket and draft a reply. The draft is accurate. The customer receives it anyway, before the assigned reviewer sees it. This is a fictional example. It illustrates why model accuracy alone cannot tell you whether a workflow is safe to launch: the send action needs an independently enforced permission and approval rule.

## The six domains

| Domain | Decision to make | Example control | Evidence to request |
| --- | --- | --- | --- |
| **Data security** | What can the system access, retain or disclose? | Classify data, preserve source permissions and restrict transfers to approved destinations. | Synthetic allowed and restricted data tests, plus documented retention and processing scope. |
| **Model security** | Is the approved model version reliable enough for this task? | Evaluate behavior on representative inputs and review regressions before promotion. | Versioned evaluation results with defined thresholds, failure examples and release sign-off. |
| **LLM application security** | What does the application enforce outside the model? | Authenticate users, validate outputs and enforce authorization before calling a backend. | App-layer tests and logs showing out-of-policy requests or invalid output cannot cause an action. |
| **Agent security** | What may the agent do, and which actions require a person? | Use narrow tool permissions and explicit, action-specific approval for consequential steps. | One approved action, one denied action and destination records confirming the difference. |
| **Supply-chain security** | How do we know which model, connector or dependency we are running? | Keep an inventory, review vendor changes, test updates and plan rollback. | Version inventory, approved change record and a rehearsed rollback path. |
| **Runtime security** | Can we see what happened and stop it when necessary? | Correlate application and destination logs; test a pause or revocation procedure. | A trace linked to the policy decision and destination outcome, plus a containment drill. |

Governance cuts across all six domains. It sets the permitted use, the accountable owner and what must be reviewed before go-live. Security teams implement and test those boundaries. A license, policy document or clean dashboard is not a substitute for evidence from the actual workflow.

## Run the five-minute exercise

1. Open the map and pick one of its 11 scenarios. **Agent with tools** is a useful starting point.
2. Load a fictional example or select your own account type, data sensitivity, action permissions and rollout stage. Use generic or synthetic inputs.
3. Mark each control as **Verified**, **Partial**, **Not in place** or **Unknown**. Say **Verified** only when the evidence covers that exact workflow.
4. Review the recommendation. **Hold this scope**, **Restrict and validate**, and **Ready for owner review** indicate different next steps. They are not production approvals.
5. Assign one owner to the first gap. Ask them to bring an allowed test, a denied test and the corresponding audit evidence to the next review.

The interactive assessment runs in the browser and does not send or save responses. Copy or download the summary only where appropriate for your organization.

## Further reading

- [NIST AI 600-1: Generative AI Profile](https://doi.org/10.6028/NIST.AI.600-1), risk-management guidance across the AI lifecycle.
- [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/), application risk categories such as sensitive information disclosure, supply chain and excessive agency.
