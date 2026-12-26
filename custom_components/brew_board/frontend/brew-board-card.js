/* Brew Board card. Finds taps and fermenters by itself, no entity to list. */
const T = {
  en: {
    on_tap: "On tap", planned: "Planned", empty: "Empty", abv: "Alcohol", back: "Back", edit: "Edit", clear: "Empty this tap",
    sure: "Tap again to erase everything", inactive: "Inactive", temp: "Temperature", sent: "Last sent", history: "Gravity, last 7 days",
    none: "No taps or fermenters yet. Add them in Settings, Devices & services, Brew Board.", error: "Not saved",
    beer_name: "Beer", style: "Style", original_gravity: "Original gravity", final_gravity: "Final gravity", ibu: "IBU", srm: "SRM",
    kegged: "Kegged on", malts: "Malts", hops: "Hops", blonde: "Blonde", white: "White", ipa: "IPA", stout: "Stout", brown: "Brown", fruit: "Fruit",
  },
  fr: {
    on_tap: "En fût", planned: "Planifiée", empty: "Vide", abv: "Alcool", back: "Retour", edit: "Modifier", clear: "Vider ce fût",
    sure: "Touche encore pour tout effacer", inactive: "Inactif", temp: "Température", sent: "Dernier envoi", history: "Densité, 7 derniers jours",
    none: "Aucun fût ni fermenteur. Ajoute-les dans Paramètres, Appareils et services, Brew Board.", error: "Non enregistré",
    beer_name: "Bière", style: "Style", original_gravity: "Densité initiale", final_gravity: "Densité finale", ibu: "IBU", srm: "SRM",
    kegged: "Mise en fût", malts: "Malts", hops: "Houblons", blonde: "Blonde", white: "Blanche", ipa: "IPA", stout: "Stout", brown: "Brune", fruit: "Fruitée",
  },
};
const SRM = ("FFE699 FFD878 FFCA5A FFBF42 FBB123 F8A600 F39C00 EA8F00 E58500 DE7C00 D77200 CF6900 CB6200 C35900 BB5100 B54C00 B04500 A63E00 "
  + "A13700 9B3200 952D00 8E2900 882300 821E00 7B1A00 771900 701400 6A0E00 660D00 5E0B00 5A0A02 560903 520907 4C0505 470606 440607 3F0708 "
  + "3B0607 3A070B 36080A").split(" ");
const TYPICAL_SRM = { blonde: 4, white: 3, ipa: 9, stout: 40, brown: 22 };
const STATUS_COLOR = { on_tap: "#4caf50", planned: "#42a5f5", empty: "#ef5350" };
const SHAPES = { // glass, beer, top of the beer
  pint: ["M17 12 L83 12 L74 150 Q50 156 26 150 Z", "M20 34 L80 34 L73 146 Q50 151 27 146 Z", 34],
  weizen: ["M25 10 Q19 48 34 95 Q38 122 31 151 L69 151 Q62 122 66 95 Q81 48 75 10 Z", "M24 34 Q24 62 36 95 Q40 121 34 147 L66 147 Q60 121 64 95 Q76 62 76 34 Z", 34],
  tulip: ["M22 20 Q8 82 46 104 L46 134 Q30 138 27 150 L73 150 Q70 138 54 134 L54 104 Q92 82 78 20 Z", "M20 42 Q16 80 47 101 L53 101 Q84 80 80 42 Z", 42],
};
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const num = (s) => { const n = parseFloat(s); return Number.isFinite(n) ? n : null; };

function glass(type, srm, full = true) {
  const fruit = type === "fruit";
  const level = Math.min(40, Math.max(1, Math.round(srm > 0 ? srm : TYPICAL_SRM[type] ?? 5)));
  const beer = fruit ? "C2183C" : SRM[level - 1];
  const foam = fruit ? "F8C9D0" : level > 28 ? "D9B98A" : level > 16 ? "F0DDB8" : "FFF8E7";
  const [outline, body, y] = SHAPES[fruit ? "tulip" : type === "white" ? "weizen" : "pint"];
  const bubbles = [[42, 78, 1.6], [56, 92, 1.3], [48, 66, 1.2], [60, 70, 1.6], [45, 95, 1.2]]
    .map(([x, cy, r]) => `<circle cx="${x}" cy="${cy}" r="${r}" fill="#fff" opacity=".35"/>`).join("");
  const liquid = `<path d="${body}" fill="#${beer}"/><path d="M30 ${y + 10} Q30 72 36 92" stroke="#fff" stroke-width="5" stroke-linecap="round" fill="none" opacity=".25"/>${bubbles}`
    + `<path d="M18 ${y} Q13 ${y - 13} 24 ${y - 15} Q28 ${y - 26} 40 ${y - 21} Q50 ${y - 30} 60 ${y - 21} Q73 ${y - 26} 77 ${y - 15} Q87 ${y - 13} 82 ${y} Q50 ${y + 7} 18 ${y} Z" fill="#${foam}"/>`;
  return `<svg viewBox="0 0 100 160" aria-hidden="true"><path d="${outline}" fill="currentColor" fill-opacity=".08"/>${full ? liquid : ""}`
    + `<path d="${outline}" fill="none" stroke="currentColor" stroke-opacity=".6" stroke-width="2.5" stroke-linejoin="round"/></svg>`;
}

const CSS = `
:host { display: block; container-type: inline-size; color: var(--primary-text-color); }
button { font: inherit; color: inherit; background: none; border: 0; padding: 0; text-align: inherit; }
button:not([disabled]) { cursor: pointer; }
button:focus-visible, input:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
.bar { display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 8px; min-height: 44px; margin-bottom: 8px; }
.bar h2 { margin: 0; font-size: 22px; grid-column: 2; text-align: center; }
.back { justify-self: start; padding: 10px 18px; border: 1px solid var(--primary-color); border-radius: 22px; color: var(--primary-color); }
.grid { display: grid; gap: 10px; grid-template-columns: repeat(auto-fit, minmax(min(290px, 100%), 1fr)); }
@container (min-width: 860px) { .grid.fixed { grid-template-columns: repeat(var(--columns), minmax(0, 1fr)); } }
.box { background: var(--ha-card-background, var(--card-background-color)); border: 1px solid var(--divider-color); border-radius: 16px; padding: 14px; box-sizing: border-box; min-width: 0; }
.tap { display: grid; grid-template-columns: 110px minmax(0, 1fr); gap: 14px; align-items: center; min-height: 210px; width: 100%; }
.tap svg { width: 100%; height: 178px; }
.head { display: flex; align-items: center; gap: 8px; font-size: 16px; color: var(--secondary-text-color); }
.head b { font-size: 24px; color: var(--primary-color); }
.dot { width: 10px; height: 10px; border-radius: 50%; flex: none; }
.name { font-size: 24px; font-weight: 700; line-height: 1.15; margin-top: 4px; overflow-wrap: anywhere; }
.style { font-size: 17px; color: var(--primary-color); margin-top: 2px; }
.stats { display: flex; flex-wrap: wrap; gap: 6px 18px; margin-top: 10px; }
.stats small, label > span { display: block; font-size: 13px; color: var(--secondary-text-color); }
.stats strong { font-size: 22px; }
.hops { color: var(--success-color, #7cb342); margin-top: 8px; }
.date { font-size: 14px; color: var(--secondary-text-color); margin-top: 4px; }
.sg { font-size: 58px; font-weight: 700; line-height: 1.2; color: var(--primary-color); }
.off { font-size: 22px; color: var(--secondary-text-color); padding: 28px 0; }
.edit { display: grid; gap: 10px; }
@container (min-width: 700px) { .edit { grid-template-columns: 5fr 6fr; align-items: start; } }
.left { display: grid; gap: 10px; }
.choice { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; }
.choice button { border: 1px solid var(--divider-color); border-radius: 12px; min-height: 46px; padding: 6px; text-align: center; }
.choice button[aria-pressed="true"] { border: 2px solid var(--on, var(--primary-color)); }
.choice svg { display: block; height: 72px; margin: auto; }
.clear { border: 1px solid var(--error-color); color: var(--error-color); border-radius: 12px; min-height: 46px; text-align: center; }
.fields { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
label.wide { grid-column: 1 / -1; }
input { font: inherit; width: 100%; box-sizing: border-box; padding: 10px; margin-top: 3px; border-radius: 8px; border: 1px solid var(--divider-color);
  color: var(--primary-text-color); background: var(--secondary-background-color); color-scheme: light dark; }
input.bad { border-color: var(--error-color); }
`;

const FIELDS = [["beer_name", "wide"], ["style", "wide"], ["original_gravity"], ["final_gravity"], ["ibu"], ["srm"], ["kegged", "wide"], ["malts", "wide"], ["hops", "wide"]];

class BrewBoardCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._editing = null;
    this.shadowRoot.addEventListener("click", (e) => this._click(e));
    this.shadowRoot.addEventListener("change", (e) => this._change(e));
    this.shadowRoot.addEventListener("focusout", () => setTimeout(() => this._render(), 0));
  }

  static getConfigForm() {
    return {
      schema: [
        { name: "title", selector: { text: {} } },
        { name: "view", selector: { select: { mode: "dropdown", options: ["all", "taps", "fermentation"] } } },
        { name: "columns", selector: { number: { min: 1, max: 6, mode: "box" } } },
        { name: "editable", selector: { boolean: {} } },
      ],
    };
  }

  static getStubConfig() { return { view: "all", editable: true }; }

  setConfig(config) {
    if (config.view && !["all", "taps", "fermentation"].includes(config.view)) throw new Error("view: all, taps or fermentation");
    this._config = { view: "all", editable: true, ...config };
    this._seen = null;
    if (this._hass) this._render();
  }

  getCardSize() { return 6; }
  getGridOptions() { return { columns: "full" }; }

  set hass(hass) {
    this._hass = hass;
    if (this._graph) this._graph.hass = hass;
    this._render();
  }

  get _t() { return T[(this._hass.locale?.language ?? this._hass.language ?? "en").split("-")[0]] ?? T.en; }

  _items() {
    const items = new Map();
    for (const e of Object.values(this._hass.entities)) {
      if (e.platform !== "brew_board" || !e.device_id) continue;
      const item = items.get(e.device_id) ?? { id: e.device_id, name: this._deviceName(e.device_id), ids: {} };
      item.ids[e.translation_key] = e.entity_id;
      items.set(e.device_id, item);
    }
    const sort = (a, b) => a.name.localeCompare(b.name, undefined, { numeric: true });
    const all = [...items.values()].sort(sort);
    return { taps: all.filter((i) => i.ids.status), fermenters: all.filter((i) => i.ids.active) };
  }

  _deviceName(id) { const d = this._hass.devices[id]; return d?.name_by_user || d?.name || ""; }

  _value(item, key) {
    const s = this._hass.states[item.ids[key]]?.state;
    return s === undefined || s === "unknown" || s === "unavailable" ? null : s;
  }

  _render() {
    if (!this._hass || !this._config || this.shadowRoot.activeElement?.tagName === "INPUT") return;
    const { taps, fermenters } = this._items();
    const seen = [this._editing, this._confirm, this._t === T.fr, ...[...taps, ...fermenters].flatMap((i) => [i.name, ...Object.values(i.ids).map((id) => this._hass.states[id])])];
    if (this._seen?.length === seen.length && this._seen.every((v, n) => v === seen[n])) return;
    this._seen = seen;
    const tap = taps.find((i) => i.id === this._editing);
    if (this._editing && !tap) this._editing = null;
    const showTaps = this._config.view !== "fermentation" && taps.length;
    const showFermenters = this._config.view !== "taps" && fermenters.length;
    let html;
    if (tap) html = this._edit(tap);
    else if (!showTaps && !showFermenters) html = `<div class="box">${esc(this._t.none)}</div>`;
    else {
      const columns = Math.min(6, Math.max(0, parseInt(this._config.columns, 10) || 0));
      html = (this._config.title ? `<div class="bar"><h2>${esc(this._config.title)}</h2></div>` : "")
        + (showTaps ? `<div class="grid ${columns ? "fixed" : ""}" style="--columns:${columns || 1}">${taps.map((i) => this._tap(i, true)).join("")}</div>` : "")
        + (showFermenters ? `<div class="grid" style="margin-top:${showTaps ? 10 : 0}px">${fermenters.map((i) => this._fermenter(i)).join("")}</div><div class="graph" style="margin-top:10px"></div>` : "");
    }
    this.shadowRoot.innerHTML = `<style>${CSS}</style>${html}`;
    if (!tap && showFermenters) this._history(fermenters);
  }

  async _history(fermenters) {
    const entities = fermenters.map((i) => ({ entity: i.ids.gravity, name: i.name }));
    const key = JSON.stringify(entities);
    if (this._graphKey !== key) {
      this._graphKey = key;
      const helpers = await window.loadCardHelpers?.();
      if (!helpers || this._graphKey !== key) return;
      this._graph = helpers.createCardElement({ type: "history-graph", title: this._t.history, hours_to_show: 168, entities });
      this._graph.hass = this._hass;
    }
    const place = this.shadowRoot.querySelector(".graph");
    if (place && this._graph) place.replaceChildren(this._graph);
  }

  _stats(pairs) {
    return `<div class="stats">${pairs.filter(([, v]) => v !== null && v !== "").map(([l, v]) => `<div><small>${esc(l)}</small><strong>${esc(v)}</strong></div>`).join("")}</div>`;
  }

  _format(n, digits) { return n === null ? null : new Intl.NumberFormat(this._hass.locale?.language, { minimumFractionDigits: digits, maximumFractionDigits: digits }).format(n); }

  _tap(item, link) {
    const v = (k) => this._value(item, k);
    const status = v("status") ?? "empty";
    const abv = num(v("abv"));
    const number = item.name.match(/\d+/)?.[0];
    const date = v("kegged") && status !== "empty"
      ? new Date(`${v("kegged")}T12:00`).toLocaleDateString(this._hass.locale?.language, { day: "numeric", month: "long", year: "numeric" }) : "";
    const compact = (k) => (num(v(k)) === null ? null : String(num(v(k))));
    const inside = `<div>${glass(v("glass"), num(v("srm")), status !== "empty")}</div><div>
      <div class="head"><b>${esc(number ?? item.name)}</b><span class="dot" style="background:${STATUS_COLOR[status]}"></span>${esc(this._t[status])}</div>
      <div class="name">${esc(v("beer_name"))}</div><div class="style">${esc(v("style"))}</div>
      ${this._stats([[this._t.abv, abv === null ? null : `${this._format(abv, 1)} %`], ["IBU", compact("ibu")], ["SRM", compact("srm")]])}
      ${v("hops") ? `<div class="hops">${esc(v("hops"))}</div>` : ""}${date ? `<div class="date">${esc(date)}</div>` : ""}</div>`;
    return link && this._config.editable
      ? `<button class="box tap" data-edit="${esc(item.id)}" aria-label="${esc(`${this._t.edit} ${item.name}`)}">${inside}</button>`
      : `<div class="box tap">${inside}</div>`;
  }

  _fermenter(item) {
    const v = (k) => this._value(item, k);
    const title = `<div class="name">${esc(item.name)}</div>`;
    const sg = num(v("gravity"));
    if (v("active") !== "on" || sg === null) return `<div class="box">${title}<div class="off">${esc(this._t.inactive)}</div></div>`;
    const temp = this._hass.states[item.ids.temperature];
    const sent = ["brewfather_url", "labaq_url", "tilt_url"].map((k) => v(k)).filter(Boolean).sort().at(-1);
    const abv = num(v("abv"));
    return `<div class="box">${title}<div class="sg">${sg.toFixed(3)}</div>${this._stats([
      [this._t.temp, temp && v("temperature") ? this._hass.formatEntityState(temp) : null],
      [this._t.abv, abv === null ? null : `${this._format(abv, 1)} %`],
      [this._t.sent, sent ? new Date(sent).toLocaleTimeString(this._hass.locale?.language, { hour: "2-digit", minute: "2-digit" }) : null],
    ])}</div>`;
  }

  _edit(item) {
    const v = (k) => this._value(item, k) ?? "";
    const choice = (key, options, draw) => `<div class="choice">${options.map((o) => `<button data-select="${key}" data-option="${o}" aria-pressed="${v(key) === o}"
      ${key === "status" ? `style="--on:${STATUS_COLOR[o]}"` : ""}>${draw ? glass(o, null) : ""}${esc(this._t[o])}</button>`).join("")}</div>`;
    const field = ([key, wide]) => {
      const a = this._hass.states[item.ids[key]]?.attributes ?? {};
      const kind = key === "kegged" ? 'type="date"' : a.step !== undefined ? `type="number" inputmode="decimal" min="${esc(a.min)}" max="${esc(a.max)}" step="${esc(a.step)}"` : `type="text" maxlength="${esc(a.max ?? 255)}"`;
      return `<label class="${wide ?? ""}"><span>${esc(this._t[key])}</span><input data-field="${key}" ${kind} value="${esc(a.step !== undefined && num(v(key)) !== null ? num(v(key)) : v(key))}"></label>`;
    };
    return `<div class="bar"><button class="back" data-back>← ${esc(this._t.back)}</button><h2>${esc(item.name)}</h2></div>
      <div class="edit"><div class="left">${this._tap(item, false)}${choice("status", ["on_tap", "planned", "empty"])}
      ${choice("glass", ["blonde", "white", "ipa", "stout", "brown", "fruit"], true)}
      <button class="clear" data-clear>${esc(this._confirm ? this._t.sure : this._t.clear)}</button></div>
      <div class="box fields">${FIELDS.map(field).join("")}</div></div>`;
  }

  get _current() { return this._items().taps.find((i) => i.id === this._editing); }

  async _call(domain, service, entity_id, data = {}) {
    try {
      await this._hass.callService(domain, service, { entity_id, ...data });
      return true;
    } catch {
      return false; // Home Assistant shows the reason
    }
  }

  _click(e) {
    const button = e.target.closest?.("button");
    if (!button) return;
    const d = button.dataset;
    const wasConfirming = this._confirm;
    this._confirm = false;
    clearTimeout(this._timer);
    if (d.edit) this._editing = d.edit;
    else if ("back" in d) this._editing = null;
    else if (d.select) this._call("select", "select_option", this._current.ids[d.select], { option: d.option });
    else if ("clear" in d) {
      if (wasConfirming) this._call("button", "press", this._current.ids.empty);
      else {
        this._confirm = true;
        this._timer = setTimeout(() => { this._confirm = false; this._render(); }, 4000);
      }
    }
    this._render();
  }

  async _change(e) {
    const input = e.target;
    const key = input.dataset?.field;
    const item = this._current;
    if (!key || !item) return;
    const id = item.ids[key];
    const domain = id.split(".")[0];
    const value = input.value.trim();
    let ok = input.checkValidity() && (value !== "" || domain === "text");
    if (ok) ok = await this._call(domain, "set_value", id, { [domain === "date" ? "date" : "value"]: domain === "number" ? Number(value) : value });
    input.classList.toggle("bad", !ok);
    input.title = ok ? "" : this._t.error;
  }
}

if (!customElements.get("brew-board-card")) {
  customElements.define("brew-board-card", BrewBoardCard);
  window.customCards = window.customCards || [];
  window.customCards.push({ type: "brew-board-card", name: "Brew Board", description: "What is on tap and what is fermenting", preview: true });
}
