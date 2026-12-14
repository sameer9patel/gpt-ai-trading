# -*- coding: utf-8 -*-
"""
Inject Notification System UI, CSS, and JS into static/index.html
"""
import sys

def main():
    with open('AI_Trading_Agent_Localhost_v1/static/index.html', 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. CSS Injection before </head>
    css_code = '''
<style id="smart-notification-system-styles">
  /* ================= REAL-TIME SMART TRADE NOTIFICATION SYSTEM ================= */
  .notif-bell-btn {
    position: relative;
    background: #0d1527;
    border: 1px solid #1e3a5f;
    color: #f8fafc;
    border-radius: 999px;
    padding: 6px 14px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 7px;
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.25);
  }
  .notif-bell-btn:hover {
    background: #15233e;
    border-color: #3b82f6;
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
  }
  .notif-bell-btn.has-unread .notif-bell-icon {
    display: inline-block;
    animation: bellRing 1.8s infinite ease-in-out;
  }
  @keyframes bellRing {
    0%, 100% { transform: rotate(0deg); }
    15% { transform: rotate(14deg); }
    30% { transform: rotate(-14deg); }
    45% { transform: rotate(10deg); }
    60% { transform: rotate(-10deg); }
    75% { transform: rotate(4deg); }
    85% { transform: rotate(-4deg); }
  }
  .notif-badge {
    background: #ef4444;
    color: #ffffff;
    font-size: 10px;
    font-weight: 800;
    padding: 1px 7px;
    border-radius: 999px;
    min-width: 18px;
    text-align: center;
    box-shadow: 0 0 10px rgba(239, 68, 68, 0.6);
    transition: transform 0.2s ease;
  }

  /* Drawer Container & Backdrop */
  .notif-backdrop {
    position: fixed;
    inset: 0;
    background: rgba(2, 6, 23, 0.65);
    backdrop-filter: blur(4px);
    z-index: 99990;
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.3s ease;
  }
  .notif-backdrop.open {
    opacity: 1;
    pointer-events: auto;
  }
  .notif-drawer {
    position: fixed;
    top: 0;
    right: -520px;
    width: 480px;
    max-width: 95vw;
    height: 100vh;
    background: #090e18;
    border-left: 1px solid #1e293b;
    z-index: 99995;
    display: flex;
    flex-direction: column;
    box-shadow: -12px 0 36px rgba(0, 0, 0, 0.75);
    transition: right 0.32s cubic-bezier(0.16, 1, 0.3, 1);
  }
  .notif-drawer.open {
    right: 0;
  }

  /* Drawer Header */
  .notif-drawer-header {
    padding: 18px 22px;
    border-bottom: 1px solid #1e293b;
    background: #0d1527;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-shrink: 0;
  }
  .notif-drawer-title {
    font-size: 17px;
    font-weight: 800;
    color: #f8fafc;
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .notif-drawer-sub {
    font-size: 11px;
    color: #94a3b8;
    margin-top: 2px;
  }
  .notif-header-actions {
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .notif-icon-btn {
    background: #131e33;
    border: 1px solid #233554;
    color: #cbd5e1;
    border-radius: 8px;
    padding: 6px 10px;
    font-size: 12px;
    cursor: pointer;
    transition: all 0.15s ease;
    display: inline-flex;
    align-items: center;
    gap: 5px;
  }
  .notif-icon-btn:hover {
    background: #1e3a5f;
    border-color: #3b82f6;
    color: #ffffff;
  }

  /* Category Filter Tabs */
  .notif-tabs-ribbon {
    display: flex;
    background: #070b14;
    border-bottom: 1px solid #1e293b;
    padding: 8px 16px 0 16px;
    gap: 6px;
    overflow-x: auto;
    flex-shrink: 0;
  }
  .notif-tab {
    padding: 8px 14px;
    font-size: 12px;
    font-weight: 700;
    color: #94a3b8;
    border-bottom: 2px solid transparent;
    cursor: pointer;
    white-space: nowrap;
    transition: all 0.15s ease;
    background: transparent;
    border-top: none;
    border-left: none;
    border-right: none;
  }
  .notif-tab:hover {
    color: #e2e8f0;
  }
  .notif-tab.active {
    color: #38bdf8;
    border-bottom-color: #38bdf8;
  }

  /* Filter & Control Bar */
  .notif-control-bar {
    padding: 10px 18px;
    background: #0a1120;
    border-bottom: 1px solid #1e293b;
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
    justify-content: space-between;
    flex-shrink: 0;
  }
  .notif-search-input {
    background: #0f1a2e;
    border: 1px solid #1e314e;
    color: #f1f5f9;
    padding: 6px 12px;
    border-radius: 6px;
    font-size: 11px;
    flex-grow: 1;
    min-width: 130px;
  }
  .notif-priority-select {
    background: #0f1a2e;
    border: 1px solid #1e314e;
    color: #cbd5e1;
    padding: 6px 8px;
    border-radius: 6px;
    font-size: 11px;
    cursor: pointer;
  }

  /* Card Feed Scroll Container */
  .notif-feed-container {
    flex-grow: 1;
    overflow-y: auto;
    padding: 16px 18px;
    display: flex;
    flex-direction: column;
    gap: 14px;
    background: #070c17;
  }

  /* ================= NOTIFICATION CARDS (EXACT MATCH TO SCREENSHOT) ================= */
  .notif-card {
    border-radius: 14px;
    padding: 16px 18px;
    position: relative;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.35);
    transition: transform 0.15s ease, box-shadow 0.15s ease;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", sans-serif;
  }
  .notif-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.45);
  }

  /* CARD TYPE 1 & 2: MINT-GREEN LIGHT THEME MATCHING SCREENSHOT */
  .notif-card.theme-entry, .notif-card.theme-target {
    background: #eaf7ee;
    border: 1px solid #a7f3d0;
    color: #111827;
  }

  /* CARD TYPE 3 & 4: PALE BLUSH PINK / LIGHT RED MATCHING SCREENSHOT */
  .notif-card.theme-rejected, .notif-card.theme-stoploss {
    background: #fdf2f2;
    border: 1px solid #fecaca;
    color: #111827;
  }

  /* CARD TYPE 5: ICE BLUE FOR AI RESEARCH */
  .notif-card.theme-ai-intel {
    background: #f0f7ff;
    border: 1px solid #bfdbfe;
    color: #111827;
  }

  /* CARD TYPE 6: WARM AMBER FOR SYSTEM ALERTS */
  .notif-card.theme-system {
    background: #fffbeb;
    border: 1px solid #fde68a;
    color: #111827;
  }

  /* Card Top Row */
  .notif-card-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 6px;
  }
  .notif-card-event-title {
    font-size: 13px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    color: #111827;
  }
  .notif-card-pill {
    font-size: 11px;
    font-weight: 800;
    padding: 3px 10px;
    border-radius: 999px;
    text-transform: uppercase;
    letter-spacing: 0.3px;
  }
  .notif-card-pill.buy, .notif-card-pill.exit {
    background: #bbf7d0;
    color: #065f46;
  }
  .notif-card-pill.sell, .notif-card-pill.critical {
    background: #fecaca;
    color: #991b1b;
  }
  .notif-card-pill.info {
    background: #bfdbfe;
    color: #1e40af;
  }
  .notif-card-pill.warning {
    background: #fde68a;
    color: #92400e;
  }

  /* Card Headline */
  .notif-card-headline {
    font-size: 22px;
    font-weight: 800;
    line-height: 1.2;
    margin-bottom: 2px;
  }
  .notif-card-headline.green {
    color: #047857;
  }
  .notif-card-headline.red {
    color: #b91c1c;
  }
  .notif-card-headline.dark {
    color: #111827;
  }

  /* Subtitle */
  .notif-card-subtitle {
    font-size: 12px;
    color: #6b7280;
    margin-bottom: 12px;
  }

  /* Card Key-Value rows */
  .notif-card-rows {
    display: flex;
    flex-direction: column;
    gap: 4px;
    font-size: 14px;
    color: #1f2937;
    font-weight: 500;
  }
  .notif-card-row-item {
    display: flex;
    justify-content: flex-start;
    gap: 6px;
  }
  .notif-card-row-item b {
    font-weight: 600;
  }

  /* Card Footer (Timestamp & Action) */
  .notif-card-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 12px;
    padding-top: 8px;
    border-top: 1px solid rgba(0, 0, 0, 0.08);
    font-size: 11px;
    color: #6b7280;
  }
  .notif-card-action-btn {
    background: transparent;
    border: none;
    color: #4b5563;
    font-size: 11px;
    cursor: pointer;
    padding: 2px 6px;
    border-radius: 4px;
  }
  .notif-card-action-btn:hover {
    background: rgba(0, 0, 0, 0.06);
    color: #111827;
  }

  /* ================= FLOATING IN-APP TOASTS ================= */
  .notif-toast-container {
    position: fixed;
    top: 20px;
    right: 24px;
    z-index: 999999;
    display: flex;
    flex-direction: column;
    gap: 12px;
    pointer-events: none;
    width: 380px;
    max-width: calc(100vw - 32px);
  }
  .notif-toast {
    pointer-events: auto;
    border-radius: 12px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.45);
    overflow: hidden;
    animation: toastSlideIn 0.35s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    cursor: pointer;
    position: relative;
  }
  @keyframes toastSlideIn {
    from {
      transform: translateX(120%);
      opacity: 0;
    }
    to {
      transform: translateX(0);
      opacity: 1;
    }
  }
  .notif-toast.fade-out {
    animation: toastSlideOut 0.3s cubic-bezier(0.16, 1, 0.3, 1) forwards;
  }
  @keyframes toastSlideOut {
    from {
      transform: translateX(0);
      opacity: 1;
    }
    to {
      transform: translateX(120%);
      opacity: 0;
    }
  }
  .toast-progress-bar {
    position: absolute;
    bottom: 0;
    left: 0;
    height: 3px;
    background: rgba(0, 0, 0, 0.2);
    width: 100%;
    transform-origin: left;
    animation: toastProgress 6s linear forwards;
  }
  @keyframes toastProgress {
    from { transform: scaleX(1); }
    to { transform: scaleX(0); }
  }
</style>
'''
    if '</head>' in html and 'smart-notification-system-styles' not in html:
        html = html.replace('</head>', css_code + '\n</head>', 1)
        print('1. CSS injected successfully.')
    else:
        print('1. CSS already present or </head> missing.')

    # 2. Header Bell Button
    bell_html = '''
        <!-- Smart Real-Time Notification Bell & Counter -->
        <button id="btn-notification-bell" class="notif-bell-btn" onclick="toggleNotificationCenter()" title="AI Research Desk — Smart Trade Notifications">
          <span class="notif-bell-icon" style="font-size:15px; line-height:1;">🔔</span>
          <span style="font-size:11px; letter-spacing:0.3px; color:#cbd5e1; font-weight:700;">ALERTS</span>
          <span id="notif-badge-count" class="notif-badge">0</span>
        </button>
'''
    dhan_anchor = '<span class="tag" id="dhan-badge"'
    if dhan_anchor in html and 'btn-notification-bell' not in html:
        html = html.replace(dhan_anchor, bell_html + '\n        ' + dhan_anchor, 1)
        print('2. Header Bell button injected successfully.')
    else:
        print('2. Header Bell button already present or anchor missing.')

    # 3. Sidebar Nav Item
    sidebar_item = '''    <a class="nav-item" id="nav-trade-notifications" onclick="toggleNotificationCenter()"><span style="color:#fbbf24;">🔔</span> &nbsp; Trade Alerts &amp; Center <span id="sidebar-notif-badge" style="font-size:9px; background:#ef4444; color:#ffffff; padding:1px 6px; border-radius:999px; margin-left:4px; font-weight:800; display:none;">0</span></a>
'''
    settings_nav_anchor = '<a class="nav-item" onclick="switchTab(\'settings\')">'
    if settings_nav_anchor in html and 'nav-trade-notifications' not in html:
        html = html.replace(settings_nav_anchor, sidebar_item + '    ' + settings_nav_anchor, 1)
        print('3. Sidebar Nav item injected successfully.')
    else:
        print('3. Sidebar Nav item already present or anchor missing.')

    # 4. Modals and Drawer Markup before <!-- ==================== FRONTEND JAVASCRIPT LOGIC ==================== -->
    markup = '''
<!-- ==================== REAL-TIME SMART TRADE NOTIFICATION SYSTEM ==================== -->
<!-- Floating In-App Toast Container -->
<div id="notification-toast-container" class="notif-toast-container"></div>

<!-- Notification Drawer Backdrop -->
<div id="notification-backdrop" class="notif-backdrop" onclick="toggleNotificationCenter(false)"></div>

<!-- Institutional Notification Center Drawer -->
<div id="notification-drawer" class="notif-drawer">
  <!-- Header -->
  <div class="notif-drawer-header">
    <div>
      <div class="notif-drawer-title">
        <span>🔔</span> AI Research Desk
        <span id="drawer-unread-pill" style="font-size:11px; font-weight:800; background:#ef4444; color:#fff; padding:2px 7px; border-radius:999px;">0 NEW</span>
      </div>
      <div class="notif-drawer-sub">Institutional Smart Trade Notification System</div>
    </div>
    <div class="notif-header-actions">
      <button class="notif-icon-btn" id="drawer-sound-btn" onclick="toggleSoundFromDrawer()" title="Toggle Web Audio Synthesizer">
        <span id="drawer-sound-icon">🔊</span>
      </button>
      <button class="notif-icon-btn" onclick="openTestNotificationModal()" title="Simulate Trade Events & Alarms" style="color:#38bdf8; border-color:#0284c7;">
        <span>⚡</span> Test
      </button>
      <button class="notif-icon-btn" onclick="openNotificationSettingsModal()" title="Audio & Alert Settings">
        <span>⚙️</span>
      </button>
      <button class="notif-icon-btn" onclick="toggleNotificationCenter(false)" title="Close Drawer" style="font-size:14px; padding:6px 9px;">
        ✕
      </button>
    </div>
  </div>

  <!-- Performance & Status Ribbon -->
  <div style="background:#0b1322; border-bottom:1px solid #1e293b; padding:10px 18px; display:flex; justify-content:space-between; align-items:center; font-size:11px;">
    <div style="display:flex; gap:16px;">
      <div><span style="color:#64748b;">Total Logged:</span> <b id="stat-notif-total" style="color:#f8fafc;">0</b></div>
      <div><span style="color:#64748b;">Unread:</span> <b id="stat-notif-unread" style="color:#38bdf8;">0</b></div>
      <div><span style="color:#64748b;">Audio Synthesizer:</span> <b id="stat-notif-audio" style="color:#4ade80;">Active</b></div>
    </div>
    <button onclick="requestDesktopNotificationPermission()" class="notif-card-action-btn" style="color:#38bdf8; text-decoration:underline;">
      Enable Push 🗲
    </button>
  </div>

  <!-- Category Filter Tabs -->
  <div class="notif-tabs-ribbon">
    <button class="notif-tab active" id="tab-cat-all" onclick="setNotificationCategoryFilter('all')">All Alerts</button>
    <button class="notif-tab" id="tab-cat-trade_alerts" onclick="setNotificationCategoryFilter('trade_alerts')">Trade Alerts</button>
    <button class="notif-tab" id="tab-cat-ai_intelligence" onclick="setNotificationCategoryFilter('ai_intelligence')">AI Intelligence</button>
    <button class="notif-tab" id="tab-cat-system_alerts" onclick="setNotificationCategoryFilter('system_alerts')">System Alerts</button>
  </div>

  <!-- Control & Filter Bar -->
  <div class="notif-control-bar">
    <input type="text" id="notif-search-input" class="notif-search-input" placeholder="Search symbol, action, target..." oninput="onNotificationSearch(this.value)">
    <select id="notif-priority-filter" class="notif-priority-select" onchange="onNotificationPriorityChange(this.value)">
      <option value="ALL">All Priorities</option>
      <option value="CRITICAL">🔴 CRITICAL</option>
      <option value="HIGH">🟠 HIGH</option>
      <option value="MEDIUM">🔵 MEDIUM</option>
      <option value="LOW">⚪ LOW</option>
    </select>
    <div style="display:flex; gap:6px;">
      <button onclick="markAllNotificationsAsRead()" class="btn-secondary" style="font-size:11px; padding:4px 9px;" title="Mark all alerts as read">✓ Read</button>
      <button onclick="clearAllNotificationsPrompt()" class="btn-secondary" style="font-size:11px; padding:4px 9px; color:#f87171;" title="Clear read notifications">🗑️ Clear</button>
    </div>
  </div>

  <!-- Card Feed Scrollable Body -->
  <div id="notif-cards-container" class="notif-feed-container">
    <div style="text-align:center; padding:40px 20px; color:#64748b; font-size:13px;">
      Loading notification stream...
    </div>
  </div>
</div>

<!-- Sound & Alert Settings Modal -->
<div id="notification-settings-modal" class="modal-backdrop" onclick="closeNotificationSettingsModal(event)" style="display:none; position:fixed; inset:0; background:rgba(2,6,23,0.75); backdrop-filter:blur(4px); z-index:99998; align-items:center; justify-content:center;">
  <div class="modal-card" onclick="event.stopPropagation()" style="background:#090f1d; border:1px solid #1e314e; border-radius:14px; max-width:520px; width:92%; padding:0; overflow:hidden;">
    <div style="padding:16px 20px; background:#0d1629; border-bottom:1px solid #1e293b; display:flex; justify-content:space-between; align-items:center;">
      <b style="font-size:15px; color:#f8fafc; display:flex; align-items:center; gap:8px;">
        <span>⚙️</span> Notification &amp; Sound Synthesizer Settings
      </b>
      <button onclick="closeNotificationSettingsModal()" style="background:transparent; border:none; color:#94a3b8; font-size:16px; cursor:pointer;">✕</button>
    </div>
    
    <div style="padding:20px; display:flex; flex-direction:column; gap:16px; max-height:75vh; overflow-y:auto; font-size:13px; color:#cbd5e1;">
      <!-- Master Sound Toggle -->
      <div style="display:flex; justify-content:space-between; align-items:center; padding:12px; background:#070d18; border:1px solid #1a273c; border-radius:8px;">
        <div>
          <b style="color:#f8fafc;">Audio Synthesizer (Web Audio API)</b>
          <div style="font-size:11px; color:#64748b; margin-top:2px;">Plays crisp multi-tone chimes for orders, targets, and alerts (Zero external audio files).</div>
        </div>
        <input type="checkbox" id="cfg-sound-enabled" checked onchange="updateSettingsField('sound_enabled', this.checked)" style="transform:scale(1.3); cursor:pointer;">
      </div>

      <!-- Volume Slider -->
      <div style="padding:12px; background:#070d18; border:1px solid #1a273c; border-radius:8px;">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
          <b style="color:#f8fafc;">Sound Volume</b>
          <span id="cfg-volume-display" style="font-family:monospace; color:#38bdf8; font-weight:700;">70%</span>
        </div>
        <input type="range" id="cfg-sound-volume" min="0" max="100" value="70" oninput="updateSettingsField('sound_volume', this.value / 100); document.getElementById('cfg-volume-display').textContent = this.value + '%';" style="width:100%; cursor:pointer;">
        
        <!-- Quick Preview Buttons -->
        <div style="display:flex; flex-wrap:wrap; gap:6px; margin-top:10px;">
          <button type="button" onclick="soundEngine.play('entry')" class="btn-secondary" style="font-size:10px; padding:4px 8px;">▶ Entry Chime</button>
          <button type="button" onclick="soundEngine.play('target')" class="btn-secondary" style="font-size:10px; padding:4px 8px; color:#4ade80;">▶ Target Arpeggio</button>
          <button type="button" onclick="soundEngine.play('stop_loss')" class="btn-secondary" style="font-size:10px; padding:4px 8px; color:#fb7185;">▶ Stop Loss Tone</button>
          <button type="button" onclick="soundEngine.play('rejected')" class="btn-secondary" style="font-size:10px; padding:4px 8px; color:#f87171;">▶ Rejection Buzz</button>
          <button type="button" onclick="soundEngine.play('system')" class="btn-secondary" style="font-size:10px; padding:4px 8px; color:#38bdf8;">▶ System Ping</button>
        </div>
      </div>

      <!-- In-App Toast Toggle -->
      <div style="display:flex; justify-content:space-between; align-items:center; padding:12px; background:#070d18; border:1px solid #1a273c; border-radius:8px;">
        <div>
          <b style="color:#f8fafc;">In-App Floating Toasts</b>
          <div style="font-size:11px; color:#64748b; margin-top:2px;">Slide-in visual alerts in top-right corner on live trade executions.</div>
        </div>
        <input type="checkbox" id="cfg-toast-enabled" checked onchange="updateSettingsField('toast_enabled', this.checked)" style="transform:scale(1.3); cursor:pointer;">
      </div>

      <!-- Desktop Push Notifications -->
      <div style="display:flex; justify-content:space-between; align-items:center; padding:12px; background:#070d18; border:1px solid #1a273c; border-radius:8px;">
        <div>
          <b style="color:#f8fafc;">Browser Desktop Push Notifications</b>
          <div style="font-size:11px; color:#64748b; margin-top:2px;">Receive native desktop OS popups even when browser tab is in background.</div>
        </div>
        <button type="button" onclick="requestDesktopNotificationPermission()" class="btn-primary" style="font-size:11px; padding:5px 12px; background:#0284c7;">
          Request Permission
        </button>
      </div>

      <!-- Category Alert Toggles -->
      <div style="padding:12px; background:#070d18; border:1px solid #1a273c; border-radius:8px;">
        <b style="color:#f8fafc; margin-bottom:8px; display:block;">Active Alert Categories</b>
        <div style="display:flex; flex-direction:column; gap:8px;">
          <label style="display:flex; align-items:center; gap:8px; cursor:pointer;">
            <input type="checkbox" id="cfg-cat-trade" checked onchange="updateSettingsField('trade_alerts_enabled', this.checked)">
            <span>Trade Executions &amp; Exits (Entry, SL, Target, P&amp;L)</span>
          </label>
          <label style="display:flex; align-items:center; gap:8px; cursor:pointer;">
            <input type="checkbox" id="cfg-cat-ai" checked onchange="updateSettingsField('ai_intelligence_enabled', this.checked)">
            <span>AI Intelligence Alerts (Breakout scans, Signal setups)</span>
          </label>
          <label style="display:flex; align-items:center; gap:8px; cursor:pointer;">
            <input type="checkbox" id="cfg-cat-system" checked onchange="updateSettingsField('system_alerts_enabled', this.checked)">
            <span>System &amp; Risk Alerts (Dhan API disconnect, Rejections, Risk limit)</span>
          </label>
        </div>
      </div>
    </div>

    <div style="padding:12px 20px; background:#070d18; border-top:1px solid #1e293b; display:flex; justify-content:flex-end;">
      <button type="button" onclick="closeNotificationSettingsModal()" class="btn-primary" style="font-size:12px; padding:6px 18px;">Done</button>
    </div>
  </div>
</div>

<!-- Instant Test Scenario Simulation Modal -->
<div id="notification-test-modal" class="modal-backdrop" onclick="closeTestNotificationModal(event)" style="display:none; position:fixed; inset:0; background:rgba(2,6,23,0.75); backdrop-filter:blur(4px); z-index:99998; align-items:center; justify-content:center;">
  <div class="modal-card" onclick="event.stopPropagation()" style="background:#090f1d; border:1px solid #1e314e; border-radius:14px; max-width:480px; width:92%; padding:0; overflow:hidden;">
    <div style="padding:16px 20px; background:#0d1629; border-bottom:1px solid #1e293b; display:flex; justify-content:space-between; align-items:center;">
      <b style="font-size:15px; color:#f8fafc; display:flex; align-items:center; gap:8px;">
        <span>⚡</span> Simulate Real-Time Notification Events
      </b>
      <button onclick="closeTestNotificationModal()" style="background:transparent; border:none; color:#94a3b8; font-size:16px; cursor:pointer;">✕</button>
    </div>
    
    <div style="padding:20px; display:flex; flex-direction:column; gap:10px;">
      <p style="font-size:12px; color:#94a3b8; margin:0 0 10px 0;">
        Test and verify sound synthesis, drawer feeds, floating toast cards, and push notifications with institutional simulated events:
      </p>

      <button type="button" onclick="triggerSimulatedEvent('ENTRY')" class="btn-secondary" style="text-align:left; padding:12px; display:flex; align-items:center; justify-content:space-between; background:#071a12; border-color:#16a34a; cursor:pointer;">
        <div>
          <b style="color:#4ade80; display:block;">1. NEW TRADE EXECUTED [BUY]</b>
          <span style="font-size:11px; color:#86efac;">NIFTY CE @ ₹125.50 · SL: ₹105 · Target: ₹165 · Conf: 86%</span>
        </div>
        <span style="font-size:18px;">🛒</span>
      </button>

      <button type="button" onclick="triggerSimulatedEvent('TARGET')" class="btn-secondary" style="text-align:left; padding:12px; display:flex; align-items:center; justify-content:space-between; background:#071a12; border-color:#16a34a; cursor:pointer;">
        <div>
          <b style="color:#4ade80; display:block;">2. TARGET ACHIEVED [+₹2,850]</b>
          <span style="font-size:11px; color:#86efac;">NIFTY CE · Exit ₹165 · Target Hit · Net P&amp;L +₹2,850</span>
        </div>
        <span style="font-size:18px;">🎯</span>
      </button>

      <button type="button" onclick="triggerSimulatedEvent('STOP_LOSS')" class="btn-secondary" style="text-align:left; padding:12px; display:flex; align-items:center; justify-content:space-between; background:#240c11; border-color:#ef4444; cursor:pointer;">
        <div>
          <b style="color:#f87171; display:block;">3. STOP LOSS HIT [-₹1,450]</b>
          <span style="font-size:11px; color:#fca5a5;">BANKNIFTY PE · Exit ₹95 · Trailing SL Triggered</span>
        </div>
        <span style="font-size:18px;">🛑</span>
      </button>

      <button type="button" onclick="triggerSimulatedEvent('REJECTED')" class="btn-secondary" style="text-align:left; padding:12px; display:flex; align-items:center; justify-content:space-between; background:#240c11; border-color:#ef4444; cursor:pointer;">
        <div>
          <b style="color:#f87171; display:block;">4. ORDER REJECTED [CRITICAL]</b>
          <span style="font-size:11px; color:#fca5a5;">BANKNIFTY FUTURES · Broker rejection / Margin check</span>
        </div>
        <span style="font-size:18px;">⚠️</span>
      </button>

      <button type="button" onclick="triggerSimulatedEvent('BROKER_DISCONNECT')" class="btn-secondary" style="text-align:left; padding:12px; display:flex; align-items:center; justify-content:space-between; background:#241808; border-color:#f59e0b; cursor:pointer;">
        <div>
          <b style="color:#fbbf24; display:block;">5. BROKER DISCONNECT ALERT</b>
          <span style="font-size:11px; color:#fcd34d;">Dhan API WebSocket disconnected · Auto-reconnecting</span>
        </div>
        <span style="font-size:18px;">🔌</span>
      </button>

      <button type="button" onclick="triggerSimulatedEvent('AI_INTEL')" class="btn-secondary" style="text-align:left; padding:12px; display:flex; align-items:center; justify-content:space-between; background:#0c192e; border-color:#0284c7; cursor:pointer;">
        <div>
          <b style="color:#38bdf8; display:block;">6. AI INTELLIGENCE ALERT</b>
          <span style="font-size:11px; color:#7dd3fc;">RELIANCE · Bullish Breakout Confirmed (91% Conf)</span>
        </div>
        <span style="font-size:18px;">🧠</span>
      </button>
    </div>

    <div style="padding:12px 20px; background:#070d18; border-top:1px solid #1e293b; display:flex; justify-content:flex-end;">
      <button type="button" onclick="closeTestNotificationModal()" class="btn-secondary" style="font-size:12px; padding:6px 14px;">Close</button>
    </div>
  </div>
</div>
'''
    js_anchor = '<!-- ==================== FRONTEND JAVASCRIPT LOGIC ==================== -->'
    if js_anchor in html and 'notification-drawer' not in html:
        html = html.replace(js_anchor, markup + '\n' + js_anchor, 1)
        print('4. Drawer, Modals, and Toasts markup injected successfully.')
    else:
        print('4. Drawer markup already present or anchor missing.')

    # 5. WebSocket Hook in connectTickStream
    ws_hook = '''
        } else if (msg.type === 'trade_notification') {
          // Live Trade & Risk Notification Hook
          handleIncomingTradeNotification(msg.data);
'''
    init_hook_anchor = "if (msg.latest) {"
    init_notif_code = "if (msg.unread_notifications !== undefined) updateNotificationBadge(msg.unread_notifications);\n          "
    if init_hook_anchor in html and 'msg.unread_notifications' not in html:
        html = html.replace(init_hook_anchor, init_notif_code + init_hook_anchor, 1)
        print('5a. WS init hook injected.')

    ws_tick_anchor = "} else if (msg.type === 'tick') {"
    if ws_tick_anchor in html and 'handleIncomingTradeNotification' not in html:
        html = html.replace(ws_tick_anchor, ws_hook + "        " + ws_tick_anchor, 1)
        print('5b. WS message hook injected successfully.')
    else:
        print('5b. WS hook already present or anchor missing.')

    # 6. JavaScript Implementation before </script>
    js_code = '''
// ==================== REAL-TIME SMART NOTIFICATION SYSTEM ====================

// 1. Institutional Web Audio Synthesizer (Zero External Dependencies)
class WebAudioSynthesizer {
  constructor() {
    this.ctx = null;
    this.volume = 0.7;
    this.enabled = true;
  }
  init() {
    if (!this.ctx) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (AudioCtx) this.ctx = new AudioCtx();
    }
    if (this.ctx && this.ctx.state === 'suspended') {
      this.ctx.resume();
    }
  }
  play(type) {
    if (!this.enabled) return;
    try {
      this.init();
      if (!this.ctx) return;
      const now = this.ctx.currentTime;
      const masterGain = this.ctx.createGain();
      masterGain.gain.setValueAtTime(this.volume, now);
      masterGain.connect(this.ctx.destination);

      if (type === 'entry') {
        // Ascending pleasant chime (E5 -> A5 -> C#6)
        const freqs = [659.25, 880.00, 1108.73];
        freqs.forEach((freq, idx) => {
          const osc = this.ctx.createOscillator();
          const gain = this.ctx.createGain();
          osc.type = 'sine';
          osc.frequency.setValueAtTime(freq, now + idx * 0.1);
          gain.gain.setValueAtTime(0, now + idx * 0.1);
          gain.gain.linearRampToValueAtTime(0.4, now + idx * 0.1 + 0.02);
          gain.gain.exponentialRampToValueAtTime(0.001, now + idx * 0.1 + 0.45);
          osc.connect(gain);
          gain.connect(masterGain);
          osc.start(now + idx * 0.1);
          osc.stop(now + idx * 0.1 + 0.5);
        });
      } else if (type === 'target') {
        // Joyful triumphant arpeggio (C5 -> E5 -> G5 -> C6)
        const freqs = [523.25, 659.25, 783.99, 1046.50];
        freqs.forEach((freq, idx) => {
          const osc = this.ctx.createOscillator();
          const gain = this.ctx.createGain();
          osc.type = 'triangle';
          osc.frequency.setValueAtTime(freq, now + idx * 0.09);
          gain.gain.setValueAtTime(0, now + idx * 0.09);
          gain.gain.linearRampToValueAtTime(0.5, now + idx * 0.09 + 0.02);
          gain.gain.exponentialRampToValueAtTime(0.001, now + idx * 0.09 + 0.55);
          osc.connect(gain);
          gain.connect(masterGain);
          osc.start(now + idx * 0.09);
          osc.stop(now + idx * 0.09 + 0.6);
        });
      } else if (type === 'stop_loss') {
        // Cautionary descending tone (D5 -> A4)
        const freqs = [587.33, 440.00];
        freqs.forEach((freq, idx) => {
          const osc = this.ctx.createOscillator();
          const gain = this.ctx.createGain();
          osc.type = 'sine';
          osc.frequency.setValueAtTime(freq, now + idx * 0.15);
          gain.gain.setValueAtTime(0, now + idx * 0.15);
          gain.gain.linearRampToValueAtTime(0.4, now + idx * 0.15 + 0.02);
          gain.gain.exponentialRampToValueAtTime(0.001, now + idx * 0.15 + 0.4);
          osc.connect(gain);
          gain.connect(masterGain);
          osc.start(now + idx * 0.15);
          osc.stop(now + idx * 0.15 + 0.45);
        });
      } else if (type === 'rejected') {
        // Distinct alert buzz (square/sawtooth double pulse)
        [0, 0.16].forEach(startOffset => {
          const osc = this.ctx.createOscillator();
          const gain = this.ctx.createGain();
          osc.type = 'sawtooth';
          osc.frequency.setValueAtTime(260, now + startOffset);
          gain.gain.setValueAtTime(0, now + startOffset);
          gain.gain.linearRampToValueAtTime(0.35, now + startOffset + 0.02);
          gain.gain.exponentialRampToValueAtTime(0.001, now + startOffset + 0.13);
          osc.connect(gain);
          gain.connect(masterGain);
          osc.start(now + startOffset);
          osc.stop(now + startOffset + 0.14);
        });
      } else if (type === 'system') {
        // Crisp high-pitch double ping (B5)
        [0, 0.13].forEach(startOffset => {
          const osc = this.ctx.createOscillator();
          const gain = this.ctx.createGain();
          osc.type = 'sine';
          osc.frequency.setValueAtTime(987.77, now + startOffset);
          gain.gain.setValueAtTime(0, now + startOffset);
          gain.gain.linearRampToValueAtTime(0.35, now + startOffset + 0.01);
          gain.gain.exponentialRampToValueAtTime(0.001, now + startOffset + 0.18);
          osc.connect(gain);
          gain.connect(masterGain);
          osc.start(now + startOffset);
          osc.stop(now + startOffset + 0.2);
        });
      }
    } catch (err) {
      console.warn('Sound synthesis error:', err);
    }
  }
}

const soundEngine = new WebAudioSynthesizer();

// 2. Notification State
let notifList = [];
let notifUnreadCount = 0;
let notifActiveCategory = 'all';
let notifActivePriority = 'ALL';
let notifSearchQuery = '';
let notifSettings = {
  sound_enabled: true,
  sound_volume: 0.7,
  toast_enabled: true,
  desktop_notifications_enabled: false,
  trade_alerts_enabled: true,
  ai_intelligence_enabled: true,
  system_alerts_enabled: true
};

// 3. Drawer Toggle
function toggleNotificationCenter(forceState) {
  const drawer = document.getElementById('notification-drawer');
  const backdrop = document.getElementById('notification-backdrop');
  if (!drawer || !backdrop) return;
  
  const shouldOpen = (forceState !== undefined) ? forceState : !drawer.classList.contains('open');
  if (shouldOpen) {
    soundEngine.init(); // Unlock AudioContext on user interaction
    drawer.classList.add('open');
    backdrop.classList.add('open');
    renderNotificationsFeed();
  } else {
    drawer.classList.remove('open');
    backdrop.classList.remove('open');
  }
}

// 4. Fetch Notifications from REST API
async function fetchNotifications() {
  try {
    const res = await fetch('/api/notifications?limit=60');
    if (!res.ok) return;
    const data = await res.json();
    notifList = data.notifications || [];
    notifUnreadCount = data.unread_count || 0;
    updateNotificationBadge(notifUnreadCount);
    updateNotificationStats(data.total_count, notifUnreadCount);
    renderNotificationsFeed();
  } catch (err) {
    console.warn('Failed to load notifications:', err);
  }
}

// 5. Update Badge UI
function updateNotificationBadge(count) {
  notifUnreadCount = Math.max(0, count);
  const bellBadge = document.getElementById('notif-badge-count');
  const bellBtn = document.getElementById('btn-notification-bell');
  const sidebarBadge = document.getElementById('sidebar-notif-badge');
  const drawerPill = document.getElementById('drawer-unread-pill');

  if (bellBadge) bellBadge.textContent = notifUnreadCount;
  if (sidebarBadge) {
    sidebarBadge.textContent = notifUnreadCount;
    sidebarBadge.style.display = notifUnreadCount > 0 ? 'inline-block' : 'none';
  }
  if (drawerPill) {
    drawerPill.textContent = `${notifUnreadCount} NEW`;
    drawerPill.style.display = notifUnreadCount > 0 ? 'inline-block' : 'none';
  }

  if (bellBtn) {
    if (notifUnreadCount > 0) {
      bellBtn.classList.add('has-unread');
    } else {
      bellBtn.classList.remove('has-unread');
    }
  }
}

function updateNotificationStats(total, unread) {
  const totEl = document.getElementById('stat-notif-total');
  const unreadEl = document.getElementById('stat-notif-unread');
  if (totEl) totEl.textContent = total !== undefined ? total : notifList.length;
  if (unreadEl) unreadEl.textContent = unread !== undefined ? unread : notifUnreadCount;
}

// 6. Incoming Live WebSocket Event Handler
function handleIncomingTradeNotification(notif) {
  if (!notif) return;

  // Add to top of list
  notifList.unshift(notif);
  if (!notif.is_read) {
    notifUnreadCount++;
    updateNotificationBadge(notifUnreadCount);
  }
  updateNotificationStats();

  // Play synthesized audio
  if (notifSettings.sound_enabled) {
    soundEngine.play(notif.sound_effect || 'entry');
  }

  // Display In-App Floating Toast
  if (notifSettings.toast_enabled) {
    showNotificationToast(notif);
  }

  // Display Browser Desktop Push Notification
  if (notifSettings.desktop_notifications_enabled) {
    showDesktopNotification(notif);
  }

  // Re-render feed if drawer is currently open
  const drawer = document.getElementById('notification-drawer');
  if (drawer && drawer.classList.contains('open')) {
    renderNotificationsFeed();
  }
}

// 7. Render Notification Card (Exact match to uploaded mockup image)
function renderNotificationCardHtml(n) {
  const title = (n.title || '').toUpperCase();
  const isTarget = title.includes('TARGET');
  const isSL = title.includes('STOP LOSS');
  const isRejected = title.includes('REJECTED');
  const isEntry = title.includes('NEW TRADE') || (!isTarget && !isSL && !isRejected && n.action === 'BUY');

  let themeClass = 'theme-entry';
  let pillClass = 'buy';
  let pillText = n.action || 'ALERT';
  let headlineHtml = '';
  let subText = 'Illustrative example · Paper execution';

  if (isEntry) {
    themeClass = 'theme-entry';
    pillClass = n.action === 'SELL' ? 'sell' : 'buy';
    pillText = n.action || 'BUY';
    const instrumentDisplay = n.contract || n.instrument || 'NIFTY CE';
    headlineHtml = `<div class="notif-card-headline green">${instrumentDisplay}</div>`;
    subText = 'Illustrative example · Not a live trade';
  } else if (isTarget) {
    themeClass = 'theme-target';
    pillClass = 'exit';
    pillText = 'EXIT';
    const pnlVal = n.net_pnl ? `+ ₹${Math.abs(n.net_pnl).toLocaleString('en-IN')}` : '+ ₹2,850';
    headlineHtml = `<div class="notif-card-headline green">${pnlVal}</div>`;
    subText = 'Illustrative net P&L';
  } else if (isSL) {
    themeClass = 'theme-stoploss';
    pillClass = 'critical';
    pillText = 'SL EXIT';
    const pnlVal = n.net_pnl ? `- ₹${Math.abs(n.net_pnl).toLocaleString('en-IN')}` : '- ₹1,450';
    headlineHtml = `<div class="notif-card-headline red">${pnlVal}</div>`;
    subText = 'Capital protection triggered';
  } else if (isRejected) {
    themeClass = 'theme-rejected';
    pillClass = 'critical';
    pillText = 'CRITICAL';
    const symbol = n.contract || n.instrument || 'BANKNIFTY FUTURES';
    headlineHtml = `<div class="notif-card-headline dark">${symbol}</div>`;
    subText = 'Order execution rejected';
  } else if (n.category === 'ai_intelligence') {
    themeClass = 'theme-ai-intel';
    pillClass = 'info';
    pillText = 'RESEARCH';
    const sym = n.instrument || 'MARKET SCANNER';
    headlineHtml = `<div class="notif-card-headline dark" style="color:#0369a1;">${sym}</div>`;
    subText = 'AI Multi-Timeframe Signal';
  } else {
    themeClass = 'theme-system';
    pillClass = 'warning';
    pillText = n.priority || 'SYSTEM';
    headlineHtml = `<div class="notif-card-headline dark">${n.title}</div>`;
    subText = 'Risk & Terminal Telemetry';
  }

  // Rows logic matching screenshot
  let rowsHtml = '';
  if (isEntry) {
    rowsHtml = `
      <div class="notif-card-row-item"><span>Entry Price:</span> <b>₹${(n.entry_price || 125.50).toFixed(2)}</b></div>
      <div class="notif-card-row-item"><span>Quantity:</span> <b>${n.quantity || 75}</b></div>
      ${n.stop_loss ? `<div class="notif-card-row-item"><span>Stop Loss:</span> <b>₹${n.stop_loss.toFixed(2)}</b></div>` : ''}
      ${n.target_price ? `<div class="notif-card-row-item"><span>Target:</span> <b>₹${n.target_price.toFixed(2)}</b></div>` : ''}
      <div class="notif-card-row-item"><span>AI Confidence:</span> <b>${((n.ai_confidence || 0.86) * 100).toFixed(0)}%</b></div>
    `;
  } else if (isTarget || isSL) {
    const exitPrice = n.exit_price ? `₹${n.exit_price.toFixed(2)}` : '₹165';
    rowsHtml = `
      <div class="notif-card-row-item"><b>${n.contract || n.instrument || 'NIFTY CE'} · Exit ${exitPrice}</b></div>
      <div class="notif-card-row-item"><span>Reason:</span> <b>${n.exit_reason || 'Target Hit'}</b></div>
      ${n.gross_pnl !== undefined ? `<div class="notif-card-row-item" style="font-size:12px; color:#4b5563;"><span>Gross: ₹${n.gross_pnl.toFixed(2)}</span> · <span>Charges: ₹${(n.charges || 0).toFixed(2)}</span></div>` : ''}
    `;
  } else if (isRejected) {
    rowsHtml = `
      <div class="notif-card-row-item"><span>Reason:</span> <b>${n.message || 'Broker rejection'}</b></div>
      <div class="notif-card-row-item"><span>Action:</span> <b>Check order status and position reconciliation.</b></div>
    `;
  } else {
    rowsHtml = `
      <div class="notif-card-row-item"><span>Detail:</span> <b>${n.message || ''}</b></div>
      ${n.strategy_name ? `<div class="notif-card-row-item"><span>Strategy:</span> <b>${n.strategy_name}</b></div>` : ''}
    `;
  }

  // Format time (e.g. "10:32:15 AM")
  let timeStr = n.timestamp || '';
  try {
    const d = new Date(n.timestamp);
    if (!isNaN(d.getTime())) {
      timeStr = d.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: true });
    }
  } catch(e) {}

  const unreadIndicator = !n.is_read ? `<span style="display:inline-block; width:8px; height:8px; background:#ef4444; border-radius:50%; margin-right:6px;" title="Unread"></span>` : '';

  return `
    <div class="notif-card ${themeClass}" id="card-notif-${n.id}">
      <div class="notif-card-top">
        <div class="notif-card-event-title">${unreadIndicator}${n.title || 'NOTIFICATION'}</div>
        <span class="notif-card-pill ${pillClass}">${pillText}</span>
      </div>
      ${headlineHtml}
      <div class="notif-card-subtitle">${subText}</div>
      <div class="notif-card-rows">
        ${rowsHtml}
      </div>
      <div class="notif-card-footer">
        <span>${timeStr}</span>
        <div>
          ${!n.is_read ? `<button type="button" class="notif-card-action-btn" onclick="markNotificationAsRead('${n.id}', event)">✓ Mark Read</button>` : ''}
        </div>
      </div>
    </div>
  `;
}

// 8. Render Feed in Drawer
function renderNotificationsFeed() {
  const container = document.getElementById('notif-cards-container');
  if (!container) return;

  let filtered = notifList.filter(n => {
    // Category filter
    if (notifActiveCategory !== 'all' && n.category !== notifActiveCategory) return false;
    // Priority filter
    if (notifActivePriority !== 'ALL' && n.priority !== notifActivePriority) return false;
    // Search query
    if (notifSearchQuery) {
      const q = notifSearchQuery.toLowerCase();
      const combined = `${n.title} ${n.message} ${n.instrument} ${n.contract} ${n.action} ${n.strategy_name} ${n.exit_reason}`.toLowerCase();
      if (!combined.includes(q)) return false;
    }
    return true;
  });

  if (filtered.length === 0) {
    container.innerHTML = `
      <div style="text-align:center; padding:60px 20px; color:#64748b;">
        <div style="font-size:36px; margin-bottom:10px; opacity:0.6;">🔔</div>
        <b style="font-size:14px; color:#94a3b8; display:block;">No Notifications Found</b>
        <div style="font-size:12px; margin-top:4px;">No events matching your selected filter criteria.</div>
      </div>
    `;
    return;
  }

  container.innerHTML = filtered.map(n => renderNotificationCardHtml(n)).join('');
}

// 9. In-App Floating Toast Alerts
function showNotificationToast(n) {
  const container = document.getElementById('notification-toast-container');
  if (!container) return;

  const toast = document.createElement('div');
  toast.className = 'notif-toast';
  toast.innerHTML = renderNotificationCardHtml(n) + `<div class="toast-progress-bar"></div>`;
  
  toast.onclick = function() {
    toggleNotificationCenter(true);
    toast.remove();
  };

  container.prepend(toast);

  // Auto remove after 6 seconds
  setTimeout(() => {
    toast.classList.add('fade-out');
    setTimeout(() => {
      if (toast.parentNode) toast.remove();
    }, 320);
  }, 6000);
}

// 10. Filter Tabs and Search
function setNotificationCategoryFilter(cat) {
  notifActiveCategory = cat;
  document.querySelectorAll('.notif-tab').forEach(t => t.classList.remove('active'));
  const btn = document.getElementById('tab-cat-' + cat);
  if (btn) btn.classList.add('active');
  renderNotificationsFeed();
}

function onNotificationPriorityChange(val) {
  notifActivePriority = val;
  renderNotificationsFeed();
}

function onNotificationSearch(val) {
  notifSearchQuery = (val || '').trim();
  renderNotificationsFeed();
}

// 11. Mark Read & Clear
async function markNotificationAsRead(id, ev) {
  if (ev) ev.stopPropagation();
  try {
    await fetch('/api/notifications/mark-read', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ notification_ids: [id] })
    });
    const found = notifList.find(x => x.id === id);
    if (found && !found.is_read) {
      found.is_read = 1;
      updateNotificationBadge(notifUnreadCount - 1);
      renderNotificationsFeed();
    }
  } catch(e) {
    console.error(e);
  }
}

async function markAllNotificationsAsRead() {
  try {
    await fetch('/api/notifications/mark-all-read', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({})
    });
    notifList.forEach(n => { n.is_read = 1; });
    updateNotificationBadge(0);
    renderNotificationsFeed();
  } catch(e) {
    console.error(e);
  }
}

async function clearAllNotificationsPrompt() {
  if (!confirm('Are you sure you want to clear all read notifications?')) return;
  try {
    await fetch('/api/notifications/clear', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ category: notifActiveCategory !== 'all' ? notifActiveCategory : null, clear_all: true })
    });
    fetchNotifications();
  } catch(e) {
    console.error(e);
  }
}

// 12. Settings Modal & Audio Toggles
function openNotificationSettingsModal() {
  const m = document.getElementById('notification-settings-modal');
  if (m) m.style.display = 'flex';
}

function closeNotificationSettingsModal(ev) {
  if (ev && ev.target && ev.target.id !== 'notification-settings-modal') return;
  const m = document.getElementById('notification-settings-modal');
  if (m) m.style.display = 'none';
}

function toggleSoundFromDrawer() {
  soundEngine.enabled = !soundEngine.enabled;
  const icon = document.getElementById('drawer-sound-icon');
  const stat = document.getElementById('stat-notif-audio');
  if (icon) icon.textContent = soundEngine.enabled ? '🔊' : '🔇';
  if (stat) {
    stat.textContent = soundEngine.enabled ? 'Active' : 'Muted';
    stat.style.color = soundEngine.enabled ? '#4ade80' : '#f87171';
  }
  updateSettingsField('sound_enabled', soundEngine.enabled);
}

async function updateSettingsField(field, value) {
  if (field === 'sound_enabled') soundEngine.enabled = Boolean(value);
  if (field === 'sound_volume') soundEngine.volume = parseFloat(value);
  notifSettings[field] = value;

  try {
    await fetch('/api/notifications/settings', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ [field]: value })
    });
  } catch(e) {
    console.warn('Failed to sync notification settings:', e);
  }
}

async function fetchNotificationSettings() {
  try {
    const res = await fetch('/api/notifications/settings');
    if (!res.ok) return;
    const data = await res.json();
    notifSettings = { ...notifSettings, ...data };
    soundEngine.enabled = Boolean(notifSettings.sound_enabled);
    soundEngine.volume = parseFloat(notifSettings.sound_volume || 0.7);

    // Sync modal checkboxes
    const sndChk = document.getElementById('cfg-sound-enabled');
    if (sndChk) sndChk.checked = soundEngine.enabled;
    const volSld = document.getElementById('cfg-sound-volume');
    if (volSld) volSld.value = Math.round(soundEngine.volume * 100);
    const volDisp = document.getElementById('cfg-volume-display');
    if (volDisp) volDisp.textContent = Math.round(soundEngine.volume * 100) + '%';
    const toastChk = document.getElementById('cfg-toast-enabled');
    if (toastChk) toastChk.checked = Boolean(notifSettings.toast_enabled);
  } catch(e) {}
}

// 13. Desktop Push Notifications
async function requestDesktopNotificationPermission() {
  if (!('Notification' in window)) {
    alert('This browser does not support desktop notifications.');
    return;
  }
  const perm = await Notification.requestPermission();
  if (perm === 'granted') {
    alert('✓ Browser Desktop Notifications Enabled! You will receive system popups on trade events.');
    updateSettingsField('desktop_notifications_enabled', true);
  } else {
    alert('Permission denied or dismissed by browser.');
  }
}

function showDesktopNotification(n) {
  if (!('Notification' in window) || Notification.permission !== 'granted') return;
  try {
    const title = `${n.title}: ${n.instrument || n.contract || ''}`;
    const body = n.message || (n.action ? `${n.action} @ ₹${n.entry_price || n.exit_price}` : 'Trade Event');
    new Notification(title, {
      body: body,
      icon: '/static/favicon.ico'
    });
  } catch(e) {}
}

// 14. Quick Test Simulation Modal
function openTestNotificationModal() {
  const m = document.getElementById('notification-test-modal');
  if (m) m.style.display = 'flex';
}

function closeTestNotificationModal(ev) {
  if (ev && ev.target && ev.target.id !== 'notification-test-modal') return;
  const m = document.getElementById('notification-test-modal');
  if (m) m.style.display = 'none';
}

async function triggerSimulatedEvent(eventType) {
  try {
    soundEngine.init(); // unlock audio on button press
    const res = await fetch('/api/notifications/test-event', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ event_type: eventType })
    });
    const data = await res.json();
    if (data.status === 'SUCCESS' && data.notification) {
      // In case WebSocket is not connected yet, manually feed UI
      if (!tickSocket || tickSocket.readyState !== WebSocket.OPEN) {
        handleIncomingTradeNotification(data.notification);
      }
    }
  } catch(err) {
    alert('Failed to trigger test event: ' + err.message);
  }
}

// 15. Initial Load
window.addEventListener('load', () => {
  fetchNotifications();
  fetchNotificationSettings();
});
'''
    script_close_anchor = '</script>'
    if script_close_anchor in html and 'WebAudioSynthesizer' not in html:
        # replace the last occurrence of </script>
        last_idx = html.rfind(script_close_anchor)
        html = html[:last_idx] + js_code + '\n' + html[last_idx:]
        print('6. JS code injected successfully.')
    else:
        print('6. JS code already present or anchor missing.')

    with open('AI_Trading_Agent_Localhost_v1/static/index.html', 'w', encoding='utf-8') as f:
        f.write(html)
    print('ALL UI COMPONENTS INJECTED SUCCESSFULLY INTO static/index.html!')

if __name__ == '__main__':
    main()
