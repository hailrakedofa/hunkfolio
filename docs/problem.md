# Why review by hunk?

**Audience:** developers who review several revisions of a change, or switch between reviews. They need to remember which part of a file they inspected and which questions depended on code that no longer exists.

- [GitHub Community #22041](https://github.com/orgs/community/discussions/22041): a reviewer asked to mark individual chunks so they could concentrate on unchecked changes. Another asked for hunk-level tracking.
- [GitHub Community #209469](https://github.com/orgs/community/discussions/209469): a different reviewer reported partly read files appearing read across commit selections. This is their experience, not our reproduction or a claim about all versions.
- [GitHub review documentation](https://docs.github.com/en/pull-requests/how-tos/review-pull-requests/reviewing-proposed-changes-in-a-pull-request) describes file-level marks and invalidation. [GitLab's change view](https://docs.gitlab.com/user/project/merge_requests/changes/) and [diff versions](https://docs.gitlab.com/user/project/merge_requests/versions/) already do file tracking and push comparison well. They are also better for collaborative threads and formal approval.
- [Google's modern code review study](https://research.google/pubs/modern-code-review-a-case-study-at-google/) uses developer interviews and logs for nine million reviewed changes. Review is a recurring activity at scale, but that alone does not prove market demand for a particular app.

A text notebook doesn't know when code changes. A one-off viewer shows the patch but lacks a review history. Hunkfolio's distinctive workflow is private hunk-level continuity and visible *unmatched* old questions. The sample and tests validate this workflow, **not** time savings, adoption or future downloads. The next evidence to collect is repeated use by developers on their own reviews over a week.
