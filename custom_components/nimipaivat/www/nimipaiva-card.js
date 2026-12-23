/* Nimipäivä card, bundled with the Nimipäivät integration. */
const DOMAIN = "nimipaivat";

// Calendars in almanac order, with an icon each.
const CALENDARS = [
  { key: "suomi", icon: "mdi:account" },
  { key: "ruotsi", icon: "mdi:account-outline" },
  { key: "saame", icon: "mdi:account-circle-outline" },
  { key: "ortod", icon: "mdi:church" },
  { key: "historiallinen", icon: "mdi:book-open-variant" },
  { key: "koira", icon: "mdi:dog" },
  { key: "kissa", icon: "mdi:cat" },
  { key: "hevonen", icon: "mdi:horse" },
];
const DISPLAY_MODES = ["icons", "labels", "both", "list"];

const TEXTS = {
  fi: {
    title: "Nimipäivät", today: "Tänään", tomorrow: "Huomenna", none: "Ei nimipäiviä", unavailable: "Ei saatavilla", flag: "Liputuspäivä",
    calendars: { suomi: "Suomalainen", ruotsi: "Suomenruotsalainen", saame: "Saamelainen", ortod: "Ortodoksinen", historiallinen: "Historiallinen", koira: "Koirat", kissa: "Kissat", hevonen: "Hevoset" },
  },
  sv: {
    title: "Namnsdagar", today: "I dag", tomorrow: "I morgon", none: "Inga namnsdagar", unavailable: "Inte tillgänglig", flag: "Flaggdag",
    calendars: { suomi: "Finsk", ruotsi: "Finlandssvensk", saame: "Samisk", ortod: "Ortodox", historiallinen: "Historisk", koira: "Hundar", kissa: "Katter", hevonen: "Hästar" },
  },
  en: {
    title: "Name days", today: "Today", tomorrow: "Tomorrow", none: "No name days", unavailable: "Unavailable", flag: "Flag day",
    calendars: { suomi: "Finnish", ruotsi: "Finland-Swedish", saame: "Sámi", ortod: "Orthodox", historiallinen: "Historical", koira: "Dogs", kissa: "Cats", hevonen: "Horses" },
  },
};

// Format a YYYY-MM-DD date the way the user chose in their Home Assistant profile
// (hass.locale.date_format: language, system, DMY, MDY or YMD), like the frontend does.
function formatDate(iso, locale) {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso || "");
  if (!match) return "";
  const date = new Date(Date.UTC(+match[1], +match[2] - 1, +match[3]));
  const format = locale?.date_format || "language";
  const language = format === "system" ? undefined : locale?.language || "fi";
  const formatter = new Intl.DateTimeFormat(language, { year: "numeric", month: "numeric", day: "numeric", timeZone: "UTC" });
  if (!["DMY", "MDY", "YMD"].includes(format)) return formatter.format(date);
  const parts = formatter.formatToParts(date);
  const value = (type) => parts.find((part) => part.type === type)?.value;
  const separator = parts.find((part) => part.type === "literal")?.value ?? ".";
  const order = { DMY: ["day", "month", "year"], MDY: ["month", "day", "year"], YMD: ["year", "month", "day"] }[format];
  return order.map(value).join(separator);
}

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
}

class NimipaivaCard extends HTMLElement {
  setConfig(config) {
    const display = config?.display ?? "icons";
    if (!DISPLAY_MODES.includes(display)) {
      throw new Error(`display must be one of: ${DISPLAY_MODES.join(", ")}`);
    }
    this._config = { ...config, display };
    this._lastKey = undefined;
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

  _names(state, t) {
    if (!state || state.state === "unavailable") return `<div class="names"><span class="muted">${t.unavailable}</span></div>`;
    // The calendars the user selected have an attribute each, also when empty.
    const selected = CALENDARS.filter((c) => Array.isArray(state.attributes[c.key]));
    const display = this._config.display;
    if (display === "list" || selected.length < 2) {
      if (state.state === "unknown" || !state.state) return `<div class="names"><span class="muted">${t.none}</span></div>`;
      return `<div class="names">${escapeHtml(state.state)}</div>`;
    }
    const rows = selected
      .filter((c) => state.attributes[c.key].length)
      .map((c) => {
        const label = t.calendars[c.key];
        const icon = display === "labels" ? "" : `<ha-icon class="cal-icon" icon="${c.icon}" title="${escapeHtml(label)}" aria-label="${escapeHtml(label)}"></ha-icon>`;
        const text = display === "icons" ? "" : `<span class="cal-label">${escapeHtml(label)}</span>`;
        return `<div class="cal-row" title="${escapeHtml(label)}">${icon}<div class="cal-names">${text}${escapeHtml(state.attributes[c.key].join(", "))}</div></div>`;
      });
    if (!rows.length) return `<div class="names"><span class="muted">${t.none}</span></div>`;
    return `<div class="names cal-rows">${rows.join("")}</div>`;
  }

  set hass(hass) {
    const lang = (hass.locale?.language || hass.language || "fi").slice(0, 2);
    const t = TEXTS[lang] || TEXTS.en;
    const ids = this._findEntities(hass);
    const today = ids.today && hass.states[ids.today];
    const tomorrow = ids.tomorrow && hass.states[ids.tomorrow];
    const flag = ids.flag && hass.states[ids.flag];
    const holiday = ids.holiday && hass.states[ids.holiday];
    const key = JSON.stringify([ids, today?.state, today?.attributes, tomorrow?.state, tomorrow?.attributes, flag?.state, holiday?.state, lang]);
    if (key === this._lastKey) return;
    this._lastKey = key;

    let extra = "";
    if (flag && flag.state === "on") {
      extra += `<div class="extra"><ha-icon icon="mdi:flag"></ha-icon>${escapeHtml(flag.attributes.day_name || t.flag)}</div>`;
    }
    if (holiday && holiday.state === "on" && !(flag && flag.state === "on" && flag.attributes.day_name === holiday.attributes.day_name)) {
      extra += `<div class="extra"><ha-icon icon="mdi:party-popper"></ha-icon>${escapeHtml(holiday.attributes.day_name)}</div>`;
    }
    const date = this._config.show_date === false ? "" : formatDate(today?.attributes?.date, hass.locale);
    const title = [this._config.title ?? t.title, date].filter(Boolean).join(" ");
    this.innerHTML = `
      <ha-card header="${escapeHtml(title)}">
        <style>
          .content { padding: 0 16px 16px; }
          .row { margin-bottom: 12px; }
          .label { color: var(--secondary-text-color); font-size: 0.9em; }
          .names { font-size: 1.3em; line-height: 1.4; }
          .tomorrow .names { font-size: 1.05em; }
          .cal-rows { font-size: 1.1em; }
          .tomorrow .cal-rows { font-size: 1em; }
          .cal-row { display: flex; align-items: flex-start; gap: 8px; margin-top: 2px; }
          .cal-icon { color: var(--secondary-text-color); --mdc-icon-size: 18px; width: 18px; height: 18px; flex: none; margin-top: 0.2em; }
          .cal-label { color: var(--secondary-text-color); font-size: 0.8em; margin-right: 6px; }
          .muted { color: var(--secondary-text-color); font-style: italic; }
          .extra { display: flex; align-items: center; gap: 8px; margin-top: 4px; }
          .extra ha-icon { color: var(--primary-color); }
          .credit { color: var(--secondary-text-color); font-size: 0.7em; margin-top: 8px; }
        </style>
        <div class="content">
          <div class="row"><div class="label">${t.today}</div>${this._names(today, t)}</div>
          <div class="row tomorrow"><div class="label">${t.tomorrow}</div>${this._names(tomorrow, t)}</div>
          ${extra}
          <div class="credit">Helsingin yliopiston almanakkatoimisto</div>
        </div>
      </ha-card>`;
  }
}

const registerCard = () => {
  if (customElements.get("nimipaiva-card")) return;
  customElements.define("nimipaiva-card", NimipaivaCard);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: "nimipaiva-card",
    name: "Nimipäivä card",
    description: "Today's and tomorrow's Finnish name days",
    documentationURL: "https://github.com/PilcQ/ha-nimipaivat",
  });
};

// Home Assistant swaps window.customElements for its own registry while it starts, and a
// card defined before that is lost ("Custom element doesn't exist"). So wait for the app.
if (document.querySelector("home-assistant") && !customElements.get("home-assistant")) {
  customElements.whenDefined("home-assistant").then(registerCard);
} else {
  registerCard();
}
