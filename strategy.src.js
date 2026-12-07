// DATA is prepended by build.py. Card designs live in Python; registry policy lives here.
const { protect } = DATA.overrides;
const collate = new Intl.Collator("sv", { numeric: true });
const compare = (a, b) => collate.compare(a, b);
const plain = value => String(value ?? "").normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
const words = value => plain(String(value).replace(/([a-z])([A-Z])/g, "$1 $2"))
  .replace(/[^\p{L}\p{N}]+/gu, " ").trim();
const html = value => String(value).replace(/[&<>"']/g, c =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
// JSON literals are expressions, including inside template interpolations. Escape brackets too,
// so a label containing ]]] cannot terminate a button-card template.
const literal = value => JSON.stringify(value).replace(/"(?:\\.|[^"\\])*"/g, quoted =>
  quoted.replace(/[<>\[\]\u2028\u2029]/g, c => "\\u" + c.charCodeAt(0).toString(16).padStart(4, "0")));
const cardName = value => `[[[ return ${literal(html(value))}; ]]]`;

function fill(value, vars) {
  if (Array.isArray(value)) return value.map(item => fill(item, vars));
  if (value && typeof value === "object")
    return Object.fromEntries(Object.entries(value).map(([k, v]) => [k, fill(v, vars)]));
  if (typeof value !== "string" || !value.includes("@@")) return value;
  const get = key => {
    if (!Object.hasOwn(vars, key)) throw new Error("Okänd kortvariabel " + key);
    return vars[key];
  };
  const exact = /^@@(\w+)@@$/.exec(value);
  return exact ? get(exact[1]) : value.replace(/@@(\w+)@@/g, (_, key) => get(key));
}

async function registry(hass, type, cache, idKey) {
  let records;
  try {
    records = await hass.callWS({ type: `config/${type}_registry/list` });
    if (!Array.isArray(records)) throw new Error("Ogiltigt registersvar");
  } catch (error) {
    // hass.entities uses hidden (boolean) and omits disabled entries. Both shapes
    // can provide area_id, device_id, labels and entity_category.
    const fallback = hass[cache];
    if (fallback == null && cache !== "floors")
      throw new Error(`Kunde inte läsa ${type}-registret: ${error.message || error}`);
    records = Object.entries(fallback || {}).map(([id, entry]) => ({ [idKey]: id, ...entry }));
  }
  return records;
}

function guessIcon(name) {
  const hints = [
    [/framsida/, "yardfront"], [/baksida/, "yardback"], [/\bbod\b/, "shed"], [/\bvind\b/, "attic"], [/uttag/, "plug"],
    [/bibliotek|musik/, "piano"], [/garage|verkstad/, "wheel"], [/hall|entre/, "hat"],
    [/kok/, "pot"], [/matrum|matsal/, "table"], [/sovrum|gastrum|barnrum/, "bed"],
    [/vardagsrum|biorum/, "tv"], [/tradgard|ute|balkong/, "flower"], [/kallare|forrad/, "bike"],
    [/badrum|tvatt/, "drop"], [/brytare/, "power"], [/biytor/, "bike"],
  ];
  return hints.find(([pattern]) => pattern.test(plain(name)))?.[1] || "house";
}

function makeRooms(areas, floors) {
  const floorById = new Map(floors.map(f => [f.floor_id, f]));
  const byId = new Map(areas.map(a => {
    const floor = floorById.get(a.floor_id);
    return [a.area_id, { key:"area-" + encodeURIComponent(a.area_id), name:a.name, art:DATA.overrides.art?.[a.area_id] || (/^mdi:bed/.test(a.icon || "") ? "bed" : guessIcon(a.name)),
      floor:floor ? encodeURIComponent(floor.floor_id) : null,
      temperature:a.temperature_entity_id, items:[] }];
  }));
  const unassigned = { key:"ej-tilldelade", name:"Ej tilldelade", art:"question", floor:null, items:[] };
  return { byId, unassigned };
}

const sensitive = /computer|dator|desktop|laptop|raspberry ?pi|server|network|natverk|router|modem|gateway|brandvagg|firewall|kyl|frys|fridge|refrigerat|freezer|heat|varme|pump|lock|door ?strike|\b(?:nuc|nas|las)|\b(?:pc|ups|ap)\b|dorrlas|portlas|ethernet|switchport|poe|wi ?fi|access ?point|radiator|element|avfukt|dehumidif|rattf|rat trap/;
const lampWords = /lampa|lampor|lampett|belysning|armatur|stralkastare|lysror|spotlight|downlight|\b(?:lamps?|lights?|bulbs?|led ?strip|dimmer)\b/;
function classify(domain, dc, lampSwitch) {
  if (domain === "sensor") return ["temperature","humidity","power","battery"].includes(dc) ? dc : null;
  if (domain === "switch") return lampSwitch ? "lamp" : "other";
  if (domain === "binary_sensor") {
    if (["door","window","opening","garage_door","safety"].includes(dc)) return "door";
    if (["motion","occupancy","presence"].includes(dc)) return "motion";
  }
  return ({ light:"lamp", fan:"fan", lock:"door", media_player:"media", cover:"blind", climate:"thermostat",
    scene:"scene", camera:"camera", siren:"siren" })[domain] || null;
}

function discover(hass, areas, floors, devices, entities) {
  const { byId:areaById, unassigned } = makeRooms(areas, floors);
  const deviceById = new Map(devices.map(d => [d.id,d]));
  const items = [], power = new Map(), visible = new Set();
  for (const reg of entities) {
    const id = reg.entity_id, state = hass.states[id], device = deviceById.get(reg.device_id);
    const labels = new Set([...(reg.labels || []), ...(device?.labels || [])]);
    if (!state || reg.disabled_by || reg.disabled || device?.disabled_by || reg.hidden_by || reg.hidden ||
      reg.entity_category || labels.has("fibaro_dolj")) continue;
    visible.add(id);
    const domain = id.split(".")[0];
    const name = state.attributes.friendly_name || reg.name || reg.original_name || id;
    const text = words([id, name, reg.name, reg.original_name, device?.name, device?.name_by_user].join(" "));
    const guarded = Boolean(protect[id] || labels.has("fibaro_skydda") || sensitive.test(text));
    const lampSwitch = !guarded && (labels.has("fibaro_lampa") || lampWords.test(words(id.split(".")[1] + " " + name)));
    const kind = classify(domain, state.attributes.device_class, lampSwitch);
    if (!kind) continue;
    const e = { id, domain, reg, state, name, kind, protected:guarded };
    const room = areaById.get(reg.area_id || device?.area_id) || unassigned;
    room.items.push(e);
    items.push(e);
    if (kind === "power") {
      const key = reg.device_id || id;
      if (!power.has(key)) power.set(key, []);
      power.get(key).push(id);
    }
  }

  // Raw HA exposes alternate power endpoints on motors and protected plugs.
  // Keep the rows visible, but never command those endpoints in a lighting batch.
  const guardedDevices = new Set(entities.filter(e => e.device_id &&
    (e.entity_id.startsWith("cover.") || protect[e.entity_id])).map(e => e.device_id));
  const otherSwitches = new Map();
  for (const e of items.filter(e => e.kind === "other" && e.reg.device_id)) {
    if (!otherSwitches.has(e.reg.device_id)) otherSwitches.set(e.reg.device_id,new Set());
    otherSwitches.get(e.reg.device_id).add(words(e.name));
  }
  for (const e of items) {
    const siblings = otherSwitches.get(e.reg.device_id);
    const alternate = e.domain === "light" && siblings &&
      (siblings.has(words(e.name)) || /\bbasic\b/.test(words(e.name)));
    if (["light","switch"].includes(e.domain) && (guardedDevices.has(e.reg.device_id) || alternate)) {
      e.protected = true;
      if (e.domain === "switch") e.kind = "other";
    }
  }
  // A light group can indirectly switch a protected outlet. Resolve nested groups
  // against visible, classified members. An opaque switch-as-light helper needs confirmation.
  const byId = new Map(items.map(e => [e.id,e]));
  const safe = new Map();
  function safeLamp(e, visiting) {
    if (!e || e.kind !== "lamp" || e.protected || visiting.has(e.id)) return false;
    if (safe.has(e.id)) return safe.get(e.id);
    const members = e.state.attributes.entity_id;
    const group = Array.isArray(members) || ["group","switch_as_x"].includes(e.reg.platform);
    if (!group) return true;
    visiting.add(e.id);
    const safeGroup = Array.isArray(members) && members.length > 0 &&
      members.every(id => safeLamp(byId.get(id),visiting));
    visiting.delete(e.id);
    safe.set(e.id,safeGroup);
    return safeGroup;
  }
  for (const e of items.filter(e => e.kind === "lamp")) {
    if (!safeLamp(e,new Set())) {
      e.protected = true;
      if (e.domain === "switch") e.kind = "other";
    }
  }
  const sortItems = (a,b) => compare(a.name,b.name) || compare(a.id,b.id);
  items.sort(sortItems);
  const rooms = [...areaById.values()];
  if (unassigned.items.length) rooms.push(unassigned);
  rooms.sort((a,b) => compare(a.name,b.name) || compare(a.key,b.key));
  for (const room of rooms) {
    room.items.sort(sortItems);
    // A dew point is a temperature too, but never the room's own reading.
    const temps = room.items.filter(e => e.kind === "temperature")
      .sort((a,b) => /dew_?point|daggpunkt/i.test(a.id) - /dew_?point|daggpunkt/i.test(b.id));
    room.temp = (temps.find(e => e.id === room.temperature) || temps.find(e => Number.isFinite(parseFloat(e.state.state))) ||
      temps[0] || room.items.find(e => e.kind === "thermostat" && e.state.attributes.current_temperature != null))?.id;
  }
  // Lowest floor first; floors without a level (Ute, Biytor) keep their order after them.
  const byLevel = [...floors].sort((a,b) => (a.level ?? Infinity) - (b.level ?? Infinity) || 0);
  return { rooms, floors:byLevel, items, power, visible };
}
const ids = items => items.map(e => e.id);
const ofKind = (items, ...kinds) => items.filter(e => kinds.includes(e.kind));
const wrap = (card, top = "11px") => fill(DATA.wrapper, { card, top });
const stack = (cards, columns = 1) => wrap({ type: "grid", square: false, columns, cards });
const empty = text => ({ type: "markdown", content: text });
const bodyCards = (cards, columns) => stack(cards.length ? cards : [empty("Inga enheter att visa.")], cards.length ? columns : 1);

function pills(tabs, active, dots = false) {
  const withDots = dots && tabs.length < 5;
  const make = tab => fill(DATA.pills[(withDots ? 2 : 0) + Number(tab.path === active)],
    { path: tab.path, name: cardName(tab.name) });
  const result = make(tabs[0]);
  result.custom_fields = Object.fromEntries(tabs.map((tab,i) => ["p" + i, make(tab).custom_fields.p0]));
  const grid = result.styles.grid;
  grid[0]["grid-template-areas"] = "'" + Object.keys(result.custom_fields).join(" ") + "'";
  grid[1]["grid-template-columns"] = tabs.length > 4 ? `1.35fr repeat(${tabs.length-1},minmax(0,1fr))` :
    `repeat(${tabs.length}, minmax(0,120px))`;
  return result;
}

function strip(rooms, prefix) {
  const make = r => fill(DATA.strip, { art:r.art, name:cardName(r.name), key:r.key, prefix });
  const result = make(rooms[0]);
  result.custom_fields = Object.fromEntries(rooms.slice(0,5).map((r,i) => ["r"+i, make(r).custom_fields.r0]));
  const keys = Object.keys(result.custom_fields);
  result.styles.grid[0]["grid-template-areas"] = "'" + keys.join(" ") + "'";
  result.styles.grid[1]["grid-template-columns"] = `repeat(${keys.length},minmax(0,76px))`;
  return result;
}

function tile(room, path, temp, dots) {
  const card = fill(DATA.tile, { name:cardName(room.name), art:room.art, path,
    temp:literal(room.temp || null), lamps:literal(ids(ofKind(room.items || [], "lamp"))) });
  for (const [field, show] of [["t",temp && room.temp],["l",dots]]) {
    if (!show) { delete card.custom_fields[field]; delete card.styles.custom_fields[field]; }
  }
  return card;
}

// The same unit conversion and twin-meter selection feed both the bar and each row.
const watts = `const watts = ids => {
  const values = ids.flatMap(id => {
    const s = states[id], v = parseFloat(s?.state);
    if (!Number.isFinite(v)) return [];
    return [v * ({ kW:1000, mW:0.001 }[s.attributes.unit_of_measurement] || 1)];
  });
  return values.length ? Math.max(...values) : null;
};`;

function row(e, power) {
  const { id, kind, domain, name } = e;
  const onOff = domain === "light" || domain === "switch";
  const dimmer = domain === "light" && !e.protected &&
    e.state.attributes.supported_color_modes?.some(mode => !["onoff","unknown"].includes(mode));
  const style = onOff ? (dimmer ? "dimmer" : "toggle") :
    ["scene","blind","thermostat","fan"].includes(kind) ? kind : "sensor";
  const art = ({ humidity:"drop", temperature:"thermo", media:"tv", motion:"motion", door:"frontdoor", camera:"camera", power:"bolt", battery:"battery" })[kind] || "siren";
  const card = fill(DATA.rows[style], { entity:id, id:literal(id), htmlName:literal(html(name)),
    art, question:`Starta ${name}?`, consumption:`${watts} const p = watts(${literal(power.get(e.reg.device_id) || [])});
      return p === null ? '' : 'Förbrukning: ' + String(p).replace('.', ',') + ' W';` });
  if (onOff && (kind !== "lamp" || e.protected)) {
    const question = typeof protect[id] === "string" ? protect[id] : `Växla strömmen till ${name}?`;
    card.tap_action.confirmation = { text:question };
    card.hold_action.confirmation = { text:`Öppna Home Assistants reglage för ${name}? Där kan strömmen växlas direkt.` };
  } else if (e.protected && ["blind","thermostat","fan","media","siren","door","scene"].includes(kind)) {
    // Native tile features execute independently of the containing card's tap confirmation.
    if (card.custom_fields.c) {
      delete card.custom_fields.c;
      delete card.styles.custom_fields.c;
      card.styles.grid[0]["grid-template-areas"] = "'t r' 's r'";
    }
    const confirmation = { text:`Öppna Home Assistants reglage för ${name}?` };
    if (card.tap_action.action === "more-info") card.tap_action.confirmation = confirmation;
    card.hold_action.confirmation = confirmation;
  }
  return card;
}

// Things you can operate go on top, readings at the bottom. The sort is stable, so names stay in order.
const order = ["lamp","other","fan","scene","blind","thermostat"];
const rank = e => ["sensor","binary_sensor"].includes(e.domain) ? order.length + 1 :
  order.includes(e.kind) ? order.indexOf(e.kind) : order.length;
const byRank = list => [...list].sort((a,b) => rank(a) - rank(b));

// A relay or blind card already shows its device's consumption, so those meters get no row of
// their own. Z-Wave "Basic" duplicates don't count: a multisensor's meter should stay visible.
function mergeMeters(list) {
  const hosts = new Set(list.filter(e => ["light","switch","cover","fan"].includes(e.domain) &&
    !/\bbasic\b/.test(words(e.name))).map(e => e.reg.device_id).filter(Boolean));
  return list.filter(e => e.kind !== "power" || !hosts.has(e.reg.device_id));
}

function makeView(path, title, body, parent = "hem", sub, extra) {
  const result = fill(DATA.frame, { path, name:cardName(title), parent, body:null });
  result.title = title;
  const cards = result.cards[0].cards;
  if (sub) cards[1] = sub;
  cards.splice(2,1,...body);
  if (extra) {
    cards.at(-2).styles.card.at(-1).height = "104px";
    cards.splice(-1,0,extra);
  }
  return result;
}

function category(views, { rooms, floors, power }, prefix, title, kinds, options = {}) {
  const selected = rooms.map(room => ({ room, list:room.items.filter(e => kinds.includes(e.kind)) }))
    .filter(group => group.list.length);
  const tabs = [{ path:prefix, name:"Alla Rum" }, ...floors.map(f => {
    const floor = encodeURIComponent(f.floor_id);
    return { floor, name:f.name, path:`${prefix}-plan-${floor}` };
  })];
  for (const tab of tabs) {
    const groups = selected.filter(g => !tab.floor || g.room.floor === tab.floor);
    const top = [];
    if (options.actions) {
      const targets = groups.flatMap(g => ids(g.list.filter(e => !e.protected)));
      const where = tab.floor ? " på " + tab.name : "";
      if (targets.length) top.push(stack(options.actions.map(([name,service,verb]) =>
        fill(DATA.action, { name, service, targets, question:verb + where + "?" })), options.actions.length));
    }
    const tiles = groups.map(({room}) => tile(prefix === "dorrar" ? { ...room, art:"frontdoor" } : room,
      prefix + "-" + room.key, options.temp, options.dots));
    views.push(makeView(tab.path, title, [...top, bodyCards(tiles,3)], "hem", pills(tabs,tab.path,options.dots), options.extra));
  }
  for (const {room,list} of selected) {
    const neighbours = selected.map(g => g.room).filter(r => r.floor === room.floor);
    const start = Math.max(0,Math.min(neighbours.indexOf(room) - 2, neighbours.length - 5));
    views.push(makeView(prefix + "-" + room.key, room.name, [bodyCards(byRank(list).map(e => row(e,power)),1)], prefix,
      strip(neighbours.slice(start,start + 5),prefix)));
  }
}

// Våningar: every floor, then the rooms on that floor, then the room's devices.
function floorPages(views, { rooms, floors, power }) {
  const groups = floors.map(f => {
    const floor = encodeURIComponent(f.floor_id);
    return { id:f.floor_id, name:f.name, art:[1,2,3].includes(f.level) ? "floor" + f.level : guessIcon(f.name),
      path:"rum-plan-" + floor, rooms:rooms.filter(r => r.floor === floor) };
  });
  const loose = rooms.filter(r => !r.floor);
  if (floors.length && loose.length)
    groups.push({ name:"Utan våning", art:"question", path:"rum-ovriga", rooms:loose });
  const roomTiles = list => bodyCards(list.map(r => tile(r,"rum-" + r.key,true,true)),3);
  // Ute and Biytor have no floor page of their own: their rooms sit directly on the Våningar page.
  const direct = groups.filter(g => ["ute","biytor"].includes(g.id));
  const pages = groups.filter(g => !direct.includes(g));
  const floorTile = g => tile({ name:g.name, art:g.art, items:g.rooms.flatMap(r => r.items) },g.path,false,true);
  // Rows of three: the floors, then outside, then the side spaces, then leftovers.
  const preferred = ["framsida_2","baksida","ute_bod","kallare","garage","vind","tillfalliga_uttag"]
    .map(id => "area-" + id);
  const place = r => (preferred.indexOf(r.key) + 1) || preferred.length + 1;
  const directRooms = direct.flatMap(g => g.rooms).sort((a,b) => place(a) - place(b));
  const startTiles = [...pages.filter(g => g.id).map(floorTile),
    ...directRooms.map(r => tile(r,"rum-" + r.key,true,true)),
    ...pages.filter(g => !g.id).map(floorTile)];
  views.push(makeView("rum","Rum",[floors.length ? bodyCards(startTiles,3) : roomTiles(rooms)]));
  for (const g of pages)
    views.push(makeView(g.path,g.name,[roomTiles(g.rooms)],"rum",pills(pages,g.path)));
  for (const room of rooms) {
    const group = groups.find(g => g.rooms.includes(room));
    const neighbours = group ? group.rooms : rooms;
    const start = Math.max(0,Math.min(neighbours.indexOf(room) - 2, neighbours.length - 5));
    views.push(makeView("rum-" + room.key, room.name, [bodyCards(byRank(mergeMeters(room.items)).map(e => row(e,power)),1)],
      pages.includes(group) ? group.path : "rum", strip(neighbours.slice(start,start + 5),"rum")));
  }
}

function dashboard(model) {
  const { rooms, items, power, visible } = model;
  const byKind = (...kinds) => ofKind(items, ...kinds);
  const source = Object.fromEntries(Object.entries(DATA.sources).map(([k,id]) => [k, visible.has(id) ? id : null]));
  source.weather ||= [...visible].sort().find(id => id.startsWith("weather.")) || null;
  const media = byKind("media");
  const lowBattery = `${literal(ids(byKind("battery")))}.map(id => states[id]).filter(s => s && parseFloat(s.state) <= 25)`;
  const offline = `${literal(ids(items))}.filter(id => !states[id] || states[id].state === 'unavailable')`;
  // The consumption bar totals endpoint meters. Solar forecasts and the whole-house
  // meter still have room rows, but adding them here would misstate consumption.
  const consumptionMeters = [...power.values()].map(group => group.filter(id => !/shellyem3|power_production/.test(id)));
  const vars = { ...Object.fromEntries(Object.entries(source).map(([k,v]) => [k,literal(v)])),
    lamps:literal(ids(byKind("lamp"))), blinds:literal(ids(byKind("blind"))), media:literal(ids(media)),
    temps:literal(rooms.filter(r => r.temp && r.floor !== "ute").map(r => r.temp)),
    lowBattery, offline,
    problems:`(${lowBattery}.length + ${offline}.length + Number(Number(states[${literal(source.humidity)}]?.state) > 75))`,
    powerTotal:`${watts} const total = ${literal(consumptionMeters)}.reduce((n,ids) => n + (watts(ids) || 0),0);
      return 'Energiförbrukning: ' + Math.round(total) + 'W';` };
  const views = [fill(DATA.home, vars)];
  const rows = list => byRank(list).map(e => row(e,power));
  const simple = (path,title,cards,parent = "hem",sub,extra) =>
    views.push(makeView(path,title,[bodyCards(cards,1)],parent,sub || pills([{path,name:"Alla Rum"}],path),extra));
  const climate = ["thermostat","temperature","humidity"];
  category(views,model,"belysning","Belysning",["lamp"],{ dots:true,
    actions:[["Släck alla","homeassistant.turn_off","Släcka all belysning"]] });
  category(views,model,"klimat","Klimat",climate,{ temp:true,extra:DATA.zones[0] });
  category(views,model,"jalusi","Jalusistyrning",["blind"],{ actions:[
    ["Alla upp","cover.open_cover","Öppna alla rullgardiner"],["Alla ner","cover.close_cover","Stänga alla rullgardiner"]] });
  simple("klimat-enheter","Klimat",rows(byKind(...climate)),"hem",null,DATA.zones[1]);
  simple("scener","Scener",rows(byKind("scene")));
  simple("larm","Larm",rows(byKind("siren")));
  const cameras = byKind("camera");
  const cameraTabs = cameras.map((e,i) => ({ path:i ? "kameror-" + (i+1) : "kameror", name:String(i+1).padStart(2,"0") }));
  cameras.forEach((e,i) => views.push(makeView(cameraTabs[i].path,"Kameror",
    [wrap({ type:"picture-entity",entity:e.id,name:e.name },"26px")],"hem",pills(cameraTabs,cameraTabs[i].path))));
  if (!cameras.length) simple("kameror","Kameror",[]);
  views.push(makeView("plugins","Plugins",[stack([
    tile({ name:"Media", art:"tv" },"plugins-media"),
    tile({ name:"Övriga brytare", art:"power" },"plugins-ovrigt"), ...DATA.links],3)],"hem",DATA.pluginTabs[0]));
  simple("plugins-media","Plugins",media.map(e => e.protected ? row(e,power) :
    { type:"media-control",entity:e.id }),"plugins",DATA.pluginTabs[1]);
  simple("plugins-ovrigt","Plugins",rows(byKind("other")),"plugins",DATA.pluginTabs[2]);
  floorPages(views,model);
  category(views,model,"dorrar","Dörrar & fönster",["door"]);
  simple("rorelse","Rörelsevakter",rows(byKind("motion")));
  simple("meddelanden","Notifications",[DATA.note],"hem",DATA.noteTabs[0]);
  const historyIds = ids(byKind("lamp","blind","door","fan","other"));
  views.push(makeView("historik","Notifications",[wrap(historyIds.length ?
    { type:"logbook",hours_to_show:24,target:{ entity_id:historyIds } } : empty("Ingen historik att visa."))],"hem",DATA.noteTabs[1]));
  simple("elpris","Elpris",[fill(DATA.chart,vars)],"hem",{ type:"custom:button-card",template:"info" });
  const weather = source.weather ? ["hourly","daily"].map(type => ({ type:"weather-forecast",entity:source.weather,
    forecast_type:type,show_current:type === "hourly" })) : [];
  const info = { type:"custom:button-card",template:"info" };
  simple("vader","Väder",weather,"hem",info);
  const graphs = [["humidity","Fukt"],["temperature","Temperatur"]].filter(([key]) => source[key]).map(([key,name]) =>
    ({ type:"history-graph", ...(key === "humidity" ? { title:"Krypgrunden, 7 dagar" } : {}),
      hours_to_show:168, entities:[{ entity:source[key],name }] }));
  simple("halsa","Hälsa",[fill(DATA.system,vars),fill(DATA.batteries,vars),fill(DATA.offline,vars),...graphs],"hem",info);
  return { title:"Fibaro", kiosk_mode:{ hide_header:true,hide_sidebar:true }, button_card_templates:fill(DATA.templates,vars), views };
}

class FibaroDashboardStrategy extends HTMLElement {
  static get registryDependencies() { return ["areas","floors","devices","entities"]; }

  static async generate(config, hass) {
    try {
      const registries = await Promise.all([
        registry(hass,"area","areas","area_id"), registry(hass,"floor","floors","floor_id"),
        registry(hass,"device","devices","id"), registry(hass,"entity","entities","entity_id"),
      ]);
      return dashboard(discover(hass,...registries));
    } catch (error) {
      return { title:"Fibaro", kiosk_mode:{ hide_header:false,hide_sidebar:false }, button_card_templates:{},
        views:[{ path:"hem",title:"Fibaro",cards:[{ type:"markdown",title:"Kunde inte skapa instrumentpanelen",
          content:"Ladda om sidan och kontrollera registren.\n\n" + html(error.message || error) }] }] };
    }
  }
}

if (!customElements.get("ll-strategy-dashboard-fibaro"))
  customElements.define("ll-strategy-dashboard-fibaro", FibaroDashboardStrategy);
