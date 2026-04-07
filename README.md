Browser Automation System (Python + Playwright + Bash)
Overview

This project demonstrates an automation system designed to interact with a dynamic browser-based application. The system performs real-time decision-making based on application state, simulates user behavior, and handles non-trivial interaction patterns such as event-driven inputs and UI parsing.

The project was originally developed in the context of a browser-based game environment, but the architecture and techniques are applicable to general web automation tasks.

Key Features
🔹 State-Aware Automation
Continuously monitors application state (e.g. health/status indicators)
Adapts behavior dynamically based on real-time conditions

🔹 Target Selection Algorithm
Extracts object positions from the DOM
Calculates distances using coordinate data
Sorts and prioritizes targets based on proximity

🔹 Automated Resource Handling
Detects low resource conditions (e.g. health)
Triggers appropriate actions (e.g. item usage)
Handles non-standard UI interactions (e.g. required double-click events)

🔹 Event-Level Interaction
Works with browser event systems (click, dblclick, hover)
Handles cases where standard automation methods fail
Demonstrates understanding of event-driven UI logic

🔹 Human-Like Behavior Simulation
Randomized delays and input timing
Simulated keyboard and mouse interactions
Designed to resemble natural user behavior patterns

🔹 CAPTCHA Handling Logic
Detects CAPTCHA prompts
Implements basic solving flow based on DOM inspection

Technical Highlights
DOM parsing using dynamic attributes (style, tip)
Coordinate extraction and spatial reasoning
Sorting and prioritization using custom logic
Handling asynchronous and changing UI states
Reverse engineering UI interaction requirements

Technologies Used
Python
Playwright
Basic JavaScript (DevTools inspection and debugging)

Notes
This project is intended as a demonstration of browser automation techniques and problem-solving in dynamic environments. The implementation focuses on reliability, adaptability, and understanding of underlying browser behavior.
