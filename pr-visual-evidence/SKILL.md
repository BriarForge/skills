---
name: pr-visual-evidence
description: Open a pull request or issue whose purpose a maintainer can see at a glance - reproduce the problem, capture "before" screenshots (or an event log when the bug is a timing race), crop them to what matters and blur anything private, attach them with GitHub's own uploads (`gh --attach`) where you have write access, or an assets branch of your fork for PRs into repos you can't write to, capture the same views "after" the fix, check every image link loads, and write the description around the pictures. Use when opening or updating a PR or issue for a visible bug, a UI change, desktop/window-manager behaviour, or any change that is easier to show than to describe; when the user says "use screenshots in the PR", "show the bug", "before and after", or "make the PR clearer".
version: 1.2.0
author: Claude Code (Opus 5.5) for McoreD
license: MIT

metadata:
  hermes:
    tags: [github, pull-request, issue, screenshots, evidence, before-after, documentation, review, gh-cli, ui]
    related_skills: [research-dogfood]
---

# pr-visual-evidence

A maintainer reads a PR in a minute, between other things. Text that says "the bar
shows tab 1 but the desktop is empty" makes them build the picture in their head, and
many won't. A cropped screenshot of exactly that, next to one of the fixed build doing
the right thing, settles it before they reach the diff.

This skill is the workflow for getting there without leaking anything private and
without links that break later.

## When it applies

Use it for anything a person can see or time: UI, layout, focus and window behaviour,
a wrong value on screen, a picker that acts on the wrong item. Skip it for pure
refactors, dependency bumps or internal fixes with no visible effect, where pictures add
nothing.

## The workflow

### 1. Check what already exists

Before reproducing anything, look upstream so you build on what is there:

```bash
gh pr list -R <owner>/<repo> --state all -L 20
gh issue list -R <owner>/<repo> --state all -L 20
```

If an issue already describes the bug, the PR links it (`Fixes #N`) and reuses its
wording.

### 2. Reproduce, and capture "before" first

Capture the broken state **before** changing anything: fixing the code or tidying the
state destroys the evidence.

- Reproduce it the way the user does. If you cannot (for example you cannot click,
  only press keys), say so, and find a faithful substitute rather than a different
  test that passes.
- Take full-screen captures, then crop. On Wayland: `grim <file>`; X11: `import -window
  root <file>`; macOS: `screencapture -x <file>`.
- Record the facts next to each capture (the state the program reports, what was
  focused, which item was selected), so the caption is exact.
- Name files by scenario: `before-switch.png`, `before-super2.png`, `after-switch.png`.

**When a screenshot cannot show it.** Races, focus changes and timing bugs happen
between frames. Record the program's event stream instead and quote the lines that
matter, with timestamps. A short log like this is better evidence than any picture:

```
04:47:57.680  picker opens            (window A focused)
04:47:59.867  picker closes           (the click)
04:47:59.869  focus -> window B       <- focus-follows-mouse, 2 ms later
04:47:59.876  window B moved          <- the command read "the focused window"
```

Then compare the full state before and after the action (every window or record and
where it is), so you can say exactly what moved and what did not.

### 3. Crop and redact

A screenshot of a whole desktop is mostly noise, and often private: chats, mail,
customer data, other projects.

- Crop to the region that shows the problem (a bar, a sidebar, one dialog).
- Blur everything else that is visible but irrelevant, especially window contents.
  `scripts/crop-blur.sh` does both in one step.
- Look at every crop yourself before it goes anywhere. Confirm it shows what the caption
  will claim and that nothing readable leaks through the blur.
- For a demo of the fixed build, prefer a throwaway workspace with empty terminals or
  dummy data, so there is nothing to blur.

### 4. Get the images into the post

**Which way applies.** `gh --attach` uploads into the target repository, so it needs
**write access there**: it works on your own repos and ones you're a collaborator on,
but a PR or comment **from your fork into someone else's repository** fails with
"attaching files requires write access to the repository". For those, use the assets
branch below. Check before writing the body: `gh repo view <owner>/<repo> --json
viewerPermission` (`WRITE`, `MAINTAIN` or `ADMIN` means attach works).

**Default, where you have write access: GitHub's own attachments, through `gh --attach`** (gh 2.105 and later; check with `gh pr create --help |
grep attach`). `gh pr create`, `gh issue create`, `gh pr comment`, `gh issue comment`
and `gh pr edit` upload images and videos to GitHub's own asset storage:

```bash
gh pr create --title "..." --body-file pr.md \
  --attach './before-switch.png#The bar says tab 1, the desktop is empty' \
  --attach './after-switch.png#After: the tab's windows show'
```

- Reference each image in the body where it belongs, as `![caption](./before-switch.png)`
  (paths relative to the `--body-file`); gh rewrites those references to the uploaded
  asset. An attachment the body doesn't reference is appended at the end.
- Alt text goes after `#` in the `--attach` path; a reference already in the body keeps
  its own. Up to 50 files per command.
- If some uploads fail, the PR is still created with the rest and gh exits non-zero:
  check the printed URL and the page.

**Otherwise (a PR from a fork into another owner's repo, or gh older than 2.105): an assets branch of your fork.** Never use a third-party image host. Push the images to a
dedicated branch of **your fork** (for example `issue-assets`), not to the PR branch, so
the PR diff stays code only, and link them by a **commit-pinned** raw URL:
`https://raw.githubusercontent.com/<you>/<repo>/<commit-sha>/<path>.png`. A branch URL
breaks when the branch moves; a commit URL does not. Never delete that branch later:
merged PRs and closed issues keep pointing at it. `scripts/assets-branch-fallback.sh` does this and
checks each link returns HTTP 200.

### 5. Capture "after"

With the fix built and running, capture the **same views** as "before", in the same
order, cropped the same way. The reviewer should be able to read the pair left to right
without explanation. If the fix was verified on a deliberately broken throwaway setup,
say how it was broken (one line), so the "after" isn't mistaken for a lucky state.

### 6. Write the description around the pictures

Structure that works:

1. **One paragraph of cause.** What actually goes wrong, in plain words, with the one
   technical fact that explains it.
2. **What it looked like.** Each "before" image with a one-line caption above it saying
   what to notice: "The bar says tab 1, the desktop is empty."
3. **The fix.** Short bullets by area (which helper, which paths now use it), and why
   this approach over the obvious alternative if there was one.
4. **After.** The matching images with captions.
5. **Tests.** The commands run and their result lines, and which new tests fail without
   the fix.
6. **Related.** Linked issues or PRs, and anything this deliberately leaves alone.

Captions carry the meaning; the images prove it. Alt text should say the same thing as
the caption, so the PR still reads in an email notification or a screen reader.

Write it in the voice of the account that posts it: if it goes up under a person's
account, write in the first person as them. Follow the repository's own rules for
commit messages and attribution.

### 7. Check before you send

- [ ] Every image renders: no failed `--attach` upload, or every assets-branch URL returns 200.
- [ ] Every image is cropped, blurred where needed, and looked at by eye.
- [ ] Each "before" has a matching "after", or the description says why not.
- [ ] Captions state what to notice, not just "screenshot".
- [ ] Test commands and results are real output from this branch.
- [ ] No private paths, hostnames, names or chat content anywhere in text or images.

After opening, open the PR page once and confirm the images render.

## Pitfalls

- **Synthetic input that does something else.** Faking a modifier key from a script can
  trigger the desktop's own shortcuts (a tapped Super key can open a launcher or menu).
  Prefer calling the action directly (the program's command line or IPC) over faking
  key presses, and send only plain keys when you must.
- **A test that cannot fail.** If the reproduction passes on the old build, it is not
  reproducing the bug. Show the old build failing before trusting the new one passing.
- **Cleaning up first.** Repairing the user's broken state before capturing it loses
  the evidence. Capture, then repair.
- **Moving the user's things.** Demonstrate on throwaway workspaces, windows or data.
  Never rearrange the user's real setup to get a nicer picture.
- **Branch URLs.** `.../raw/<branch>/...` changes when the branch does. Pin to the commit.

## Scripts

- `scripts/crop-blur.sh <in.png> <out.png> <WxH+X+Y crop> [<WxH+X+Y keep-sharp>]`:
  crop to a region; with a second geometry, keep only that sub-region sharp and blur
  the rest of the crop. Needs ImageMagick 7 (`magick`).
- `scripts/assets-branch-fallback.sh <owner/repo> <branch> <subdir> <image>...`: when `gh --attach` can't
  be used (no write access to the target repo, or an old gh). Push images to an
  assets branch of your fork in a temporary clone, print commit-pinned raw URLs as
  Markdown, and check each returns 200. Needs `git` and `curl`, with push access
  through your usual credentials.
