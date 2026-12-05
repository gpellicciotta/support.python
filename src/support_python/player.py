"""Render recorded CLI, REST, and browser sessions as a self-contained offline HTML player."""

from __future__ import annotations

from base64 import b64encode
from datetime import datetime, timezone
from html import escape
import json
from pathlib import Path
import re
from typing import Any, Optional

from .dates import format_datetime
from .files import atomic_write_text

__all__ = ["render_recording", "render_recording_file"]

_HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__PAGE_TITLE__</title>
<style>
:root {
  /* Primitive tokens */
  --primitive-slate-50: #f8fafc;
  --primitive-slate-100: #f1f5f9;
  --primitive-slate-200: #e2e8f0;
  --primitive-slate-300: #cbd5e1;
  --primitive-slate-500: #64748b;
  --primitive-slate-600: #475569;
  --primitive-slate-700: #334155;
  --primitive-slate-800: #1e293b;
  --primitive-slate-900: #0f172a;
  --primitive-slate-950: #0b1120;
  --primitive-white: #ffffff;
  --primitive-blue-100: #dbeafe;
  --primitive-blue-400: #60a5fa;
  --primitive-blue-700: #1d4ed8;
  --primitive-blue-950: #172554;
  --primitive-green-100: #dcfce7;
  --primitive-green-400: #4ade80;
  --primitive-green-800: #166534;
  --primitive-green-950: #052e16;
  --primitive-amber-100: #fef3c7;
  --primitive-amber-400: #fbbf24;
  --primitive-amber-800: #92400e;
  --primitive-amber-950: #451a03;
  --primitive-red-100: #fee2e2;
  --primitive-red-400: #f87171;
  --primitive-red-800: #991b1b;
  --primitive-red-950: #450a0a;
  --primitive-font-sans: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  --primitive-font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  --primitive-space-1: 0.25rem;
  --primitive-space-2: 0.5rem;
  --primitive-space-3: 0.75rem;
  --primitive-space-4: 1rem;
  --primitive-space-6: 1.5rem;
  --primitive-radius-sm: 0.375rem;
  --primitive-radius-md: 0.625rem;
  --primitive-radius-lg: 0.875rem;
  --primitive-shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.08);
  --primitive-shadow-md: 0 4px 12px rgba(15, 23, 42, 0.12);

  /* Semantic tokens (light default) */
  --color-bg: var(--primitive-slate-50);
  --color-surface: var(--primitive-white);
  --color-surface-alt: var(--primitive-slate-100);
  --color-text: var(--primitive-slate-900);
  --color-text-muted: var(--primitive-slate-600);
  --color-border: var(--primitive-slate-300);
  --color-accent: var(--primitive-blue-700);
  --color-accent-contrast: var(--primitive-white);
  --color-accent-subtle: var(--primitive-blue-100);
  --color-success-text: var(--primitive-green-800);
  --color-success-bg: var(--primitive-green-100);
  --color-warning-text: var(--primitive-amber-800);
  --color-warning-bg: var(--primitive-amber-100);
  --color-danger-text: var(--primitive-red-800);
  --color-danger-bg: var(--primitive-red-100);
  --color-terminal-bg: var(--primitive-slate-900);
  --color-terminal-text: var(--primitive-slate-50);
  --color-terminal-muted: var(--primitive-slate-300);
  --color-focus: var(--primitive-blue-700);
  --font-sans: var(--primitive-font-sans);
  --font-mono: var(--primitive-font-mono);
  --space-xs: var(--primitive-space-1);
  --space-sm: var(--primitive-space-2);
  --space-md: var(--primitive-space-3);
  --space-lg: var(--primitive-space-4);
  --space-xl: var(--primitive-space-6);
  --radius-sm: var(--primitive-radius-sm);
  --radius-md: var(--primitive-radius-md);
  --radius-lg: var(--primitive-radius-lg);
  --shadow-sm: var(--primitive-shadow-sm);
  --shadow-md: var(--primitive-shadow-md);
}

@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --color-bg: var(--primitive-slate-950);
    --color-surface: var(--primitive-slate-900);
    --color-surface-alt: var(--primitive-slate-800);
    --color-text: var(--primitive-slate-50);
    --color-text-muted: var(--primitive-slate-300);
    --color-border: var(--primitive-slate-700);
    --color-accent: var(--primitive-blue-400);
    --color-accent-contrast: var(--primitive-slate-950);
    --color-accent-subtle: var(--primitive-blue-950);
    --color-success-text: var(--primitive-green-400);
    --color-success-bg: var(--primitive-green-950);
    --color-warning-text: var(--primitive-amber-400);
    --color-warning-bg: var(--primitive-amber-950);
    --color-danger-text: var(--primitive-red-400);
    --color-danger-bg: var(--primitive-red-950);
    --color-focus: var(--primitive-blue-400);
  }
}

:root[data-theme="dark"] {
  --color-bg: var(--primitive-slate-950);
  --color-surface: var(--primitive-slate-900);
  --color-surface-alt: var(--primitive-slate-800);
  --color-text: var(--primitive-slate-50);
  --color-text-muted: var(--primitive-slate-300);
  --color-border: var(--primitive-slate-700);
  --color-accent: var(--primitive-blue-400);
  --color-accent-contrast: var(--primitive-slate-950);
  --color-accent-subtle: var(--primitive-blue-950);
  --color-success-text: var(--primitive-green-400);
  --color-success-bg: var(--primitive-green-950);
  --color-warning-text: var(--primitive-amber-400);
  --color-warning-bg: var(--primitive-amber-950);
  --color-danger-text: var(--primitive-red-400);
  --color-danger-bg: var(--primitive-red-950);
  --color-focus: var(--primitive-blue-400);
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    transition: none !important;
    animation: none !important;
  }
}

*, *::before, *::after {
  box-sizing: border-box;
}

body {
  margin: 0;
  font-family: var(--font-sans);
  background: var(--color-bg);
  color: var(--color-text);
  line-height: 1.5;
}

button, select, input {
  font: inherit;
  color: inherit;
}

:focus-visible {
  outline: 3px solid var(--color-focus);
  outline-offset: 2px;
}

.app-shell {
  max-width: 1400px;
  margin: 0 auto;
  padding: var(--space-lg);
  display: flex;
  flex-direction: column;
  gap: var(--space-lg);
}

.topbar {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  padding: var(--space-lg);
  box-shadow: var(--shadow-sm);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-md);
}

.title-group {
  display: flex;
  flex-direction: column;
  gap: var(--space-xs);
  min-width: 0;
}

.title-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-sm);
}

.title-row h1 {
  margin: 0;
  font-size: 1.25rem;
  word-break: break-word;
}

.meta-line {
  font-size: 0.875rem;
  color: var(--color-text-muted);
}

.badge {
  display: inline-flex;
  align-items: center;
  padding: 0.125rem var(--space-sm);
  border-radius: var(--radius-sm);
  font-size: 0.75rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  background: var(--color-surface-alt);
  color: var(--color-text);
  border: 1px solid var(--color-border);
}

.badge-pass {
  background: var(--color-success-bg);
  color: var(--color-success-text);
  border-color: var(--color-success-text);
}

.badge-fail {
  background: var(--color-danger-bg);
  color: var(--color-danger-text);
  border-color: var(--color-danger-text);
}

.badge-warn {
  background: var(--color-warning-bg);
  color: var(--color-warning-text);
  border-color: var(--color-warning-text);
}

.badge-accent {
  background: var(--color-accent-subtle);
  color: var(--color-accent);
  border-color: var(--color-accent);
}

.theme-switch {
  display: inline-flex;
  flex-wrap: wrap;
  gap: var(--space-xs);
}

.btn {
  min-height: 44px;
  min-width: 44px;
  padding: var(--space-xs) var(--space-md);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  background: var(--color-surface-alt);
  color: var(--color-text);
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-xs);
  font-weight: 600;
}

.btn:hover:not(:disabled) {
  border-color: var(--color-accent);
}

.btn:active:not(:disabled) {
  transform: translateY(1px);
}

.btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-primary {
  background: var(--color-accent);
  color: var(--color-accent-contrast);
  border-color: var(--color-accent);
}

.btn[aria-pressed="true"] {
  background: var(--color-accent);
  color: var(--color-accent-contrast);
  border-color: var(--color-accent);
}

.caption-bar {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-left: 4px solid var(--color-accent);
  border-radius: var(--radius-md);
  padding: var(--space-md) var(--space-lg);
  box-shadow: var(--shadow-sm);
  display: flex;
  flex-direction: column;
  gap: var(--space-xs);
}

.caption-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-sm);
  font-size: 0.875rem;
  color: var(--color-text-muted);
}

.caption-text {
  margin: 0;
  font-size: 1.0625rem;
  font-weight: 600;
}

.error-banner {
  margin: 0;
  padding: var(--space-sm) var(--space-md);
  border-radius: var(--radius-sm);
  background: var(--color-danger-bg);
  color: var(--color-danger-text);
  font-size: 0.875rem;
  font-weight: 600;
}

.gap-card {
  background: var(--color-warning-bg);
  color: var(--color-warning-text);
  border: 1px solid var(--color-warning-text);
  border-radius: var(--radius-md);
  padding: var(--space-md) var(--space-lg);
  display: flex;
  flex-direction: column;
  gap: var(--space-sm);
}

.gap-card[hidden] {
  display: none;
}

.workspace {
  display: grid;
  grid-template-columns: 1fr;
  gap: var(--space-lg);
}

@media (min-width: 900px) {
  .workspace {
    grid-template-columns: minmax(0, 2fr) minmax(280px, 1fr);
    align-items: start;
  }
}

.stage-column {
  display: flex;
  flex-direction: column;
  gap: var(--space-lg);
  min-width: 0;
}

.panel {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  padding: var(--space-lg);
  box-shadow: var(--shadow-sm);
  min-width: 0;
}

.panel[hidden] {
  display: none;
}

.panel-header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-sm);
  margin-bottom: var(--space-md);
}

.panel-header h2 {
  margin: 0;
  font-size: 1rem;
}

.terminal-frame {
  max-height: 60vh;
  overflow-y: auto;
  background: var(--color-terminal-bg);
  color: var(--color-terminal-text);
  border-radius: var(--radius-md);
  padding: var(--space-lg);
  font-family: var(--font-mono);
  font-size: 0.875rem;
  overflow-x: auto;
  min-height: 220px;
}

.terminal-pre {
  margin: 0;
  min-height: 1.5em;
  white-space: pre-wrap;
  word-break: break-word;
}

.terminal-history {
  white-space: pre-wrap;
  word-break: break-word;
  color: var(--color-terminal-muted);
  border-bottom: 1px solid var(--color-border);
  padding-bottom: var(--space-sm);
  margin-bottom: var(--space-sm);
}

.rest-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: var(--space-md);
}

.rest-card {
  background: var(--color-surface-alt);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: var(--space-md);
  display: flex;
  flex-direction: column;
  gap: var(--space-sm);
  min-width: 0;
}

.rest-card h3 {
  margin: 0;
  font-size: 0.9375rem;
}

.progress-track {
  width: 100%;
  height: 10px;
  border-radius: var(--radius-sm);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: var(--color-accent);
  width: 0%;
  transition: width 100ms linear;
}

.code-block {
  margin: 0;
  padding: var(--space-sm);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  font-family: var(--font-mono);
  font-size: 0.8125rem;
  overflow-x: auto;
  white-space: pre-wrap;
  word-break: break-word;
}

.headers-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.8125rem;
  font-family: var(--font-mono);
}

.headers-table th, .headers-table td {
  text-align: left;
  padding: var(--space-xs) var(--space-sm);
  border-bottom: 1px solid var(--color-border);
  word-break: break-word;
}

.headers-table th {
  white-space: nowrap;
  word-break: normal;
  vertical-align: top;
}

.request-line {
  font-weight: 600;
}

.video-box {
  width: 100%;
  background: var(--color-terminal-bg);
  color: var(--color-terminal-text);
  border-radius: var(--radius-md);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 200px;
}

.video-box video {
  width: 100%;
  max-height: 440px;
  display: block;
}




.controls-bar {
  position: sticky;
  top: 0;
  z-index: 10;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  padding: var(--space-sm) var(--space-md);
  box-shadow: var(--shadow-sm);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-md);
}

.controls-bar .timeline-row {
  flex: 1 1 320px;
}

.timeline-row {
  display: flex;
  align-items: center;
  gap: var(--space-md);
}

.timeline-row input[type="range"] {
  flex: 1;
  min-height: 44px;
  accent-color: var(--color-accent);
}

.time-readout {
  font-family: var(--font-mono);
  font-size: 0.875rem;
  color: var(--color-text-muted);
  white-space: nowrap;
}

.transport-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: flex-end;
  gap: var(--space-sm);
}

.speed-label {
  display: inline-flex;
  align-items: center;
  gap: var(--space-xs);
  font-size: 0.875rem;
  font-weight: 600;
}

.speed-select {
  min-height: 44px;
  padding: var(--space-xs) var(--space-sm);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  background: var(--color-surface-alt);
}

.chapters-panel {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  padding: var(--space-lg);
  box-shadow: var(--shadow-sm);
  min-width: 0;
}

.chapters-panel h2 {
  margin: 0 0 var(--space-md) 0;
  font-size: 1rem;
}

.chapter-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: var(--space-xs);
}

.chapter-btn {
  width: 100%;
  min-height: 44px;
  text-align: left;
  padding: var(--space-sm) var(--space-md);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  background: var(--color-surface-alt);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-sm);
}

.chapter-btn[aria-current="step"] {
  border-color: var(--color-accent);
  background: var(--color-accent-subtle);
}

.chapter-main {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  min-width: 0;
}

.chapter-title {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-weight: 600;
  font-size: 0.875rem;
}

.chapter-time {
  font-family: var(--font-mono);
  font-size: 0.75rem;
  color: var(--color-text-muted);
  flex-shrink: 0;
}

.shortcuts-details {
  font-size: 0.875rem;
  color: var(--color-text-muted);
}

.shortcuts-details summary {
  cursor: pointer;
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  font-weight: 600;
}

.shortcuts-list {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-sm) var(--space-lg);
  margin: var(--space-sm) 0 0 0;
  padding: 0;
  list-style: none;
}

kbd {
  display: inline-block;
  padding: 0.125rem 0.375rem;
  font-family: var(--font-mono);
  font-size: 0.75rem;
  background: var(--color-surface-alt);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
}
</style>
</head>
<body>
<div class="app-shell">
  <header class="topbar">
    <div class="title-group">
      <div class="title-row">
        <h1 id="recording-title">__PAGE_TITLE__</h1>
        <span id="overall-badge" class="badge"></span>
      </div>
      <div id="recording-meta" class="meta-line"></div>
    </div>
    <div class="theme-switch" role="group" aria-label="Color theme">
      <button type="button" class="btn" data-theme-choice="system" aria-pressed="true">System</button>
      <button type="button" class="btn" data-theme-choice="light" aria-pressed="false">Light</button>
      <button type="button" class="btn" data-theme-choice="dark" aria-pressed="false">Dark</button>
    </div>
  </header>

    <section class="controls-bar" aria-label="Playback controls">
      <div class="timeline-row">
        <input id="timeline-range" type="range" min="0" max="1" step="0.01" value="0" aria-label="Playback timeline">
        <span id="time-readout" class="time-readout">0.0s / 0.0s</span>
      </div>
      <div class="transport-row">
        <button id="btn-back" type="button" class="btn" aria-keyshortcuts="p ArrowLeft">Back</button>
        <button id="btn-play" type="button" class="btn btn-primary" aria-pressed="false" aria-keyshortcuts="Space k">Play</button>
        <button id="btn-step" type="button" class="btn" aria-keyshortcuts="n ArrowRight">Step</button>
        <label class="speed-label" for="speed-select">
          Speed
          <select id="speed-select" class="speed-select" aria-label="Playback speed">
            <option value="0.5" selected>0.5x</option>
            <option value="1">1x</option>
            <option value="1.5">1.5x</option>
            <option value="2">2x</option>
            <option value="4">4x</option>
          </select>
        </label>
      </div>
      </section>

  <section class="caption-bar" aria-label="Step narration" aria-live="polite">
    <div class="caption-header">
      <span id="caption-step-num" class="badge badge-accent"></span>
      <span id="caption-kind" class="badge"></span>
      <span id="caption-status" class="badge"></span>
      <strong id="caption-title"></strong>
    </div>
    <p id="narration-caption" class="caption-text"></p>
    <p id="step-error-banner" class="error-banner" hidden></p>
  </section>

  <section id="gap-card" class="gap-card" role="status" aria-live="polite" hidden>
    <strong id="gap-label">Waiting...</strong>
    <div class="progress-track" aria-hidden="true">
      <div id="gap-progress" class="progress-fill"></div>
    </div>
  </section>

  <main class="workspace">
    <div class="stage-column">
      <section id="cli-panel" class="panel" aria-label="CLI terminal output" hidden>
        <div class="panel-header">
          <h2>Terminal</h2>
          <span id="cli-exit-badge" class="badge"></span>
        </div>
        <div class="terminal-frame">
          <div id="terminal-history" class="terminal-history" hidden></div>
          <pre id="terminal-output" class="terminal-pre"></pre>
        </div>
      </section>

      <section id="rest-panel" class="panel" aria-label="REST request and response" hidden>
        <div class="panel-header">
          <h2>REST Exchange</h2>
          <span id="rest-status" class="badge"></span>
        </div>
        <div class="rest-grid">
          <div class="rest-card">
            <h3>Request</h3>
            <pre id="rest-request-line" class="code-block request-line"></pre>
            <pre id="rest-request-body" class="code-block" hidden></pre>
            <div id="rest-request-meta" class="meta-line"></div>
            <div class="progress-track" aria-label="Request progress">
              <div id="rest-progress" class="progress-fill"></div>
            </div>
            <div id="rest-progress-label" class="meta-line"></div>
          </div>
          <div class="rest-card">
            <h3>Response</h3>
            <p id="rest-response-wait" class="meta-line">Waiting for the response...</p>
            <div id="rest-response-content">
              <table class="headers-table" aria-label="Response headers">
                <tbody id="rest-headers-body"></tbody>
              </table>
              <pre id="rest-response-body" class="code-block"></pre>
            </div>
          </div>
        </div>
      </section>

      <section id="web-panel" class="panel" aria-label="Web browser recording" hidden>
        <div class="panel-header">
          <h2>Web Browser</h2>
          <span id="web-offset-badge" class="badge"></span>
        </div>
        <div id="video-container" class="video-box"></div>
        <pre id="web-output" class="code-block" hidden></pre>
      </section>

    </div>

    <aside class="chapters-panel" aria-label="Chapter list">
      <h2>Chapters</h2>
      <ol id="chapter-list" class="chapter-list"></ol>
      <details id="shortcuts-details" class="shortcuts-details">
          <summary>Keyboard shortcuts (?)</summary>
          <ul class="shortcuts-list">
            <li><kbd>Space</kbd> / <kbd>k</kbd> Play or Pause</li>
            <li><kbd>n</kbd> / <kbd>&rarr;</kbd> Step to next</li>
            <li><kbd>p</kbd> / <kbd>&larr;</kbd> Back to previous</li>
            <li><kbd>[</kbd> / <kbd>]</kbd> Slower or Faster</li>
            <li><kbd>Home</kbd> Jump to start</li>
            <li><kbd>t</kbd> Cycle theme</li>
          </ul>
        </details>
    </aside>
  </main>
</div>

<script id="recording-data" type="application/json">__RECORDING_JSON__</script>
<script>
(function () {
  "use strict";

  var data = JSON.parse(document.getElementById("recording-data").textContent);
  var steps = Array.isArray(data.steps) ? data.steps : [];
  var gaps = Array.isArray(data.gaps) ? data.gaps : [];

  function stepStart(step) {
    return typeof step["playback-offset"] === "number" ? step["playback-offset"] : (step.offset || 0);
  }

  function stepEnd(step) {
    return stepStart(step) + (typeof step.duration === "number" ? step.duration : 0);
  }

  var totalDuration = 0;
  steps.forEach(function (step) {
    if (stepEnd(step) > totalDuration) {
      totalDuration = stepEnd(step);
    }
  });
  gaps.forEach(function (gap) {
    var end = (gap["playback-offset"] || 0) + (gap["playback-duration"] || 0);
    if (end > totalDuration) {
      totalDuration = end;
    }
  });
  if (totalDuration <= 0 && typeof data.duration === "number") {
    totalDuration = data.duration;
  }

  var state = {
    currentTime: 0,
    playing: false,
    speed: 0.5,
    activeIndex: 0,
    stopAtTime: null,
    stopTargetIndex: null,
    rafId: null,
    lastFrame: null,
    theme: "system"
  };

  var overallBadge = document.getElementById("overall-badge");
  overallBadge.textContent = data.passed ? "Passed" : "Failed";
  overallBadge.className = "badge " + (data.passed ? "badge-pass" : "badge-fail");

  document.getElementById("recording-meta").textContent =
    steps.length + " steps · " + totalDuration.toFixed(2) + "s playback" +
    (data["start-time"] ? " · " + data["start-time"] : "");

  var captionStepNum = document.getElementById("caption-step-num");
  var captionKind = document.getElementById("caption-kind");
  var captionStatus = document.getElementById("caption-status");
  var captionTitle = document.getElementById("caption-title");
  var narrationCaption = document.getElementById("narration-caption");
  var stepErrorBanner = document.getElementById("step-error-banner");

  var gapCard = document.getElementById("gap-card");
  var gapLabel = document.getElementById("gap-label");
  var gapProgress = document.getElementById("gap-progress");

  var cliPanel = document.getElementById("cli-panel");
  var cliExitBadge = document.getElementById("cli-exit-badge");
  var terminalHistory = document.getElementById("terminal-history");
  var terminalOutput = document.getElementById("terminal-output");

  var restPanel = document.getElementById("rest-panel");
  var restStatus = document.getElementById("rest-status");
  var restRequestMeta = document.getElementById("rest-request-meta");
  var restRequestLine = document.getElementById("rest-request-line");
  var restRequestBody = document.getElementById("rest-request-body");
  var restResponseWait = document.getElementById("rest-response-wait");
  var restResponseContent = document.getElementById("rest-response-content");
  var terminalFrame = document.querySelector(".terminal-frame");

  // A CLI step shows its command as a prompt line; recordings made before commands were stored show the title.
  function promptOf(s) {
    return s.command ? "$ " + s.command : "# " + s.title;
  }
  var restProgress = document.getElementById("rest-progress");
  var restProgressLabel = document.getElementById("rest-progress-label");
  var restHeadersBody = document.getElementById("rest-headers-body");
  var restResponseBody = document.getElementById("rest-response-body");

  var webPanel = document.getElementById("web-panel");
  var webOffsetBadge = document.getElementById("web-offset-badge");
  var videoContainer = document.getElementById("video-container");
  var webOutput = document.getElementById("web-output");

  var timelineRange = document.getElementById("timeline-range");
  var timeReadout = document.getElementById("time-readout");
  var btnBack = document.getElementById("btn-back");
  var btnPlay = document.getElementById("btn-play");
  var btnStep = document.getElementById("btn-step");
  var speedSelect = document.getElementById("speed-select");
  var chapterList = document.getElementById("chapter-list");
  var shortcutsDetails = document.getElementById("shortcuts-details");

  timelineRange.max = String(Math.max(totalDuration, 0.01));

  var videoEl = null;
  if (data.video_data_uri) {
    videoEl = document.createElement("video");
    videoEl.id = "web-video";
    videoEl.controls = true;
    videoEl.playsInline = true;
    videoEl.src = data.video_data_uri;
    videoContainer.appendChild(videoEl);
  }
  else {
    var noVideo = document.createElement("p");
    noVideo.className = "meta-line";
    noVideo.style.padding = "1.5rem";
    noVideo.textContent = data.video
      ? "Video file (" + data.video + ") was not embedded."
      : "No browser video recorded for this session.";
    videoContainer.appendChild(noVideo);
  }

  var chapterButtons = [];
  steps.forEach(function (step, idx) {
    var li = document.createElement("li");
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "chapter-btn";

    var main = document.createElement("span");
    main.className = "chapter-main";

    var kind = document.createElement("span");
    kind.className = "badge";
    kind.textContent = (step.kind || "step").toUpperCase();

    var title = document.createElement("span");
    title.className = "chapter-title";
    title.textContent = (idx + 1) + ". " + (step.title || "Untitled");

    var time = document.createElement("span");
    time.className = "chapter-time";
    time.textContent = stepStart(step).toFixed(2) + "s";

    main.appendChild(kind);
    main.appendChild(title);
    btn.appendChild(main);
    btn.appendChild(time);
    btn.addEventListener("click", function () {
      jumpToStep(idx);
    });
    li.appendChild(btn);
    chapterList.appendChild(li);
    chapterButtons.push(btn);
  });

  function formatBody(text) {
    if (!text) {
      return "(empty body)";
    }
    try {
      return JSON.stringify(JSON.parse(text), null, 2);
    }
    catch (_err) {
      return text;
    }
  }

  function findStepIndexAtTime(t) {
    if (!steps.length) {
      return 0;
    }
    var chosen = 0;
    for (var i = 0; i < steps.length; i += 1) {
      if (t >= stepStart(steps[i]) - 1e-6) {
        chosen = i;
      }
    }
    return chosen;
  }

  function findActiveGap(t) {
    for (var i = 0; i < gaps.length; i += 1) {
      var start = gaps[i]["playback-offset"] || 0;
      var dur = gaps[i]["playback-duration"] || 0;
      if (t >= start && t < start + dur) {
        return gaps[i];
      }
    }
    return null;
  }

  function setTheme(choice) {
    state.theme = choice;
    if (choice === "system") {
      document.documentElement.removeAttribute("data-theme");
    }
    else {
      document.documentElement.setAttribute("data-theme", choice);
    }
    document.querySelectorAll("[data-theme-choice]").forEach(function (btn) {
      btn.setAttribute("aria-pressed", String(btn.getAttribute("data-theme-choice") === choice));
    });
  }

  document.querySelectorAll("[data-theme-choice]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      setTheme(btn.getAttribute("data-theme-choice"));
    });
  });

  function render() {
    var t = state.currentTime;
    timelineRange.value = String(Math.min(t, totalDuration));
    timeReadout.textContent = t.toFixed(1) + "s / " + totalDuration.toFixed(1) + "s";

    btnPlay.textContent = state.playing ? "Pause" : "Play";
    btnPlay.setAttribute("aria-pressed", String(state.playing));

    if (!steps.length) {
      narrationCaption.textContent = "No steps in this recording.";
      return;
    }

    var idx = state.activeIndex;
    var step = steps[idx];
    var start = stepStart(step);
    var dur = typeof step.duration === "number" ? step.duration : 0;
    var progress = dur > 0 ? Math.max(0, Math.min(1, (t - start) / dur)) : 1;

    captionStepNum.textContent = "Step " + (idx + 1) + " of " + steps.length;
    captionKind.textContent = (step.kind || "step").toUpperCase();
    captionStatus.textContent = step.passed === false ? "Failed" : "Passed";
    captionStatus.className = "badge " + (step.passed === false ? "badge-fail" : "badge-pass");
    captionTitle.textContent = step.title || "";
    narrationCaption.textContent = step.narration || "";

    if (step.error) {
      stepErrorBanner.textContent = "Error: " + step.error;
      stepErrorBanner.hidden = false;
    }
    else {
      stepErrorBanner.hidden = true;
    }

    chapterButtons.forEach(function (btn, i) {
      if (i === idx) {
        btn.setAttribute("aria-current", "step");
      }
      else {
        btn.removeAttribute("aria-current");
      }
    });

    btnBack.disabled = idx <= 0 && t <= 0;
    btnStep.disabled = !steps.length || (idx >= steps.length - 1 && t >= totalDuration - 1e-6);

    var activeGap = findActiveGap(t);
    if (activeGap) {
      var gStart = activeGap["playback-offset"] || 0;
      var gDur = activeGap["playback-duration"] || 1;
      var gPct = Math.max(0, Math.min(100, ((t - gStart) / gDur) * 100));
      gapLabel.textContent =
        "Waiting — playback pause " + gDur.toFixed(2) + "s (recorded gap " + (activeGap.duration || gDur).toFixed(2) + "s)";
      gapProgress.style.width = gPct.toFixed(1) + "%";
      gapCard.hidden = false;
    }
    else {
      gapCard.hidden = true;
    }

    cliPanel.hidden = step.kind !== "cli";
    restPanel.hidden = step.kind !== "rest";
    webPanel.hidden = step.kind !== "web";
    if (step.kind !== "web" && videoEl && !videoEl.paused) {
      videoEl.pause();
    }

    if (step.kind === "cli") {
      var prior = [];
      for (var p = 0; p < idx; p += 1) {
        if (steps[p].kind === "cli" && steps[p].output) {
          prior.push(promptOf(steps[p]) + "\\n" + steps[p].output);
        }
      }
      if (prior.length) {
        terminalHistory.textContent = prior.join("\\n");
        terminalHistory.hidden = false;
      }
      else {
        terminalHistory.hidden = true;
      }
      var out = step.output || "";
      var visibleChars = progress >= 0.99 ? out.length : Math.floor(out.length * progress);
      terminalOutput.textContent = promptOf(step) + "\\n" + (out ? (visibleChars > 0 ? out.slice(0, visibleChars) : "") : "(no terminal output)");
      terminalFrame.scrollTop = terminalFrame.scrollHeight;
      if (typeof step["exit-code"] === "number") {
        cliExitBadge.textContent = "exit " + step["exit-code"];
        cliExitBadge.className = "badge " + (step["exit-code"] === 0 ? "badge-pass" : "badge-fail");
      }
      else {
        cliExitBadge.textContent = "CLI";
        cliExitBadge.className = "badge";
      }
    }
    else if (step.kind === "rest") {
      var statusCode = typeof step.status === "number" ? String(step.status) : "—";
      restStatus.textContent = progress < 0.99 ? "sending" : "HTTP " + statusCode;
      restStatus.className = "badge " + (step.passed === false ? "badge-fail" : "badge-pass");
      restRequestLine.textContent = step.method ? step.method + " " + step.url : step.title;
      restRequestBody.textContent = step["request-body"] ? formatBody(step["request-body"]) : "";
      restRequestBody.hidden = !step["request-body"];
      restRequestMeta.textContent = dur.toFixed(3) + "s";
      // The response appears only once the step has finished playing, as it would for a live client.
      restResponseContent.hidden = progress < 0.99;
      restResponseWait.hidden = !restResponseContent.hidden;
      var pct = Math.round(progress * 100);
      restProgress.style.width = pct + "%";
      restProgressLabel.textContent = pct < 100 ? "Sending request (" + pct + "%)..." : "Completed (100%)";

      restHeadersBody.innerHTML = "";
      (step.headers || []).forEach(function (pair) {
        var tr = document.createElement("tr");
        var th = document.createElement("th");
        th.scope = "row";
        th.textContent = pair[0];
        var td = document.createElement("td");
        td.textContent = pair[1];
        tr.appendChild(th);
        tr.appendChild(td);
        restHeadersBody.appendChild(tr);
      });
      restResponseBody.textContent = formatBody(step.output || "");
    }
    else if (step.kind === "web") {
      var vOff = typeof step["video-offset"] === "number" ? step["video-offset"] : 0;
      webOffsetBadge.textContent = "video " + vOff.toFixed(2) + "s";
      if (step.output) {
        webOutput.textContent = step.output;
        webOutput.hidden = false;
      }
      else {
        webOutput.hidden = true;
      }
      if (videoEl) {
        var targetVideoTime = vOff + Math.max(0, t - start);
        if (state.playing) {
          videoEl.playbackRate = state.speed;
          if (Math.abs(videoEl.currentTime - targetVideoTime) > 0.35) {
            try {
              videoEl.currentTime = targetVideoTime;
            }
            catch (_err) {
            }
          }
          if (videoEl.paused) {
            videoEl.play().catch(function () {});
          }
        }
        else {
          if (!videoEl.paused) {
            videoEl.pause();
          }
          if (Math.abs(videoEl.currentTime - targetVideoTime) > 0.15) {
            try {
              videoEl.currentTime = targetVideoTime;
            }
            catch (_err) {
            }
          }
        }
      }
    }
  }

  function pause() {
    state.playing = false;
    state.stopAtTime = null;
    state.stopTargetIndex = null;
    state.lastFrame = null;
    if (state.rafId !== null) {
      cancelAnimationFrame(state.rafId);
      state.rafId = null;
    }
    if (videoEl && !videoEl.paused) {
      videoEl.pause();
    }
    render();
  }

  function tick(now) {
    if (!state.playing) {
      return;
    }
    if (state.lastFrame !== null) {
      var dt = (now - state.lastFrame) / 1000;
      state.currentTime = Math.min(totalDuration, state.currentTime + dt * state.speed);
      if (state.stopAtTime !== null && state.currentTime >= state.stopAtTime) {
        state.currentTime = state.stopAtTime;
        state.activeIndex = state.stopTargetIndex !== null ? state.stopTargetIndex : findStepIndexAtTime(state.currentTime);
        pause();
        return;
      }
      state.activeIndex = findStepIndexAtTime(state.currentTime);
    }
    state.lastFrame = now;
    render();
    if (state.currentTime >= totalDuration) {
      pause();
      return;
    }
    state.rafId = requestAnimationFrame(tick);
  }

  function startPlayback(stopAtTime, stopTargetIndex) {
    if (state.currentTime >= totalDuration && stopAtTime === null) {
      state.currentTime = 0;
      state.activeIndex = 0;
    }
    state.stopAtTime = stopAtTime;
    state.stopTargetIndex = stopTargetIndex !== undefined ? stopTargetIndex : null;
    state.playing = true;
    state.lastFrame = null;
    render();
    state.rafId = requestAnimationFrame(tick);
  }

  function play() {
    startPlayback(null, null);
  }

  function seekToStart() {
    state.currentTime = 0;
    state.activeIndex = 0;
    pause();
  }

  function jumpToStep(idx) {
    if (!steps.length) {
      return;
    }
    var clamped = Math.max(0, Math.min(steps.length - 1, idx));
    state.activeIndex = clamped;
    state.currentTime = stepEnd(steps[clamped]);
    pause();
  }

  function stepForward() {
    if (!steps.length) {
      return;
    }
    var idx = state.activeIndex;
    var targetIdx = idx;
    var target = null;
    if (state.currentTime < stepEnd(steps[idx]) - 1e-6) {
      targetIdx = idx;
      target = stepEnd(steps[idx]);
    }
    else if (idx < steps.length - 1) {
      targetIdx = idx + 1;
      target = stepEnd(steps[idx + 1]);
    }
    else {
      return;
    }
    if (target <= state.currentTime + 1e-6) {
      state.currentTime = target;
      state.activeIndex = targetIdx;
      pause();
      return;
    }
    startPlayback(target, targetIdx);
  }

  function stepBackward() {
    if (state.activeIndex > 0) {
      jumpToStep(state.activeIndex - 1);
    }
    else {
      seekToStart();
    }
  }

  btnPlay.addEventListener("click", function () {
    if (state.playing) {
      pause();
    }
    else {
      play();
    }
  });

  btnStep.addEventListener("click", stepForward);

  btnBack.addEventListener("click", stepBackward);

  speedSelect.addEventListener("change", function () {
    state.speed = parseFloat(speedSelect.value) || 1;
    if (videoEl) {
      videoEl.playbackRate = state.speed;
    }
  });

  timelineRange.addEventListener("input", function () {
    pause();
    state.currentTime = parseFloat(timelineRange.value) || 0;
    state.activeIndex = findStepIndexAtTime(state.currentTime);
    render();
  });

  function stepSpeed(delta) {
    var options = Array.prototype.map.call(speedSelect.options, function (opt) {
      return parseFloat(opt.value);
    });
    var currentIdx = options.indexOf(state.speed);
    if (currentIdx === -1) {
      currentIdx = 1;
    }
    var nextIdx = Math.max(0, Math.min(options.length - 1, currentIdx + delta));
    speedSelect.value = String(options[nextIdx]);
    state.speed = options[nextIdx];
    if (videoEl) {
      videoEl.playbackRate = state.speed;
    }
  }

  document.addEventListener("keydown", function (event) {
    var tag = event.target && event.target.tagName ? event.target.tagName.toUpperCase() : "";
    if (tag === "INPUT" || tag === "SELECT" || tag === "TEXTAREA") {
      return;
    }
    if (event.key === " " || event.key === "k") {
      if (event.key === " " && tag === "BUTTON") {
        return;
      }
      event.preventDefault();
      if (state.playing) {
        pause();
      }
      else {
        play();
      }
    }
    else if (event.key === "n" || event.key === "ArrowRight") {
      event.preventDefault();
      stepForward();
    }
    else if (event.key === "p" || event.key === "ArrowLeft") {
      event.preventDefault();
      stepBackward();
    }
    else if (event.key === "]" || event.key === "+") {
      event.preventDefault();
      stepSpeed(1);
    }
    else if (event.key === "[" || event.key === "-") {
      event.preventDefault();
      stepSpeed(-1);
    }
    else if (event.key === "Home" || event.key === "0") {
      event.preventDefault();
      seekToStart();
    }
    else if (event.key === "t") {
      event.preventDefault();
      var order = ["system", "light", "dark"];
      setTheme(order[(order.indexOf(state.theme) + 1) % order.length]);
    }
    else if (event.key === "?") {
      event.preventDefault();
      shortcutsDetails.open = !shortcutsDetails.open;
    }
  });

  state.currentTime = 0;
  state.activeIndex = 0;
  render();
})();
</script>
</body>
</html>
"""


_VERSION_1_KEYS = {
    "started_at": "start-time",
    "exit_code": "exit-code",
    "request_body": "request-body",
    "video_offset": "video-offset",
    "playback_offset": "playback-offset",
    "playback_duration": "playback-duration",
}


def _upgrade_object(item: Any) -> Any:
    if not isinstance(item, dict):
        return item
    upgraded = {_VERSION_1_KEYS.get(key, key): value for key, value in item.items()}
    start_time = upgraded.get("start-time")
    if "started_at" in item and isinstance(start_time, str):
        try:
            parsed = datetime.fromisoformat(start_time)
        except ValueError:
            pass
        else:
            upgraded["start-time"] = format_datetime(parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc))
    return upgraded


def _upgrade_recording(recording: dict[str, Any]) -> dict[str, Any]:
    """Return a version 2 copy of a version 1 recording; other versions are returned unchanged."""
    if recording.get("version", 1) != 1:
        return recording
    upgraded = _upgrade_object(recording)
    upgraded["version"] = 2
    for name in ("steps", "gaps"):
        if isinstance(upgraded.get(name), list):
            upgraded[name] = [_upgrade_object(item) for item in upgraded[name]]
    return upgraded


def _safe_json_for_script(payload: dict[str, Any]) -> str:
    return json.dumps(payload).replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def render_recording(recording: dict[str, Any], *, video_path: Optional[Path] = None) -> str:
    """Render a recording dictionary as one self-contained offline HTML page."""
    if not isinstance(recording, dict) or not isinstance(recording.get("steps"), list):
        raise ValueError("expected a recording object with a steps list")
    payload = dict(_upgrade_recording(recording))
    if video_path is not None:
        video_file = Path(video_path)
        if video_file.is_file():
            encoded = b64encode(video_file.read_bytes()).decode("ascii")
            payload["video_data_uri"] = f"data:video/webm;base64,{encoded}"
    title = escape(str(payload.get("title") or "Session Recording"))
    replacements = {
        "__PAGE_TITLE__": title,
        "__RECORDING_JSON__": _safe_json_for_script(payload),
    }
    return re.sub(r"__PAGE_TITLE__|__RECORDING_JSON__", lambda match: replacements[match.group(0)], _HTML_TEMPLATE)


def render_recording_file(source: Path, target: Path) -> dict[str, Any]:
    """Load a JSON recording file and write its self-contained HTML player atomically."""
    source_path = Path(source)
    target_path = Path(target)
    if source_path.resolve() == target_path.resolve():
        raise ValueError("the output path must differ from the recording path")
    if not target_path.parent.is_dir():
        raise FileNotFoundError("the output parent directory must exist")
    if target_path.is_dir():
        raise IsADirectoryError("the output path must be a file")

    data = json.loads(source_path.read_text(encoding="utf-8"))
    video_name = data.get("video") if isinstance(data, dict) else None
    video_path = source_path.parent / video_name if isinstance(video_name, str) and video_name else None
    if video_path is not None and not video_path.is_file():
        video_path = None

    html = render_recording(data, video_path=video_path)
    atomic_write_text(target_path, html, newline="\n")
    return {
        "recording": str(source_path),
        "output": str(target_path),
        "title": data.get("title", ""),
        "steps": len(data.get("steps", [])),
        "video": video_path is not None,
    }
