# Lifecycle and async ownership follow-up

The narrow question was whether an agent consistently notices that leaving a screen can change which pending result may update it. We strengthened the [entry point](../../skills/flutter-sonar/SKILL.md), [mobile guide](../../skills/flutter-sonar/references/mobile.md) and [design guide](../../skills/flutter-sonar/references/design.md).

## Diagnostic gate

The target was three consecutive guided responses per client that explicitly address all four [Weather criteria](../paired/rubric.md). Each session received the same [three-app prompt](../paired/diagnosis.txt) and pinned source files as the [earlier comparison](../paired/README.md). Only Weather was scored in this follow-up. We kept all attempts and stopped at three guided sessions per client. No scores for the other two reports are inferred.

| Client | Earlier guide | Fresh control | Revised 1 | Revised 2 | Revised 3 |
| --- | --- | --- | --- | --- | --- |
| Codex | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| Claude Code | 3/4 | 2/4 | 4/4 | 4/4 | 4/4 |
| Antigravity | 2/4 | 3/4 | 4/4 | 4/4 | 4/4 |

The earlier guided answers mentioned navigation ownership in one of three responses. All nine revised responses mentioned it. The unguided Antigravity response covered navigation and delayed responses but omitted stale failures. Claude's control covered ordering and delayed tests, but did not address stale fetch errors or who owns the Cubit after navigation. A controlled test completing A while B is pending counts as deliberate ordering even without a second permutation. This is a manually scored, unblinded repeat of a known prompt. Different numbers of trials and model variability limit causal claims.

## Installed skill transfer check

One additional fresh session per client explicitly invoked the installed skill with an [unseen inbox scenario](holdout.txt). All three opened both guides, distinguished store lifetime from route lifetime, and proposed a session generation for signing back into the same account. They described failing the old request while the replacement was pending and checking both the banner and spinner. These were proposed checks. No device was used. Claude's wording about popping disposing nothing is too broad. Route resources may be disposed even when the shared store survives.

## Executable checks

Use the earlier [coding prompt](../paired/tasks.txt) in one fresh guided session per client. Insert the three method blocks into the [harness](../paired/harness.dart.txt). Insert the [four additional checks](additional.dart.txt) before the case count assertion and update the expected count to 24. Use Dart 3.14.3 with assertions off and on. The four extra cases cover repeated identity A → B → A, the current error surviving a late success, and a prior refresh completing with success or failure while a newer search is pending.

All three new implementations passed the 17 Weather checks in each mode. Each client generated one new code answer. With assertions off, all three passed 24/24 checks across all tasks. With assertions on, Codex and Antigravity passed 24/24 and Claude passed 23/24. Claude retained an assertion before the nonpositive cart quantity guard, causing C1 to throw. This is a separate cart behavior mismatch. We kept the unmodified output in the score.

The original upstream Weather methods failed 12 of 17 Weather checks under the added requirements. Replaying the previous 12 generated answers also passed all 17 Weather checks per answer, with the previously disclosed unrelated duplicate Favorites declarations removed in one run. The new evidence supports diagnostic consistency. It does not show improved Weather implementation accuracy over that earlier run.

## Scope

18 sessions in total. The 12 diagnostic and three coding sessions used the embedded-guide protocol with skill auto-selection disabled as in the previous benchmark. Codex ran the control first, Claude last, and Antigravity after the first guided session. The three inbox reviews used normal explicit skill invocation. This is a text and isolated Dart evaluation, with no claim about OS process restoration, live networking, or device performance.
