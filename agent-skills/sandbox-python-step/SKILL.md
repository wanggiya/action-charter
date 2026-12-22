---
{"id":"sandbox-python-step","version":"1.1.0","description":"Plan and check a custom CSV computation when registered operations cannot express the method.","when_to_use":["custom calculation","recurrence"],"operations":[],"data_classes":["metadata"]}
---
Compare the requested method with the available operation contracts. Prefer a registered operation or an existing reviewed combination when it can express the method. For a genuine gap, explain the missing operation and state the input grain, missing-value policy and expected output. Ask for a concrete missing choice if it changes the calculation.

For a proposed Python step, define transform(rows) using the standard library. Preserve source row order when the method depends on it. Yield one list or tuple in the declared column order for each result row. The adapter opens the source and writes the resulting CSV. Describe exact ordered columns, types, nullability, row bounds and a byte limit of at most 1048576. Choose an independent expected-value check the owner can reproduce on a small sample. A structural check alone cannot establish the correctness of the calculation.
