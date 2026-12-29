# GUI accessibility acceptance checklist

The GUI now includes standard Tk focus traversal, keyboard shortcuts, a high-contrast
toggle, and a basic Persian right-aligned layout. These are implementation aids,
not proof of WCAG conformance or screen-reader compatibility.

## Keyboard checks

- [ ] Launch the GUI using the keyboard only.
- [ ] Reach every notebook tab, search field, list, answer field, and button with Tab/Shift+Tab.
- [ ] Confirm visible focus indication and logical reading/focus order.
- [ ] Verify Ctrl+1, Ctrl+2, Ctrl+3, and Ctrl+F shortcuts.
- [ ] Confirm Enter/Space activate controls and Escape does not discard unsaved data.

## Screen-reader checks

- [ ] Windows: NVDA with the supported Python/Tk runtime.
- [ ] macOS: VoiceOver with the supported Python/Tk runtime.
- [ ] Linux: Orca with the supported Tk runtime.
- [ ] Confirm tab names, labels, list selection, lesson text, quiz status, and errors are announced.
- [ ] Confirm dynamic score updates are discoverable without relying on color alone.

## Visual and localization checks

- [ ] Verify normal and high-contrast modes using measured text/control contrast.
- [ ] Verify 200% text scaling and minimum window sizes without clipping.
- [ ] Verify Persian right-to-left labels and mixed Persian/Latin code, paths, and numbers.
- [ ] Verify English layout is restored after switching language.
- [ ] Capture screenshots at supported desktop resolutions.

Record OS, OS version, Python version, Tcl/Tk version, screen reader version,
window size, and test evidence for each run. Do not mark the GUI release gate
complete until all supported platform checks have been performed.
