// Advance Link Plus — HA panel (Lit, no build step)
import {
  LitElement,
  html,
  css,
  nothing,
} from "/advancelinkplus/lit.js";

const API = "/api/advancelinkplus";

class HaPanelAdvancelinkplus extends LitElement {
  static properties = {
    hass: { type: Object },
    panel: { type: Object },
    narrow: { type: Boolean },
    _view: { state: true },   // "groups" | "group" | "scene"
    _running: { state: true },
    _groupId: { state: true },
    _sceneId: { state: true },
    _groups: { state: true },
    _group: { state: true },
    _scene: { state: true },
    _switches: { state: true },
    _statusList: { state: true },
    _loading: { state: true },
    _saving: { state: true },
    _error: { state: true },
    _newGroupName: { state: true },
    _sceneName: { state: true },
    _sceneOperationType: { state: true }, // 0=custom, 1=all off, 2=all on (prev brightness)
    _sceneCommands: { state: true }, // Map<switchId, {operationStatus:bool, brightness?:number}>
    _sceneSwitchIds: { state: true }, // Set<switchId>
  };

  static styles = css`
    :host {
      display: block;
      padding: 16px;
      max-width: 900px;
      margin: 0 auto;
    }
    h1 {
      font-size: 1.5rem;
      font-weight: 500;
      margin: 0 0 16px;
      color: var(--primary-text-color);
    }
    h2 {
      font-size: 1.1rem;
      font-weight: 500;
      margin: 16px 0 8px;
      color: var(--secondary-text-color);
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }
    .card-row {
      display: flex;
      align-items: center;
      padding: 12px 16px;
      border-bottom: 1px solid var(--divider-color);
      gap: 8px;
    }
    .card-row:last-child { border-bottom: none; }
    .card-row .label {
      flex: 1;
      font-size: 1rem;
      color: var(--primary-text-color);
    }
    .actions { display: flex; gap: 4px; }
    .btn {
      cursor: pointer;
      padding: 6px 14px;
      border-radius: 4px;
      border: none;
      font-size: 0.875rem;
      font-weight: 500;
      background: var(--primary-color);
      color: var(--text-primary-color, #fff);
    }
    .btn:disabled { opacity: 0.5; cursor: default; }
    .btn.secondary {
      background: var(--secondary-background-color);
      color: var(--primary-text-color);
    }
    .btn.success {
      background: var(--success-color, #4caf50);
      color: #fff;
    }
    .btn.danger {
      background: var(--error-color, #b00020);
      color: #fff;
    }
    .btn.small { padding: 4px 10px; font-size: 0.8rem; }
    .back-btn {
      display: flex;
      align-items: center;
      gap: 4px;
      cursor: pointer;
      background: none;
      border: none;
      color: var(--primary-color);
      font-size: 0.9rem;
      padding: 0;
      margin-bottom: 12px;
    }
    .loading, .error {
      padding: 16px;
      text-align: center;
      color: var(--secondary-text-color);
    }
    .error { color: var(--error-color, #b00020); }
    .add-row {
      padding: 12px 16px;
      display: flex;
      gap: 8px;
      align-items: center;
    }
    .add-row input, .field input {
      flex: 1;
      padding: 8px 10px;
      border: 1px solid var(--divider-color);
      border-radius: 4px;
      background: var(--card-background-color);
      color: var(--primary-text-color);
      font-size: 0.95rem;
    }
    .field {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-bottom: 8px;
    }
    .field label {
      min-width: 80px;
      font-size: 0.9rem;
      color: var(--secondary-text-color);
    }
    .switch-row {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
      padding: 10px 16px;
      border-bottom: 1px solid var(--divider-color);
    }
    .switch-row:last-child { border-bottom: none; }
    .switch-name { flex: 1; min-width: 120px; font-size: 0.95rem; }
    .toggle-group { display: flex; gap: 4px; }
    .toggle-group button {
      padding: 4px 10px;
      border: 1px solid var(--divider-color);
      border-radius: 4px;
      cursor: pointer;
      font-size: 0.8rem;
      background: var(--secondary-background-color);
      color: var(--primary-text-color);
    }
    .toggle-group button.active-on {
      background: var(--primary-color);
      color: var(--text-primary-color, #fff);
      border-color: var(--primary-color);
    }
    .toggle-group button.active-off {
      background: var(--disabled-color, #888);
      color: #fff;
      border-color: var(--disabled-color, #888);
    }
    .slider-wrap {
      display: flex;
      align-items: center;
      gap: 8px;
      min-width: 180px;
    }
    .slider-wrap input[type=range] { flex: 1; }
    .slider-val { min-width: 36px; text-align: right; font-size: 0.85rem; }
    .checkbox-row {
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 8px 16px;
      border-bottom: 1px solid var(--divider-color);
    }
    .checkbox-row:last-child { border-bottom: none; }
    ha-card { margin-bottom: 16px; }
    .field select {
      flex: 1;
      padding: 8px 10px;
      border: 1px solid var(--divider-color);
      border-radius: 4px;
      background: var(--card-background-color);
      color: var(--primary-text-color);
      font-size: 0.95rem;
    }
    .header-row {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-bottom: 16px;
    }
    .header-row h1 { margin: 0; flex: 1; }
  `;

  constructor() {
    super();
    this._view = "groups";
    this._groupId = null;
    this._sceneId = null;
    this._groups = null;
    this._group = null;
    this._scene = null;
    this._switches = null;
    this._statusList = null;
    this._loading = false;
    this._saving = false;
    this._running = false;
    this._error = null;
    this._newGroupName = "";
    this._sceneName = "";
    this._sceneOperationType = 0;
    this._hashParams = new URLSearchParams();
    this._sceneCommands = new Map();
    this._sceneSwitchIds = new Set();
  }

  connectedCallback() {
    super.connectedCallback();
    this._boundHashChange = () => this._applyHash();
    window.addEventListener("hashchange", this._boundHashChange);
    this._applyHash();
  }

  disconnectedCallback() {
    super.disconnectedCallback();
    window.removeEventListener("hashchange", this._boundHashChange);
  }

  _applyHash() {
    const raw = window.location.hash.replace("#", "") || "groups";
    const qIdx = raw.indexOf("?");
    const path = qIdx >= 0 ? raw.slice(0, qIdx) : raw;
    const query = qIdx >= 0 ? raw.slice(qIdx + 1) : "";
    this._hashParams = new URLSearchParams(query);

    if (path === "groups") {
      this._view = "groups";
      this._loadGroups();
    } else if (path.startsWith("group/")) {
      this._groupId = path.split("/")[1];
      this._view = "group";
      this._loadGroup(this._groupId);
    } else if (path.startsWith("scene/")) {
      this._sceneId = path.split("/")[1];
      this._view = "scene";
      this._loadScene(this._sceneId);
    }
  }

  _navigate(hash) {
    window.location.hash = hash;
  }

  // ── API helpers ────────────────────────────────────────────────────────────

  _authHeaders() {
    return {
      Authorization: `Bearer ${this.hass.auth.data.access_token}`,
      "Content-Type": "application/json",
    };
  }

  async _fetch(method, path, body) {
    const resp = await fetch(`${API}/${path}`, {
      method,
      headers: this._authHeaders(),
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
    if (!resp.ok) {
      const text = await resp.text().catch(() => "");
      throw new Error(`${method} ${path} → HTTP ${resp.status}${text ? ": " + text : ""}`);
    }
    const text = await resp.text();
    return text ? JSON.parse(text) : {};
  }

  // ── Data loaders ──────────────────────────────────────────────────────────

  async _loadGroups() {
    this._loading = true;
    this._error = null;
    try {
      this._groups = await this._fetch("GET", "groups");
    } catch (e) {
      this._error = e.message;
    } finally {
      this._loading = false;
    }
  }

  async _loadGroup(groupId) {
    this._loading = true;
    this._error = null;
    this._group = null;
    this._switches = null;
    this._newGroupSwitchIds = new Set();
    this._editGroupSwitchIds = null;
    try {
      const isNew = groupId === "new";
      if (!isNew) {
        // API returns { groupList: [...] } for single group too — find by id
        const data = await this._fetch("GET", `groups/${groupId}`);
        this._group = data.groupList?.find(g => String(g.groupId) === String(groupId)) ?? null;
        if (this._group) {
          this._editGroupSwitchIds = new Set(
            (this._group.switchIdList ?? []).map(x => x.switchId)
          );
        }
      }
      this._switches = await this._fetch("GET", "switches");
    } catch (e) {
      this._error = e.message;
    } finally {
      this._loading = false;
    }
  }

  async _loadScene(sceneId) {
    this._loading = true;
    this._error = null;
    this._scene = null;
    this._switches = null;
    this._statusList = null;
    this._sceneCommands = new Map();
    this._sceneSwitchIds = new Set();
    this._sceneOperationType = 0;
    try {
      const [switchesData, propsData] = await Promise.all([
        this._fetch("GET", "switches"),
        this._fetch("GET", "properties"),
      ]);
      this._switches = switchesData;
      // API returns { statusList: [...] }
      this._statusList = propsData.statusList ?? [];
      const statusMap = new Map(this._statusList.map(s => [s.switchId, s]));

      const isNew = sceneId === "new";
      if (!isNew) {
        // API returns { sceneList: [...] } for single scene too — find by id
        const data = await this._fetch("GET", `scenes/${sceneId}`);
        this._scene = data.sceneList?.find(s => String(s.sceneId) === String(sceneId)) ?? null;
        this._sceneName = this._scene?.sceneName ?? "";
        this._sceneOperationType = this._scene?.operationType ?? 0;
        if (this._scene) {
          // sceneCommandList is an array; convert to Map keyed by switchId
          for (const cmd of this._scene.sceneCommandList ?? []) {
            const status = statusMap.get(cmd.switchId);
            this._sceneCommands.set(cmd.switchId, {
              operationStatus: cmd.operationStatus ?? false,
              // use current brightness from status if scene doesn't have one yet
              brightness: cmd.brightness ?? status?.brightness ?? 100,
            });
            this._sceneSwitchIds.add(cmd.switchId);
          }
        }
      } else {
        // New scene: pre-populate from the parent group's switch list
        this._sceneName = "";
        const groupId = this._hashParams.get("group");
        if (groupId) {
          const groupData = await this._fetch("GET", `groups/${groupId}`);
          const group = groupData.groupList?.find(g => String(g.groupId) === groupId);
          for (const sw of group?.switchIdList ?? []) {
            const status = statusMap.get(sw.switchId);
            this._sceneCommands.set(sw.switchId, {
              operationStatus: Boolean(status?.operationStatus),
              brightness: status?.brightness ?? 100,
            });
            this._sceneSwitchIds.add(sw.switchId);
          }
        }
      }
    } catch (e) {
      this._error = e.message;
    } finally {
      this._loading = false;
    }
  }

  // ── Group actions ─────────────────────────────────────────────────────────

  async _createGroup(name, switchIds) {
    if (!name) { this._error = "Enter a group name."; return; }
    if (switchIds.size === 0) { this._error = "Select at least one switch."; return; }
    this._saving = true;
    try {
      const result = await this._fetch("POST", "groups", {
        groupName: name,
        switchIdList: [...switchIds].map(id => ({ switchId: id })),
      });
      // Navigate to the newly created group
      const created = result.groupList?.find(g => g.groupName === name);
      this._navigate(created ? `group/${created.groupId}` : "groups");
    } catch (e) {
      this._error = e.message;
    } finally {
      this._saving = false;
    }
  }

  async _deleteGroup(groupId) {
    if (!confirm("Delete this group and all its scenes?")) return;
    this._saving = true;
    try {
      await this._fetch("DELETE", `groups/${groupId}`);
      await this._loadGroups();
    } catch (e) {
      this._error = e.message;
    } finally {
      this._saving = false;
    }
  }

  async _saveGroupName(groupId, name) {
    this._saving = true;
    try {
      await this._fetch("PUT", `groups/${groupId}`, { groupName: name });
      await this._loadGroup(groupId);
    } catch (e) {
      this._error = e.message;
    } finally {
      this._saving = false;
    }
  }

  async _saveGroupSwitches(groupId, switchIds) {
    // switchIdList must be [{ switchId: "..." }] per the Panasonic API
    this._saving = true;
    try {
      await this._fetch("PUT", `groups/${groupId}`, {
        switchIdList: [...switchIds].map(id => ({ switchId: id })),
      });
      await this._loadGroup(groupId);
    } catch (e) {
      this._error = e.message;
    } finally {
      this._saving = false;
    }
  }

  // ── Scene actions ─────────────────────────────────────────────────────────

  async _deleteSceneDirect(sceneId, groupId) {
    if (!confirm("Delete this scene?")) return;
    this._saving = true;
    try {
      await this._fetch("DELETE", `scenes/${sceneId}`);
      await this._loadGroup(groupId);
    } catch (e) {
      this._error = e.message;
    } finally {
      this._saving = false;
    }
  }

  async _deleteScene(sceneId) {
    if (!confirm("Delete this scene?")) return;
    this._saving = true;
    try {
      await this._fetch("DELETE", `scenes/${sceneId}`);
      const groupId = this._scene?.groupId;
      this._navigate(groupId ? `group/${groupId}` : "groups");
    } catch (e) {
      this._error = e.message;
    } finally {
      this._saving = false;
    }
  }

  async _runScene(sceneId) {
    const entityId = this.panel?.config?.echonet_entity_id;
    if (!entityId) {
      this._error = "No ECHONET light system entity configured.";
      return;
    }
    this._running = true;
    this._error = null;
    try {
      await this.hass.callService("number", "set_value", {
        entity_id: entityId,
        value: sceneId,
      });
    } catch (e) {
      this._error = e.message || "Failed to run scene.";
    } finally {
      this._running = false;
    }
  }

  _hasSceneChanges() {
    const scene = this._scene;
    if (!scene) return true; // new scene always has "changes"
    if (this._sceneName !== (scene.sceneName ?? "")) return true;
    if (this._sceneOperationType !== (scene.operationType ?? 0)) return true;
    const oldCmds = scene.sceneCommandList ?? [];
    const oldIds = new Set(oldCmds.map(c => c.switchId));
    if (oldIds.size !== this._sceneSwitchIds.size) return true;
    for (const id of oldIds) {
      if (!this._sceneSwitchIds.has(id)) return true;
    }
    for (const cmd of oldCmds) {
      const cur = this._sceneCommands.get(cmd.switchId);
      if (!cur) return true;
      if (cur.operationStatus !== (cmd.operationStatus ?? false)) return true;
      if (this._sceneOperationType === 0 && cur.operationStatus && cur.brightness !== cmd.brightness) return true;
    }
    return false;
  }

  async _saveAndRunScene() {
    // Save first, then run the (possibly new) scene
    this._saving = true;
    this._error = null;
    const scene = this._scene;
    const backGroupId = scene?.groupId ?? this._hashParams.get("group");

    try {
      const name = this._sceneName.trim();
      if (!name) { this._error = "Enter a scene name."; this._saving = false; return; }

      const payload = this._buildScenePayload(name, backGroupId);
      let sceneId;

      if (!scene) {
        // New scene
        const result = await this._fetch("POST", "scenes", payload);
        const created = result.sceneList?.find(s => s.isRegistered);
        sceneId = created?.sceneId;
      } else {
        // Check if switch list changed
        const oldIds = new Set((scene.sceneCommandList ?? []).map(c => c.switchId));
        const switchListChanged =
          oldIds.size !== this._sceneSwitchIds.size ||
          [...oldIds].some(id => !this._sceneSwitchIds.has(id));

        if (switchListChanged) {
          const previousSceneId = scene.sceneId;
          if (previousSceneId !== -1) {
            await this._fetch("DELETE", `scenes/${previousSceneId}`);
          }
          const scenesToDelete = [];
          let newScene;
          while (true) {
            const result = await this._fetch("POST", "scenes", payload);
            newScene = result.sceneList?.find(s => s.isRegistered);
            if (!newScene) break;
            if (newScene.sceneId < previousSceneId) {
              scenesToDelete.push(newScene.sceneId);
            } else {
              break;
            }
          }
          for (const id of scenesToDelete) {
            await this._fetch("DELETE", `scenes/${id}`);
          }
          sceneId = newScene?.sceneId;
        } else {
          await this._fetch("PUT", `scenes/${scene.sceneId}`, {
            sceneName: name,
            operationType: payload.operationType,
            sceneCommandList: payload.sceneCommandList,
          });
          sceneId = scene.sceneId;
        }
      }

      this._saving = false;
      if (sceneId) {
        await this._runScene(sceneId);
        // Update scene snapshot so _hasSceneChanges() returns false (no reload)
        this._scene = {
          ...this._scene,
          sceneId,
          sceneName: name,
          operationType: this._sceneOperationType,
          sceneCommandList: payload.sceneCommandList,
          groupId: backGroupId ? parseInt(backGroupId) : this._scene?.groupId,
        };
        this._sceneId = String(sceneId);
      }
    } catch (e) {
      this._error = e.message;
      this._saving = false;
    }
  }

  _buildScenePayload(name, groupId) {
    const opType = this._sceneOperationType;
    const commands = [...this._sceneSwitchIds].map(switchId => {
      if (opType === 1) {
        // All Off: every switch off, no brightness
        return { switchId, operationStatus: false, control: true };
      }
      if (opType === 2) {
        // All On (previous brightness): every switch on, no brightness
        return { switchId, operationStatus: true, control: true };
      }
      // Custom (opType 0): per-switch settings
      const cmd = this._sceneCommands.get(switchId);
      if (!cmd) return { switchId, operationStatus: false, control: true };
      const base = { switchId, operationStatus: cmd.operationStatus, control: true };
      if (cmd.operationStatus && cmd.brightness !== undefined) {
        base.brightness = cmd.brightness;
      }
      return base;
    });
    return {
      sceneName: name,
      operationType: opType,
      groupId: groupId ? parseInt(groupId) : undefined,
      sceneCommandList: commands,
    };
  }

  async _saveScene() {
    this._saving = true;
    this._error = null;
    const scene = this._scene;
    const backGroupId = scene?.groupId ?? this._hashParams.get("group");

    try {
      const name = this._sceneName.trim();
      if (!name) { this._error = "Enter a scene name."; this._saving = false; return; }

      const payload = this._buildScenePayload(name, backGroupId);

      if (!scene) {
        // New scene
        await this._fetch("POST", "scenes", payload);
        this._navigate(backGroupId ? `group/${backGroupId}` : "groups");
        return;
      }

      // Check if switch list changed
      const oldIds = new Set((scene.sceneCommandList ?? []).map(c => c.switchId));
      const switchListChanged =
        oldIds.size !== this._sceneSwitchIds.size ||
        [...oldIds].some(id => !this._sceneSwitchIds.has(id));

      if (switchListChanged) {
        // Panasonic API limitation: must delete-and-recreate to change switch list.
        // The API assigns sequential IDs; loop until the new ID >= the old ID.
        const previousSceneId = scene.sceneId;
        if (previousSceneId !== -1) {
          await this._fetch("DELETE", `scenes/${previousSceneId}`);
        }
        const scenesToDelete = [];
        while (true) {
          const result = await this._fetch("POST", "scenes", payload);
          const updatedScene = result.sceneList?.find(s => s.isRegistered);
          if (!updatedScene) break;
          if (updatedScene.sceneId < previousSceneId) {
            scenesToDelete.push(updatedScene.sceneId);
          } else {
            break;
          }
        }
        for (const id of scenesToDelete) {
          await this._fetch("DELETE", `scenes/${id}`);
        }
      } else {
        // Update name, operation type, and commands in place
        await this._fetch("PUT", `scenes/${scene.sceneId}`, {
          sceneName: name,
          operationType: payload.operationType,
          sceneCommandList: payload.sceneCommandList,
        });
      }

      this._navigate(backGroupId ? `group/${backGroupId}` : "groups");
    } catch (e) {
      this._error = e.message;
    } finally {
      this._saving = false;
    }
  }

  // ── Scene command helpers ─────────────────────────────────────────────────

  _toggleSwitchInScene(switchId, include) {
    const ids = new Set(this._sceneSwitchIds);
    const cmds = new Map(this._sceneCommands);
    if (include) {
      ids.add(switchId);
      if (!cmds.has(switchId)) {
        const status = this._statusList?.find(s => s.switchId === switchId);
        cmds.set(switchId, {
          operationStatus: Boolean(status?.operationStatus),
          brightness: status?.brightness ?? 100,
        });
      }
    } else {
      ids.delete(switchId);
    }
    this._sceneSwitchIds = ids;
    this._sceneCommands = cmds;
  }

  _setCommandPower(switchId, on) {
    const cmds = new Map(this._sceneCommands);
    const cur = cmds.get(switchId) ?? { operationStatus: false, brightness: 100 };
    cmds.set(switchId, { ...cur, operationStatus: on });
    this._sceneCommands = cmds;
  }

  _setCommandBrightness(switchId, value) {
    const cmds = new Map(this._sceneCommands);
    const cur = cmds.get(switchId) ?? { operationStatus: true, brightness: 100 };
    cmds.set(switchId, { ...cur, brightness: parseInt(value) });
    this._sceneCommands = cmds;
  }

  // ── Render ────────────────────────────────────────────────────────────────

  render() {
    if (this._loading) return html`<div class="loading">Loading…</div>`;
    if (this._error)
      return html`
        <div class="error">
          ${this._error}
          <button class="btn secondary small" @click=${() => { this._error = null; this._applyHash(); }}>Retry</button>
        </div>`;

    switch (this._view) {
      case "group": return this._renderGroup();
      case "scene": return this._renderScene();
      default:      return this._renderGroups();
    }
  }

  // ── Groups list ───────────────────────────────────────────────────────────

  _renderGroups() {
    const groups = this._groups?.groupList ?? [];
    return html`
      <h1>Advance Link Plus</h1>
      <ha-card>
        ${groups.length === 0
          ? html`<div class="card-row"><span class="label" style="color:var(--secondary-text-color)">No groups yet.</span></div>`
          : groups.map(g => html`
            <div class="card-row">
              <span class="label">${g.groupName}</span>
              <div class="actions">
                <button class="btn secondary small" @click=${() => this._navigate(`group/${g.groupId}`)}>Edit</button>
                <button class="btn danger small" ?disabled=${this._saving} @click=${() => this._deleteGroup(g.groupId)}>Delete</button>
              </div>
            </div>`)}
        <div class="add-row">
          <button class="btn" @click=${() => this._navigate("group/new")}>+ Add Group</button>
        </div>
      </ha-card>
    `;
  }

  // ── Group editor ──────────────────────────────────────────────────────────

  _renderGroup() {
    const group = this._group;
    const isNew = this._groupId === "new";
    const allSwitches = this._switches?.switchList ?? [];
    // switchIdList is [{ switchId: "..." }], extract the string IDs
    const groupSwitchIds = new Set((group?.switchIdList ?? []).map(x => x.switchId));
    const scenes = group?.sceneList ?? [];

    return html`
      <button class="back-btn" @click=${() => this._navigate("groups")}>← Back to groups</button>

      ${isNew ? html`
        <div class="header-row">
          <h1>New Group</h1>
          <button class="btn" ?disabled=${this._saving} @click=${() => {
            const name = this._newGroupName.trim();
            this._createGroup(name, this._newGroupSwitchIds ?? new Set());
          }}>${this._saving ? "Saving…" : "Create"}</button>
        </div>

        <ha-card>
          <div style="padding:16px">
            <div class="field">
              <label>Name</label>
              <input placeholder="Group name" .value=${this._newGroupName}
                @input=${e => (this._newGroupName = e.target.value)} />
            </div>
          </div>
        </ha-card>

        <ha-card>
          <div style="padding:16px"><h2 style="margin-top:0">Switches</h2></div>
          ${allSwitches.map(sw => html`
            <div class="checkbox-row">
              <input type="checkbox"
                .checked=${(this._newGroupSwitchIds ?? new Set()).has(sw.switchId)}
                @change=${e => {
                  const ids = new Set(this._newGroupSwitchIds ?? []);
                  if (e.target.checked) ids.add(sw.switchId); else ids.delete(sw.switchId);
                  this._newGroupSwitchIds = ids;
                  this.requestUpdate();
                }} />
              <span>${sw.switchName ?? sw.switchId}</span>
            </div>`)}
        </ha-card>

        ${this._error ? html`<div class="error">${this._error}</div>` : nothing}
      ` : group ? html`
        <h1>${group.groupName}</h1>

        <ha-card>
          <div style="padding:16px">
            <h2 style="margin-top:0">Name</h2>
            <div class="field">
              <input id="gname" .value=${group.groupName}
                @keydown=${e => e.key === "Enter" && this._saveGroupName(group.groupId, e.target.value)} />
              <button class="btn small" ?disabled=${this._saving}
                @click=${() => this._saveGroupName(group.groupId, this.shadowRoot.getElementById("gname").value)}>
                Save
              </button>
            </div>
          </div>
        </ha-card>

        <ha-card>
          <div style="padding:16px"><h2 style="margin-top:0">Scenes</h2></div>
          ${scenes.map(s => html`
            <div class="card-row">
              <span class="label">${s.sceneName}</span>
              <div class="actions">
                <button class="btn success small" ?disabled=${this._running}
                  @click=${() => this._runScene(s.sceneId)}>${this._running ? "Running…" : "Run"}</button>
                <button class="btn secondary small" @click=${() => this._navigate(`scene/${s.sceneId}`)}>Edit</button>
                <button class="btn danger small" ?disabled=${this._saving}
                  @click=${() => this._deleteSceneDirect(s.sceneId, group.groupId)}>Delete</button>
              </div>
            </div>`)}
          <div class="add-row">
            <button class="btn" @click=${() => this._navigate(`scene/new?group=${group.groupId}`)}>+ Add Scene</button>
          </div>
        </ha-card>

        <ha-card>
          <div style="padding:16px; display:flex; align-items:center; gap:8px">
            <h2 style="margin:0; flex:1">Switches</h2>
            <button class="btn small" ?disabled=${this._saving}
              @click=${() => this._saveGroupSwitches(group.groupId, this._editGroupSwitchIds)}>
              ${this._saving ? "Saving…" : "Save Switches"}
            </button>
          </div>
          ${allSwitches.map(sw => html`
            <div class="checkbox-row">
              <input type="checkbox" .checked=${(this._editGroupSwitchIds ?? groupSwitchIds).has(sw.switchId)}
                @change=${e => {
                  const next = new Set(this._editGroupSwitchIds ?? groupSwitchIds);
                  if (e.target.checked) next.add(sw.switchId); else next.delete(sw.switchId);
                  this._editGroupSwitchIds = next;
                  this.requestUpdate();
                }} />
              <span>${sw.switchName ?? sw.switchId}</span>
            </div>`)}
        </ha-card>
      ` : nothing}
    `;
  }

  // ── Scene editor ──────────────────────────────────────────────────────────

  _renderScene() {
    const scene = this._scene;
    const isNew = this._sceneId === "new";
    const backGroupId = scene?.groupId ?? this._hashParams.get("group");
    const allSwitches = this._switches?.switchList ?? [];
    // isDimmable: check if switch has brightness in current status
    const statusMap = new Map((this._statusList ?? []).map(s => [s.switchId, s]));

    const inScene = allSwitches.filter(sw => this._sceneSwitchIds?.has(sw.switchId));
    const notInScene = allSwitches.filter(sw => !this._sceneSwitchIds?.has(sw.switchId));

    return html`
      <button class="back-btn" @click=${() => this._navigate(backGroupId ? `group/${backGroupId}` : "groups")}>← Back</button>
      <div class="header-row">
        <h1>${isNew ? "New Scene" : "Edit Scene"}</h1>
        <button class="btn" ?disabled=${this._saving} @click=${() => this._saveScene()}>
          ${this._saving ? "Saving…" : "Save and Close"}
        </button>
        ${!isNew ? html`
          <button class="btn success" ?disabled=${this._saving || this._running}
            @click=${() => this._hasSceneChanges() ? this._saveAndRunScene() : this._runScene(scene.sceneId)}>
            ${this._running ? "Running…" : this._saving ? "Saving…" : this._hasSceneChanges() ? "Save and Run" : "Run"}
          </button>
          <button class="btn danger" ?disabled=${this._saving} @click=${() => this._deleteScene(scene.sceneId)}>Delete</button>
        ` : nothing}
      </div>

      <ha-card>
        <div style="padding:16px">
          <div class="field">
            <label>Name</label>
            <input placeholder="Scene name" .value=${this._sceneName}
              @input=${e => (this._sceneName = e.target.value)} />
          </div>
          <div class="field" style="margin-top:8px">
            <label>Type</label>
            <select .value=${String(this._sceneOperationType)}
              ?disabled=${!isNew}
              @change=${e => { this._sceneOperationType = parseInt(e.target.value); }}>
              <option value="0">Custom (per-switch brightness)</option>
              <option value="1">All Off</option>
              <option value="2">All On (previous brightness)</option>
            </select>
          </div>
        </div>
      </ha-card>

      <ha-card>
        <div style="padding:16px"><h2 style="margin-top:0">Switches</h2></div>
        ${this._sceneOperationType === 0 ? html`
          ${inScene.length === 0
            ? html`<div class="card-row"><span class="label" style="color:var(--secondary-text-color)">None — add switches below.</span></div>`
            : inScene.map(sw => this._renderSwitchCommand(sw, statusMap, true))}
          ${notInScene.length > 0 ? html`
            <div style="padding:16px"><h2>Other Switches</h2></div>
            ${notInScene.map(sw => this._renderSwitchCommand(sw, statusMap, false))}
          ` : nothing}
        ` : html`
          ${inScene.length === 0
            ? html`<div class="card-row"><span class="label" style="color:var(--secondary-text-color)">None — add switches below.</span></div>`
            : inScene.map(sw => html`
              <div class="checkbox-row">
                <input type="checkbox" checked
                  @change=${e => this._toggleSwitchInScene(sw.switchId, e.target.checked)} />
                <span>${sw.switchName ?? sw.switchId}</span>
              </div>`)}
          ${notInScene.length > 0 ? html`
            <div style="padding:16px"><h2>Other Switches</h2></div>
            ${notInScene.map(sw => html`
              <div class="checkbox-row">
                <input type="checkbox"
                  @change=${e => this._toggleSwitchInScene(sw.switchId, e.target.checked)} />
                <span>${sw.switchName ?? sw.switchId}</span>
              </div>`)}
          ` : nothing}
        `}
      </ha-card>

      ${this._error ? html`<div class="error">${this._error}</div>` : nothing}
    `;
  }

  _renderSwitchCommand(sw, statusMap, inScene) {
    const cmd = this._sceneCommands?.get(sw.switchId);
    const isOn = cmd?.operationStatus === true;
    const brightness = cmd?.brightness ?? 100;
    // dimmable if current status has a brightness field
    const isDimmable = statusMap.get(sw.switchId)?.brightness !== undefined;

    return html`
      <div class="switch-row">
        <input type="checkbox" .checked=${inScene}
          @change=${e => this._toggleSwitchInScene(sw.switchId, e.target.checked)} />
        <span class="switch-name">${sw.switchName ?? sw.switchId}</span>

        ${inScene ? html`
          <div class="toggle-group">
            <button class=${isOn ? "active-on" : ""} @click=${() => this._setCommandPower(sw.switchId, true)}>ON</button>
            <button class=${!isOn ? "active-off" : ""} @click=${() => this._setCommandPower(sw.switchId, false)}>OFF</button>
          </div>
          ${isDimmable && isOn ? html`
            <div class="slider-wrap">
              <input type="range" min="0" max="100" .value=${String(brightness)}
                @input=${e => this._setCommandBrightness(sw.switchId, e.target.value)} />
              <span class="slider-val">${brightness}%</span>
            </div>` : nothing}
        ` : nothing}
      </div>
    `;
  }
}

customElements.define("ha-panel-advancelinkplus", HaPanelAdvancelinkplus);
