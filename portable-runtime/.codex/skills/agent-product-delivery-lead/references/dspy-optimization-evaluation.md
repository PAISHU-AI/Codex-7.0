# DSPy Optimization Evaluation Boundary

Verified from official [DSPy documentation](https://dspy.ai/) and
[DSPy releases](https://github.com/stanfordnlp/dspy/releases) on 2026-07-19. No package,
model, optimizer, provider, or evaluation was executed.

DSPy is a replaceable implementation adapter for LM programs and optimization. The Agent
product owner retains the task definition, dataset, metric, provider, cost, release, and
observability contract. It is not a schema-constrained-output owner.

Representative provider-backed code is `AUTH/DATA_LEAVES_DEVICE/SPEND` unless an explicitly
configured local model proves otherwise:

```python
lm = dspy.LM("openai/<model>")
dspy.configure(lm=lm)
program = dspy.Predict(MySignature)
evaluate = dspy.Evaluate(devset=devset, metric=metric)
result = evaluate(program)
```

Before optimization, freeze train, tuning/dev, forward-test, adversarial, and protected
sets; task and metric code/revision; model/provider/sampling; budget; baseline artifact;
compiler/optimizer settings; and stop condition. The optimizer may see only the declared
training/tuning data. It must not tune on held-out or protected cases.

Accept only strict forward-test improvement above the frozen minimum effect, with no
protected regression or critical failure. Report compilation calls, tokens, cost, latency,
variance, rejected trials, saved program hash, and replay result. A dev-set gain, changed
metric, hidden prompt edit, or unbounded call budget is not release evidence.

