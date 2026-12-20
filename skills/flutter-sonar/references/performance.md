# Performance and debugging

Pick a reproducible action and one metric per symptom. Record the device, build mode, flavor, input and cache state. Investigate a long wait after pressing Run separately from choppy scrolling.

## Where did the time go?

- Use existing timestamps or a verbose Flutter run with the same target. Separate dependency resolution, Gradle or Xcode compilation, installation, debugger attachment, first frame and first usable screen. Do not add overlapping spans. Redact tokens and private paths.
- Compare a first run with an unchanged repeat. Preserve caches. If repeated builds dominate, inspect Gradle task timing and invalidation reasons or the Xcode build timing summary. Look for changing inputs, generated files or scripts with missing outputs before adjusting settings.
- When the build finishes quickly but the screen stays blank, time startup operations separately. Distinguish I/O waits from CPU work. Deferring session recovery can briefly expose another account's data.
- Measure hot reload inside an active session with a small Dart edit. Compare save-to-visible time against the logged reload duration. A large gap warrants inspecting save hooks or editor work.

## Frames and memory

Repeat the same gesture in profile mode on a physical device. Use debug observations to assess developer experience. In DevTools select slow frames, inspect UI and raster work separately and compare each with the frame interval (1000 ms divided by effective refresh rate in Hz). Separate first-use stalls from steady-state behavior.

- For UI spikes, correlate CPU samples with builds, layout and synchronous computation. Counts alone cannot establish cost. Consider isolates only after accounting for startup and data transfer.
- For raster spikes, vary one effect, decoded image size or composition choice and check visual fidelity.
- For memory growth, repeat a navigation cycle, let activity settle and compare snapshots and retaining paths. Separate bounded caches from retained Dart objects and native memory.

## Hidden animations

Trace the ticker to the State that created it. Replacing a child can leave its parent mounted. Check listeners, status callbacks and other consumers before removing an unused controller. When an animation is required, choose pause or mute based on whether elapsed time should advance. A TickerMode below the owning ticker provider cannot mute that provider.

In an isolated widget test with no competing animations, pump a bounded number of frames after covering the UI. Inspect pending callbacks and scheduled frames. Uncover the UI and verify the animation works again. Avoid waiting indefinitely for a repeating animation to settle. This checks scheduling only. Use a physical device for frame timing and power claims.

Repeat the original action under comparable conditions after a change. Report sample count, spread and regressions where available. If only a build log exists, state what it establishes and which trace would distinguish remaining hypotheses.

[Flutter performance profiling](https://docs.flutter.dev/perf/ui-performance) · [DevTools memory](https://docs.flutter.dev/tools/devtools/memory)
