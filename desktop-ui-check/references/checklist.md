# Window checklist

Use the parts that apply. Do the full pass in one theme and repeat the visual parts in
the other. Items marked with * have found defects in real
checks that had to be fixed before release.

## First open
- [ ] The window opens without setup, errors or a long blank period.
- [ ] Title, icon and starting state are right. Empty state says what to do next.
- [ ] Nothing starts on its own that the user would not expect.

## Themes and layout
- [ ] Light and dark are both readable, including disabled, selected and error states.
- [ ] Colours, fonts and accents follow the design rules. Charts and images do too.
- [ ] Placeholder text is clearly fainter than typed text.
- [ ] No clipped text, overlap, unexplained empty space or uneven control heights.
- [ ] Long names, large numbers and accented characters fit or shorten cleanly.

## Every control, by mouse
- [ ] Each button, tab, switch, menu and field does what its label says.
- [ ] Each one has a visible hover state (confirm with `scripts/shot-diff.py`).
- [ ] Labels follow the state: Start becomes Pause, Favorite becomes Unfavorite.
- [ ] Disabled controls look disabled, and become enabled at the right moment.
- [ ] Every action is reachable from a visible control, not only by right-click or shortcut.
- [ ] The same action is available in each view where a user would look for it.

## Every control, by keyboard
- [ ] `Tab` and `Shift+Tab` reach every control in a sensible order.
- [ ] The focus ring is visible in both themes.
- [ ] * `Enter` and `Space` press the **focused** control, not some default action.
- [ ] Documented shortcuts work.
- [ ] Shortcuts do not fire while typing in a field or while a dialog is open.
- [ ] `Escape` closes the top dialog only.

## Lists, grids and long content
- [ ] * Wheel, arrow keys, `Page Up`/`Page Down`, `Home`/`End` and the scrollbar all scroll.
- [ ] Something shows that more content exists below.
- [ ] Order, count, search, filter and selection stay correct together.
- [ ] Ctrl+click and Shift+click select several items, if supported.
- [ ] Selection and counts update after add, delete, filter and tab change.

## Dialogs and menus
- [ ] Each one opens, fits on screen, and closes by button and by `Escape`.
- [ ] * Clicking where a control sits **behind** an open dialog does nothing to it.
- [ ] Menus open next to their trigger and are not cut off at the screen edge.
- [ ] Destructive actions ask first and name what will be deleted.
- [ ] Cancel really changes nothing. Undo really restores.

## Failure and waiting states
- [ ] Missing, damaged, empty and unsupported input each give a plain message.
- [ ] Failure messages say what failed and why.
- [ ] Losing and regaining a connection updates status, history and counters.
- [ ] Waiting states end. Nothing stays on "Loading..." or "Calculating...".
- [ ] Status text matches the real state after pause, cancel and error.
- [ ] Long work can be cancelled and does not freeze the window.

## Real results
- [ ] Copy: read the clipboard back (`wl-paste`, `xclip -o`, `pbpaste`, `Get-Clipboard`).
- [ ] Save and export: open the file from disk and check its contents.
- [ ] Rename and delete: check the file **and** the list entry.
- [ ] Clear: check that the stored data is empty, not only the view.
- [ ] Open: the right app or folder opens, and the window does not freeze.
- [ ] Values on screen match the command line or stored data, including local time.

## After a restart
- [ ] Settings, theme, window size and remembered text come back as designed.

## Window sizes
- [ ] Default size, smallest allowed size and a large size.
- [ ] * At the smallest size every button is reachable: visible, or by scrolling to it.
- [ ] * Alternative layouts are checked too, such as a preview below the list instead of beside it.
- [ ] Display scaling other than 100%, if you can set it safely on the test screen.
