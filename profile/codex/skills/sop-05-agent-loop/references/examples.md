# Worked examples · SOP 05

## A failing invoice build

**Request** — An agent makes the same failing edit until its turn limit. Find the first unjustified retry.

**Starting state** — A generated client fails to compile after a field rename. The authorized session allows three modifying operations.

**Action** — Read the compiler diagnostic. Compare the generated type with its source schema. Correct the source mapping and regenerate with the repository command. Run compilation and the invoice fixture.

**Expected evidence** — The build succeeds and the invoice fixture retains its original amount. If the same diagnostic returns without new information, stop before repeating regeneration.

## Boundary case

A command times out after a potential write. Check for a completed artifact before retrying. If state cannot be established, report BLOCKED with the operation identifier.

## Counterexample with a reachable exit

In the spin fixture, pending_first reaches the final attempt. Every pending_last returns to that same state. The ready_last exit still exists. In the bounded fixture the second pending result ends in exhausted. A receipt arriving on the third check would make the defective loop appear successful. Keep a separate count of attempts and assert the final status even when the receipt eventually exists. See [the file replay](../tests/test_termination.py).

## Skip this workflow

“Draw a diagram of a for loop in Python.” is outside this workflow. Treat it as an independent task and do not infer a request to run the SOP.

All examples are illustrative. Use observed values for the actual task.
