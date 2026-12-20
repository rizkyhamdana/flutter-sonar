# Product decisions

Describe the user, their obstacle and an observable successful outcome in one sentence. Use existing flows and acceptance criteria. Surface assumptions that change behavior. Ask only when missing information materially changes the decision.

Choose the smallest change that meets the goal. Consider wait time, data use, accessibility and lost work. Describe what the user sees and can do during progress, cancellation, failure and recovery. Do not introduce tracking merely to test a hypothesis.

## Receipt uploads

If the goal is faster uploads, distinguish a pixel constraint from a byte limit and from time until the server acknowledges receipt. A smaller image can still exceed a byte cap. Compare legibility of small text on representative receipts, bytes transferred and elapsed time under the same network conditions.

An observable acceptance check is whether a failed upload preserves the selected photo and form entries for a retry. If the server rejects the size, offer a recovery action the app supports. A local test cannot establish a change in customer failure rates.

Explain one user-visible tradeoff and a condition under which a different solution would be preferable.
