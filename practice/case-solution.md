# Worked solution · A timeout and a policy drop

**Keep the isolation policy.** The denied request came from a visitor to web on 8080. The slow request came from a reader to model-b on 8000. The handler actually began at 22 ms. The two records share a time window but describe different traffic.

1. The chat failure percentages are 0.5%, 10% and 1%. The problem window is 20 times the first rate, an increase of 9.5 percentage points. Health requests all succeeded. A lightweight health endpoint need not wait for model capacity.
2. r41 queued for 90 − 25 = 65 ms. r42 queued for 2,046 − 26 = 2,020 ms. The difference is 1,955 ms. Both prefills took 330 ms. The slow request spent more time in the queue alone than its entire Gateway budget.
3. The Gateway ended at 2,000 ms. The first token finished at 2,411 ms, 411 ms late. The handler finished 420 ms after the Gateway timed out. Check whether cancellation reaches the workers.
4. Compare queue depth, prompt lengths, capacity, picker decisions and cache pressure across both servers. One trace identifies the delay in r42. It cannot prove why the queue grew or explain every failure.
5. If model-a has spare capacity, shift a small share of new requests there. Set a rollback trigger for rising errors or queue time on A. Compare first-token time, timeout percentage, successful volume and utilization under similar demand. Confirm the visitor is still denied and the reader succeeds.

The 10:15 result is an improvement but remains above the first window. The files do not record which intervention occurred. Do not attribute the improvement to a change without more evidence.
