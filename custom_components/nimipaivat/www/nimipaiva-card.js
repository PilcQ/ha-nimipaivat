/* Nimipäivä card, bundled with the Nimipäivät integration. */
const DOMAIN = "nimipaivat";
const TEXTS = {
  fi: { title: "Nimipäivät", today: "Tänään", tomorrow: "Huomenna", none: "Ei nimipäiviä", unavailable: "Ei saatavilla", flag: "Liputuspäivä" },
  sv: { title: "Namnsdagar", today: "I dag", tomorrow: "I morgon", none: "Inga namnsdagar", unavailable: "Inte tillgänglig", flag: "Flaggdag" },
  en: { title: "Name days", today: "Today", tomorrow: "Tomorrow", none: "No name days", unavailable: "Unavailable", flag: "Flag day" },
};

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
}

class NimipaivaCard extends HTMLElement {
  setConfig(config) {
    this._config = config || {};
  }

  static getStubConfig() {
    return {};
  }

  getCardSize() {
    return 3;
  }

  _findEntities(hass) {
    const own = Object.values(hass.entities || {}).filter((e) => e.platform === DOMAIN);
    const sensors = own.map((e) => e.entity_id).filter((id) => id.startsWith("sensor.") && hass.states[id]);
    sensors.sort((a, b) => String(hass.states[a].attributes.date || "").localeCompare(String(hass.states[b].attributes.date || "")));
    const binaries = own.map((e) => e.entity_id).filter((id) => id.startsWith("binary_sensor.") && hass.states[id]);
    return {
      today: this._config.today_entity || sensors[0],
      tomorrow: this._config.tomorrow_entity || sensors[1],
      flag: this._config.flag_day_entity || binaries.find((id) => "flags" in hass.states[id].attributes),
      holiday: this._config.holiday_entity || binaries.find((id) => !("flags" in hass.states[id].attributes)),
    };
  }

  set hass(hass) {
    const lang = (hass.locale?.language || hass.language || "fi").slice(0, 2);
    const t = TEXTS[lang] || TEXTS.en;
    const ids = this._findEntities(hass);
    const names = (id) => {
      const state = id && hass.states[id];
      if (!state || state.state === "unavailable") return `<span class="muted">${t.unavailable}</span>`;
      if (state.state === "unknown" || !state.state) return `<span class="muted">${t.none}</span>`;
      return escapeHtml(state.state);
    };
    const flag = ids.flag && hass.states[ids.flag];
    const holiday = ids.holiday && hass.states[ids.holiday];
    let extra = "";
    if (flag && flag.state === "on") {
      extra += `<div class="extra"><ha-icon icon="mdi:flag"></ha-icon>${escapeHtml(flag.attributes.day_name || t.flag)}</div>`;
    }
    if (holiday && holiday.state === "on" && !(flag && flag.state === "on" && flag.attributes.day_name === holiday.attributes.day_name)) {
      extra += `<div class="extra"><ha-icon icon="mdi:party-popper"></ha-icon>${escapeHtml(holiday.attributes.day_name)}</div>`;
    }
    const key = JSON.stringify([ids, ids.today && hass.states[ids.today]?.state, ids.tomorrow && hass.states[ids.tomorrow]?.state, flag?.state, holiday?.state, lang]);
    if (key === this._lastKey) return;
    this._lastKey = key;
    const title = this._config.title ?? t.title;
    this.innerHTML = `
      <ha-card header="${escapeHtml(title)}">
        <style>
          .content { padding: 0 16px 16px; }
          .row { margin-bottom: 12px; }
          .label { color: var(--secondary-text-color); font-size: 0.9em; }
          .names { font-size: 1.3em; line-height: 1.4; }
          .tomorrow .names { font-size: 1.05em; }
          .muted { color: var(--secondary-text-color); font-style: italic; }
          .extra { display: flex; align-items: center; gap: 8px; margin-top: 4px; }
          .extra ha-icon { color: var(--primary-color); }
          .credit { color: var(--secondary-text-color); font-size: 0.7em; margin-top: 8px; }
        </style>
        <div class="content">
          <div class="row"><div class="label">${t.today}</div><div class="names">${names(ids.today)}</div></div>
          <div class="row tomorrow"><div class="label">${t.tomorrow}</div><div class="names">${names(ids.tomorrow)}</div></div>
          ${extra}
          <div class="credit">Helsingin yliopiston almanakkatoimisto</div>
        </div>
      </ha-card>`;
  }
}

if (!customElements.get("nimipaiva-card")) {
  customElements.define("nimipaiva-card", NimipaivaCard);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: "nimipaiva-card",
    name: "Nimipäivä card",
    description: "Today's and tomorrow's Finnish name days",
    documentationURL: "https://github.com/PilcQ/ha-nimipaivat",
  });
}
