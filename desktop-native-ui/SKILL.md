---
name: desktop-native-ui
description: Build calm, uncluttered, native-quality desktop applications across Avalonia UI, Rust (GPUI or Tauri), SwiftUI, and cross-platform toolkits. Enforces Apple HIG discipline, semantic design tokens, independent light and dark modes, keyboard-first interaction, clean Avalonia and Rust architecture, and a pre-delivery review checklist. Use when designing, building, refactoring, or reviewing a desktop app UI, window layout, settings dialog, theme tokens, or interaction model.
version: 1.0.0
author: McoreD
license: MIT

metadata:
  hermes:
    tags: [desktop, ui, design, native, avalonia, rust, gpui, tauri, swiftui, hig, accessibility, theme-tokens, keyboard-shortcuts, ux]
    related_skills: [pr-visual-evidence]
---

# Desktop Native UI Design

Build calm, uncluttered, native-quality desktop applications across Avalonia UI, Rust (GPUI or Tauri), SwiftUI, and cross-platform toolkits. Act as both a strict Apple Human Interface Guidelines reviewer and a lead studio designer. Keep the interface faithful to desktop conventions while removing every control that does not earn user attention.

## 1. Core Philosophy

- **System tool, not a website.** Appear when needed and get out of the way immediately after.
- **Purpose and restraint.** Every button, badge, and panel costs attention. Cut everything that does not serve the primary task of the current window.
- **Progressive disclosure.** Hide secondary filters, inspectors, and bulk toolbars until relevant content exists or an item is selected.
- **Hierarchy through space and contrast.** Rely on alignment, order, and clear visual grouping rather than borders or dense button rows.

## 2. Preflight Design Plan

Define these five items before writing UI code:

1. **Archetype:** Sidebar window, single-window document, menu bar utility, or quick capture panel.
2. **Information architecture:** Sidebar navigation with at most two levels. Omit the sidebar if navigation is minimal.
3. **Command map:** Every primary action mapped to its menu location, context menu, and keyboard shortcut.
4. **Empty states:** Clear, helpful states before data exists, with one focused action.
5. **Target feeling:** One guiding mood (calm, fast, or confident) plus one signature visual detail so the app avoids generic defaults.

## 3. Window Chrome and Layout

- **Uncluttered title bar.** Keep roughly the top 50px clean and draggable. Integrate window controls smoothly.
- **Desktop density.** Size standard controls to 22 to 28pt tall rather than oversized 44pt touch targets. Use 13px body text as the desktop baseline.
- **Resizable regions.** Support persistent navigation, resizable split panels, and responsive layouts tested at 800px, 1280px, and 1920px widths.
- **Settings window.** Open via Command+Comma or Control+Comma. Organise into tabs with one clean grouped form per tab sized to its content.
- **State restoration.** Restore window position, active selection, and scroll position on relaunch. Never nag on quit unless unsaved typed work would be lost.

## 4. Visual System and Tokens

- **Tokens before literals.** Never scatter raw hex or RGB values across views. Define semantic tokens (`surface`, `elevated surface`, `primary text`, `secondary text`, `tertiary text`, `border`, `accent`, `danger`) in a central theme dictionary such as `Resources/Tokens.axaml` or a theme struct.
- **Independent light and dark modes.** Never invert colours blindly. Dark mode requires wider contrast separation between background elevation levels. Default to the operating system theme preference.
- **Spacing and radii.** Follow a strict 4px and 8px spacing scale. Use restrained radii (10px windows, 8px cards, 6px buttons, 4px inputs) and subtle layered shadows with 0.5px edge definition instead of heavy drop shadows.
- **Single theme and icon family.** Choose one base theme and one vector icon family per application. Never mix competing design systems or use emoji as interface icons.

## 5. Interaction and Native Feel

- **Keyboard first.** Every primary action needs a keyboard shortcut with immediate visual feedback. Return triggers the default action, Escape cancels or dismisses the topmost overlay and restores focus to its trigger, Delete removes, Space previews, and arrows navigate.
- **Context menus and entry points.** Attach context menus to every actionable item and hide inapplicable commands. Support prominent search or a command palette, plus native drag and drop both into and out of the app.
- **Optimistic UI and Undo.** Complete actions immediately and offer Undo for destructive or bulk changes instead of blocking spinners or repetitive confirmation dialogs.
- **Button versus link.** Use a button (ghost or outline for quiet actions) for every in-app command. Reserve links strictly for external URLs and email addresses.
- **Explicit states.** Style hover, focus, pressed, selected, disabled, loading, validation, and danger states distinctly. Never strip focus rings.
- **Motion.** Use subtle 150ms fast and 250ms normal transitions. Respect operating system reduced motion and reduced transparency settings.

## 6. Clear Interface Copy

- **Name the exact object and verb.** Write "Delete Roadmap?" with a "Delete" button rather than "Are you sure?" with "OK".
- **Label every icon-only button** for accessibility and tooltips.

## 7. Clean Architecture Rules (Avalonia and Rust)

- **Flat markup.** Prefer semantic containers and reusable components over deeply nested grids and stack panels.
- **Shared styles.** Extract repeated visual properties into shared styles or theme components rather than duplicating inline attributes.
- **Minimal UI glue.** Use dynamic theme resources, ViewModel state, and interaction behaviours instead of bloated code-behind or trivial value converters.

## 8. Pre-Delivery Review Checklist

1. Can any button, toolbar item, or border be removed without losing core functionality?
2. Does every view work seamlessly in both light and dark modes using semantic tokens only?
3. Are all primary workflows operable by keyboard alone with visible focus indicators and 4.5:1 text contrast?
4. Does Escape close the topmost dialog or popover and return focus cleanly?
5. Are destructive actions reversible via Undo or confirmed with specific object and verb copy?
6. Does the layout survive resizing cleanly across compact and wide desktop windows?
