# Report template

Copy the block and delete parts that do not apply. Keep "Could not check" and "Cleanup".

```markdown
**Result: Pass | Fail (fix before ship).** <One sentence: what decides it.>

Build: <version or timestamp>. Screen: <isolated screen and size>. Data: <sample data>.

### Findings
1. **High: <what goes wrong, as the user sees it>.**
   - What happens: <actual>. Expected: <expected, with the spec line if there is one>.
   - Steps: <exact steps from a fresh start>.
   - Compared with: <previous build, sibling app or keyboard route, and the result>.
   - Screenshot: <path>
2. **Medium: ...**
3. **Low: ...**

### Not present in this window
- <Something the request asked for that the app does not have.>

### Verified working
- **<Area>:** <what you did and what proved it, for example "Copy all put the four
  expected lines on the clipboard, read back from the clipboard tool">.

### Could not check
- **<Item>:** <why, and what would be needed to check it>.
- **Platforms:** <the ones you did not run>.

### Cleanup
Processes stopped, temporary folders removed, screen released, no project file changed.
Real user files unchanged: <size and modified time before and after>.
```

For a recheck, put this table before the findings:

```markdown
| Earlier finding | Now | Evidence |
|---|---|---|
| 1. High: clicks pass through dialogs | Fixed | <path> |
| 2. Medium: wheel does not scroll the grid | Still there | <path> |
| 3. High: buttons cut off at the smallest size | Could not check | <why> |
```

## Good and weak findings

- **Weak:** "Modal is buggy."
  **Good:** "High: clicks pass through open dialogs. With All actions open, clicking the
  History tab behind it switched tabs. Steps: ... Screenshot: ..."
- **Weak:** "Hover looks fine."
  **Good:** "Hover confirmed on all six toolbar buttons by image comparison. The primary
  button changes by only 10 of 255 levels, so it is hard to see (Low)."
- **Weak:** "The small window should be fine."
  **Good:** "Could not check: the test screen forces full size. The code allows a smaller
  window, but I have no picture of it."
