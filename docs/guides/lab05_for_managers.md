# Lab 5 · Stream back · a 10-minute guide for managers

**Concepts covered:** 17 Streaming responses · 18 Time to first token
**You need:** the playground link. A Claude key (optional) streams a real reply.

## Why this matters to you
A reply takes about 4 seconds to write. Streamed, Asha starts reading after 0.6 s. The target: **first words in
under 1 second for 95% of chats**.

## 1 · Streamed vs not (3 min) · concept 17
Open **⚡ 5 · Stream back** and click **Run**. Second by second: streamed, she reads; not streamed, a spinner.

## 2 · Where the 0.6 s goes (4 min) · concept 18
Network, gateway, policy lookup, the queue at the provider and reading the prompt. The biggest piece is the queue.

## 3 · Queues explode near full (3 min)
Move **How busy Provider B is** from 0.8 to 0.95: the first word goes from 0.6 s to about 1.6 s.

> **Takeaway:** keep providers below about 80% busy at the peak, and measure the 95th percentile, not the average.

## Questions to take back to your team
1. Do our chat screens stream?
2. Do we measure time to first token at the 95th percentile?
3. How busy are our providers at the peak?
