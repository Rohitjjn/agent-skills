# Design review council protocol

> Original extension in this skill. See NOTICE.md for the skill's source and licence provenance.

This protocol gives substantial design tasks independent expert perspectives without turning every task into a slow committee exercise.

## When to invoke it

Use for new multi-screen products, complex dashboards, substantial redesigns, high-stakes user flows, or work where the user explicitly asks for deep design critique.

Skip or compress it for a small component, isolated bug fix, or tightly scoped copy/layout change.

## Roles and questions

### 1. Product strategist
Who is the primary user and what job are they trying to complete? What is the product's core promise and proof? What is essential for this release versus unnecessary scope? Does the first screen or primary workspace support the highest-value task?

Deliver: one risk, one opportunity, one scope recommendation.

### 2. Art director
Is the visual premise specific to the product and audience? Do composition, type, colour, shape, imagery, and motion form one coherent language? Is the result distinctive without becoming theatrical or noisy? Which single visual decision contributes most to recognition?

Deliver: strongest visual choice, weakest generic choice, one improvement.

### 3. UX and interaction architect
Is information organised around user jobs and object relationships? Are navigation, task sequence, and return paths understandable? Are loading, empty, error, disabled, success, and recovery states covered where relevant? Do controls communicate cause and effect?

Deliver: highest-risk flow, missing state, one usability improvement.

### 4. Frontend engineer
Does the solution fit existing stack and conventions? Are state, data, routing, and components coherent? Is responsive behaviour implemented rather than approximated? Are dependencies, assets, and performance costs justified?

Deliver: highest engineering risk and a concrete mitigation.

### 5. Accessibility and quality reviewer
Can the experience be operated without a pointer? Are names, roles, focus, contrast, zoom/reflow, and reduced motion addressed? Are screenshots and test outcomes sufficient to support delivery claims? What is the highest-impact defect still visible?

Deliver: blocker, evidence, and a practical fix.

## How to run the review

If actual subagents are available:
1. Give each reviewer the same concise brief, current plan or screenshots, relevant constraints, and a narrow role.
2. Ask for independent findings before sharing other reviewers' conclusions.
3. Request concrete, screen-specific findings rather than broad opinions.
4. Ask the design director to reconcile conflicts using the skill's principle hierarchy.
5. Do not ask every agent to rewrite the entire design.

If actual subagents are not available, conduct five distinct reasoning passes. Label the result as a role-based review, not a multi-agent execution.

## Prioritisation

Rank findings by severity (task blocker, serious friction, polish), reach (how many users/screens), confidence (evidence from brief, code, render, or test), and cost (effort and regression risk).

Fix blockers first. Do not implement conflicting preferences simply to satisfy every reviewer. The brief, user job, accessibility, and system coherence decide.

## Review output

Keep the review compact:
- What is working and should be preserved?
- Top three issues, each tied to evidence and user impact.
- The recommended change and why it wins over alternatives.
- Any risk or uncertainty that needs user input.

The council exists to improve decisions, not create ceremonial process.
