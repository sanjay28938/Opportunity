# OpportunityAI Design System

The official design system, component guidelines, and visual specifications for the **OpportunityAI** educational platform.

---

## 1. Core Principles

1. **Universal Bright Light Theme**
   - Clean white (`#ffffff`) and subtle light slate (`#f8fafc`) canvas surfaces.
   - Zero dark mode or black surface backgrounds for general application pages.
   - Code containers and syntax blocks are rendered on bright light surfaces (`bg-slate-50 border border-slate-200 text-slate-800 font-mono`).

2. **Professional & Purpose-Built for Higher Education**
   - Clean, serious, campus-ready appearance designed for students, faculty, and recruiters.
   - Avoid generic AI aesthetic clichés: no neon purple/cyan glowing blobs, no gradient text, no animated pulsing outlines, and no decorative emojis.

3. **Standardized Semantic Icons**
   - Use Lucide React icons (`lucide-react`) exclusively for interactive controls, status indicators, and navigation.
   - **Zero decorative emojis** in application UI chrome, buttons, headers, or alerts.
   - *Content Preservation Rule*: Emojis within authored educational diagrams (e.g. visualizers, code comments, student code submissions) remain strictly preserved.

4. **Accessible & Non-Destructive State**
   - Native browser dialogs (`window.alert()`, `window.confirm()`, `window.prompt()`) are forbidden.
   - Replace native alerts with accessible in-app `AlertBanner` components.
   - Replace native confirms with accessible in-app `ConfirmModal` dialogs.
   - Failed API requests must **never** clear or reset student form inputs, quiz selections, coding submissions, or reflections.

---

## 2. Color System & Semantic Palettes

### Primary & Semantic Tokens

| Palette | Tailwind Base | Use Case |
| :--- | :--- | :--- |
| **Brand (Indigo)** | `indigo-50` / `indigo-600` / `indigo-700` | Primary action buttons, active tabs, brand accents, active focus rings |
| **Curriculum (Blue)** | `blue-50` / `blue-600` / `blue-700` | 26-week curriculum modules, daily learning objectives, theory drill badges |
| **Diagnostic (Teal)** | `teal-50` / `teal-600` / `teal-700` | Placement diagnostics, college cohorts, campus administration |
| **Success (Emerald)** | `emerald-50` / `emerald-600` / `emerald-700` | Completed tasks, passed checkpoint exams, high readiness indicators |
| **Alert / Warning (Amber)**| `amber-50` / `amber-600` / `amber-800` | Locked gates, time warnings, review notices, draft policy disclaimers |
| **Critical / Danger (Rose)**| `rose-50` / `rose-600` / `rose-700` | Irreversible deletion, exam lockout, failed criteria, error banners |
| **Neutrals (Slate)** | `slate-50` to `slate-900` | Canvas backgrounds (`slate-50`), cards (`white`), borders (`slate-200/80`), text (`slate-900` / `slate-600`) |

---

## 3. Typography & Spacing Hierarchy

### Typography Scale
- **Display / H1**: `text-2xl sm:text-3xl lg:text-4xl font-extrabold text-slate-900 tracking-tight`
- **Section Title / H2**: `text-xl sm:text-2xl font-bold text-slate-900 tracking-tight`
- **Card Title / H3**: `text-lg sm:text-xl font-bold text-slate-900`
- **Subheadings / H4**: `text-base font-bold text-slate-900`
- **Body Text**: `text-sm text-slate-600 leading-relaxed`
- **Captions & Metadata**: `text-xs text-slate-500`
- **Code & Monospace**: `font-mono text-xs text-slate-800`

### Spacing & Layout
- **Page Container**: `max-w-7xl mx-auto px-4 sm:px-6 lg:px-8` (hub pages) or `max-w-4xl mx-auto px-4 sm:px-6` (focused workflows).
- **Card Padding**: `p-6 sm:p-8` (standard) or `p-4 sm:p-5` (compact).
- **Responsive Breakpoints**:
  - `390px`: Mobile smartphone (vertical stacked actions, single-column grids)
  - `768px`: Tablet portrait / small screen (`sm:` breakpoint)
  - `1024px`: Laptop / tablet landscape (`lg:` breakpoint)
  - `1440px`: Desktop widescreen

---

## 4. Reusable UI Components Reference

All reusable components are located in `frontend/src/components/ui/`.

### 1. Button (`Button.tsx`)

Standardized button component supporting 5 variants, 3 sizes, loading state, and icon slots.

```tsx
import { Button } from "@/components/ui/Button";
import { ArrowRight, Trash2 } from "lucide-react";

// Primary action
<Button variant="primary" size="md" rightIcon={<ArrowRight className="w-4 h-4" />}>
  Continue to Next Day
</Button>

// Secondary / Cancel
<Button variant="secondary" size="md">
  Cancel
</Button>

// Destructive
<Button variant="danger" size="sm" leftIcon={<Trash2 className="w-3.5 h-3.5" />}>
  Delete Account
</Button>

// Loading state (automatically disables and renders spinner)
<Button variant="primary" isLoading={isSubmitting}>
  Submitting Code...
</Button>
```

### 2. Card (`Card.tsx`)

Standardized container with subcomponent composition for headers, titles, descriptions, content, and footers.

```tsx
import {
  Card,
  CardHeader,
  CardTitle,
  CardDescription,
  CardContent,
  CardFooter,
} from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";

<Card variant="default">
  <CardHeader>
    <CardTitle>Daily Theory Verification</CardTitle>
    <CardDescription>Verify core mental models before starting hands-on code.</CardDescription>
  </CardHeader>
  <CardContent>
    <p className="text-sm text-slate-700">Explain why immutability is preferred in concurrent data pipelines.</p>
  </CardContent>
  <CardFooter>
    <Button variant="secondary" size="sm">Review Syllabus</Button>
    <Button variant="primary" size="sm">Submit Drill</Button>
  </CardFooter>
</Card>
```

### 3. Badge (`Badge.tsx`)

Semantic status pill badge with optional Lucide icon support.

```tsx
import { Badge } from "@/components/ui/Badge";
import { Check, Lock, Zap } from "lucide-react";

<Badge variant="success" icon={<Check className="w-3.5 h-3.5 text-emerald-600" />}>
  Completed
</Badge>

<Badge variant="warning" icon={<Lock className="w-3.5 h-3.5 text-amber-600" />}>
  Phase Locked
</Badge>

<Badge variant="brand" icon={<Zap className="w-3.5 h-3.5 text-indigo-600" />}>
  Active Track
</Badge>
```

### 4. Input & Textarea (`Input.tsx`)

Accessible form controls with label association, validation error messages, helper text, and left/right icon slots.

```tsx
import { Input, Textarea } from "@/components/ui/Input";
import { Search, Mail } from "lucide-react";

<Input
  label="College Email"
  type="email"
  required
  placeholder="student@college.edu.in"
  leftIcon={<Mail className="w-4 h-4" />}
  error={emailError}
/>

<Textarea
  label="Conceptual Explanation"
  required
  rows={4}
  placeholder="Summarize the core takeaway in your own words..."
  helperText="Submitting records your daily progress."
/>
```

### 5. AlertBanner (`AlertBanner.tsx`)

Non-destructive notification banner replacing `alert()`. Does not auto-dismiss critical errors.

```tsx
import { AlertBanner } from "@/components/ui/AlertBanner";

{errorMessage && (
  <AlertBanner
    variant="error"
    title="Submission Failed"
    onDismiss={() => setErrorMessage(null)}
  >
    {errorMessage}
  </AlertBanner>
)}
```

### 6. ConfirmModal (`ConfirmModal.tsx`)

Accessible in-app confirmation dialog replacing `window.confirm()`. Escape and backdrop clicks cancel safely and never confirm.

```tsx
import { ConfirmModal } from "@/components/ui/ConfirmModal";

<ConfirmModal
  isOpen={showDeleteModal}
  onClose={() => setShowDeleteModal(false)}
  onConfirm={handleDeleteAccount}
  intent="danger"
  title="Permanently Delete Account?"
  description="This will erase all student roadmaps, exam scores, and profile data immediately."
  confirmLabel="Permanently Delete"
  requiredConfirmationText="DELETE"
  isLoading={isDeleting}
/>
```

### 7. CodeContainer (`CodeContainer.tsx`)

Light-theme syntax display container with optional filename, language badge, and clipboard copy action.

```tsx
import { CodeContainer } from "@/components/ui/CodeContainer";

<CodeContainer
  filename="solution.py"
  language="python"
  code={`def two_sum(nums, target):\n    seen = {}\n    for i, n in enumerate(nums):\n        if target - n in seen:\n            return [seen[target - n], i]\n        seen[n] = i`}
/>
```

---

## 5. Development Guidelines for Future Pages

1. **Always Reuse Primitives**: Never invent one-off styled buttons, ad-hoc modal overlays, or hardcoded error boxes when a design system component is available.
2. **Preserve Native Accessibility**: Ensure inputs have associated labels, modals trap focus properly, and buttons indicate loading states.
3. **No Dark Mode Overrides**: Do not add dark mode utility classes (`bg-slate-900`, `bg-black`, `text-slate-100`) to page containers or cards.
4. **No Native Browser Dialogs**: Never call `alert()`, `confirm()`, or `prompt()`.
