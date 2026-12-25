# 4. A day with it

Everything here is invented. Seedswap is a site where gardeners swap spare seeds. It has a `web` repo, an `api` repo and a
`phone` repo. Three leads are running: Swaps, Search and Phone app.

**08:15, the status page.** Two things wait for me. Search wants a paid address lookup, and Swaps has a database change ready.
The Phone app lead stopped at 03:10 on a usage limit and resumed at 05:00.

**08:25, two answers.** I tell control:

> Address lookup: no, use the free postcode list. Swaps database change: yes to adding the `expires_on` column today, after
> 10:00. Nothing else in that release.

Control logs those words and how it read them, then tells both leads. Search had parked the lookup and spent the night on
filters, so it lost nothing.

**09:00, a new idea.** I want swaps to expire after 30 days. Swaps already has a lead, so I tell that thread. It asks one
question: what happens to a swap somebody has replied to? I say it stays open. The lead writes the ticket and starts a worker in
a new worktree.

**10:05, a release.** Control gives Swaps the turn. The lead lists what the release contains and finds a Search change, merged
yesterday, that nobody mentioned. I had said "nothing else", so it stops and asks. I read the change and say yes to it by name.
The release goes out, and Swaps watches it for 20 minutes.

**11:30, a review.** The expiry worker says it is done and all tests pass. A reviewer in a fresh thread gets the ticket and the
diff. It finds that the date is taken in UTC, so a swap made late in the evening in New York gets the next day's date and expires a
day late. The worker's tests all used midday. The worker fixes it and adds that case, and the reviewer checks again.

**13:00, nothing.** The scheduled check finds nothing and says nothing. I am at lunch.

**14:20, a slow machine.** Phone app started a simulator build while two test suites were waiting their turn. The suite lock
doesn't cover builds. Control sees the load, asks Phone app to hold the next one, and logs it.

**16:00, a wrong report.** Search says results are "three times faster". I ask how it measured. It timed them on my laptop during
the simulator build. We throw the figure away, and Search measures again in CI. The gain is real and much smaller.

**17:30, tidying.** Two finished threads write handovers and fold into their leads. Then they are settled.

**17:45, before I stop.** Control rewrites the Now part of the file for the night. Workers may build and review. Reviewed changes
may merge in `web`. Nothing goes live. At most three workers run. Whatever needs me will be on the page at 08:15.

The reviewer caught a fault that passing tests had missed, and I caught a false figure. Both had been reported as finished work.
