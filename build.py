"""Generates dashboard.json and fibaro.yaml for the Fibaro-style dashboard (modelled on a recording of the old app)."""
import json
import pathlib
from urllib.parse import quote

from icons import ART, DEFS

OUT = pathlib.Path(__file__).parent
BASE = "/dashboard-fibaro"
HA_MENUS = "/lovelace"
THEME = "Fibaro"

# ---------------------------------------------------------------- room and row icons (original drawings)
ART.update({
    "piano": '<path d="M12 22q40-18 62 2 16 14 14 34l-76 6z" fill="url(#k)"/><path d="M12 62l76-6v12l-76 8z" fill="#111"/><path d="M16 66l68-5v7l-68 6z" fill="#fff"/><path d="M22 66v7M30 65v7M38 65v7M46 64v7M54 64v7M62 63v7M70 63v7M78 62v7" stroke="#222" stroke-width="2.500"/><path d="M18 75v18M80 69v18M50 73v14" stroke="#16181b" stroke-width="6"/>',
    "frontdoor": '<path d="M36 94V10q22-8 44 0v84z" fill="url(#w)" stroke="#3d1f08" stroke-width="3"/><path d="M45 20q13-6 26 0v28H45z" fill="#2a1406"/><path d="M58 17v31M45 33h26" stroke="#8a4f1d" stroke-width="3"/><rect x="45" y="56" width="26" height="30" fill="#7a431a"/><circle cx="72" cy="54" r="3" fill="#f5d36a"/><rect x="12" y="26" width="15" height="20" rx="3" fill="url(#y)" stroke="#555" stroke-width="3"/><path d="M30 94h58" stroke="#ddd" stroke-width="4"/>',
    "hat": '<rect x="8" y="18" width="84" height="13" rx="4" fill="url(#w)"/><circle cx="14" cy="25" r="3" fill="#f5d36a"/><circle cx="86" cy="25" r="3" fill="#f5d36a"/><ellipse cx="50" cy="62" rx="32" ry="26" fill="#e8cf9c" stroke="#a8854a" stroke-width="2"/><ellipse cx="50" cy="58" rx="19" ry="17" fill="#f3e0b4"/><path d="M31 60q19 14 38 0" fill="none" stroke="#6b3d16" stroke-width="5"/>',
    "table": '<path d="M20 30v30M80 30v30M32 22v24M68 22v24" stroke="#8c1d14" stroke-width="8"/><ellipse cx="50" cy="52" rx="44" ry="17" fill="url(#w)"/><path d="M18 62v28M82 62v28M38 68v24M62 68v24" stroke="#5e2e10" stroke-width="5"/><g fill="#f4f6f8"><ellipse cx="32" cy="50" rx="8" ry="3.500"/><ellipse cx="68" cy="50" rx="8" ry="3.500"/><ellipse cx="50" cy="44" rx="8" ry="3.500"/><ellipse cx="50" cy="60" rx="8" ry="3.500"/></g>',
    "bed": '<rect x="14" y="22" width="72" height="24" rx="4" fill="url(#w)"/><path d="M8 52q0-10 10-10h64q10 0 10 10v18H8z" fill="url(#r)"/><rect x="20" y="37" width="26" height="13" rx="5" fill="#fff"/><rect x="54" y="37" width="26" height="13" rx="5" fill="#fff"/><rect x="8" y="68" width="84" height="10" fill="url(#w)"/><path d="M14 78v13M86 78v13" stroke="#8a4f1d" stroke-width="6"/>',
    "pot": '<path d="M20 46h60l-6 36q-2 9-24 9t-24-9z" fill="#f1e2c4" stroke="#a8894f" stroke-width="2"/><path d="M20 53H7M80 53h13" stroke="#b8772f" stroke-width="7" stroke-linecap="round"/><ellipse cx="50" cy="46" rx="30" ry="8" fill="#8a6a3a"/><path d="M22 30q28-20 52-14l4 12q-28-2-52 14z" fill="#f6ead0" stroke="#a8894f" stroke-width="2"/><circle cx="48" cy="17" r="6" fill="url(#w)"/><path d="M30 56q2 22 12 28" stroke="#fff" stroke-width="5" fill="none" opacity=".7"/>',
    "wheel": '<circle cx="50" cy="50" r="42" fill="#15171a"/><circle cx="50" cy="50" r="29" fill="url(#s)"/><g stroke="#4a525c" stroke-width="7"><path d="M50 50V24M50 50l25-8M50 50l15 21M50 50L35 71M50 50l-25-8"/></g><circle cx="50" cy="50" r="9" fill="url(#s)" stroke="#3a4048" stroke-width="2"/><path d="M68 60a22 22 0 0 1-10 11" stroke="#d0261a" stroke-width="7" fill="none"/>',
    "bike": '<g fill="none" stroke="#e6ebf0" stroke-width="3.500"><circle cx="24" cy="64" r="19"/><circle cx="76" cy="64" r="19"/><path d="M24 64l15-27h28L50 64H24zM39 37l11 27M67 37l9 27M32 34h14M62 28h9l-4 9"/></g><circle cx="50" cy="64" r="5" fill="#aeb6bf"/>',
    "car": '<path d="M28 44q2-28 22-28t22 28z" fill="url(#y)"/><path d="M35 40q2-17 15-17t15 17z" fill="url(#b)"/><path d="M20 46q30-10 60 0l6 28q-36 12-72 0z" fill="url(#y)"/><path d="M38 50q12-3 24 0l-3 26H41z" fill="#f2b705"/><circle cx="25" cy="56" r="8" fill="url(#s)"/><circle cx="75" cy="56" r="8" fill="url(#s)"/><rect x="14" y="75" width="18" height="17" rx="6" fill="#111"/><rect x="68" y="75" width="18" height="17" rx="6" fill="#111"/><rect x="30" y="76" width="40" height="7" rx="3" fill="url(#s)"/>',
    "tv": '<rect x="18" y="18" width="64" height="42" rx="3" fill="url(#k)" stroke="#8d97a3"/><rect x="23" y="23" width="54" height="32" fill="#1d3f66"/><path d="M42 60h16l3 7H39z" fill="url(#s)"/><rect x="12" y="68" width="76" height="8" fill="url(#w)"/><path d="M18 76v14M82 76v14" stroke="#5e2e10" stroke-width="5"/><rect x="6" y="30" width="8" height="46" rx="2" fill="url(#w)"/><rect x="86" y="30" width="8" height="46" rx="2" fill="url(#w)"/>',
    "power": '<rect x="12" y="8" width="76" height="82" fill="#fff"/><path d="M34 33a25 25 0 1 0 32 0" fill="none" stroke="#3a1150" stroke-width="9" stroke-linecap="round"/><path d="M50 17v32" stroke="#3a1150" stroke-width="9" stroke-linecap="round"/>',
    "flower": '<path d="M50 48v46M50 74q-14-2-18-16M50 80q13-3 18-16" stroke="#3f8f3a" stroke-width="4" fill="none"/><g fill="#a62a9c"><ellipse cx="50" cy="17" rx="9" ry="15"/><ellipse cx="33" cy="30" rx="15" ry="9" transform="rotate(20 33 30)"/><ellipse cx="67" cy="30" rx="15" ry="9" transform="rotate(-20 67 30)"/><ellipse cx="39" cy="46" rx="9" ry="14" transform="rotate(40 39 46)"/><ellipse cx="61" cy="46" rx="9" ry="14" transform="rotate(-40 61 46)"/></g><circle cx="50" cy="34" r="7" fill="url(#y)"/>',
    "question": '<path d="M30 33q0-23 22-23 21 0 21 20 0 11-11 19-7 5-7 15H43q0-15 10-22 7-5 7-11 0-9-9-9t-10 11z" fill="url(#s)" stroke="#5f6975" stroke-width="2"/><circle cx="49" cy="83" r="9" fill="url(#s)" stroke="#5f6975" stroke-width="2"/>',
    "bulboff": '<path d="M50 6C32 6 21 19 21 35c0 11 7 17 11 24 2 4 3 7 3 10h30c0-3 1-6 3-10 4-7 11-13 11-24C79 19 68 6 50 6z" fill="url(#s)" opacity=".85"/><path d="M42 68l-5-24 8 6 5-7 5 7 8-6-5 24" fill="none" stroke="#5f6975" stroke-width="2"/><rect x="36" y="69" width="28" height="20" rx="5" fill="url(#s)"/><path d="M36 75h28M36 81h28" stroke="#4d5560" stroke-width="2"/>',
    "cross": '<circle cx="50" cy="50" r="42" fill="#0b1f40" stroke="url(#s)" stroke-width="9"/><path d="M33 33l34 34M67 33L33 67" stroke="#fff" stroke-width="11" stroke-linecap="round"/>',
    "radiator": '<g transform="rotate(-25 50 50)"><rect x="22" y="28" width="56" height="44" rx="12" fill="url(#s)"/><ellipse cx="30" cy="50" rx="14" ry="22" fill="#e9edf1" stroke="#7b848e" stroke-width="3"/><ellipse cx="30" cy="50" rx="6" ry="11" fill="url(#b)"/><path d="M52 30v40M62 30v40M72 33v34" stroke="#7b848e" stroke-width="2"/></g>',
    "drop": '<path d="M50 8C36 34 22 48 22 66a28 28 0 0 0 56 0C78 48 64 34 50 8z" fill="url(#b)"/><ellipse cx="38" cy="62" rx="6" ry="11" fill="#fff" opacity=".6"/>',
    "shield": '<path d="M50 6l38 12v28q-3 34-38 48Q15 80 12 46V18z" fill="url(#s)"/><path d="M50 16l29 9v21q-3 26-29 37-26-11-29-37V25z" fill="#1d5f9e"/><path d="M39 38q1-12 12-12 12 0 12 11 0 6-6 10-5 3-5 9h-8q0-9 6-13 4-3 4-6t-4-4q-4 0-4 6z" fill="#fff"/><circle cx="48" cy="67" r="5" fill="#fff"/>',
})


ART["health"] = '<path d="M50 90C20 68 8 52 8 34c0-14 10-24 23-24 8 0 15 4 19 11 4-7 11-11 19-11 13 0 23 10 23 24 0 18-12 34-42 56z" fill="url(#r)"/><path d="M10 48h22l8-18 12 36 9-24 6 6h23" fill="none" stroke="#fff" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/>'


def icon(name):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">{DEFS}{ART[name]}</svg>'
    return "data:image/svg+xml," + quote(svg)


def img(art, size):
    """Use only inside a JS template literal; the picture data lives once in the "row" template."""
    return f'<img src="${{variables.pics.{art}}}" style="display:block;width:{size}px;height:{size}px">'


def static_img(art, size):
    return f"[[[ return `{img(art, size)}`; ]]]"


# ---------------------------------------------------------------- small helpers
PRESS = ("ha-card{transition:transform .12s ease,box-shadow .12s ease,filter .12s ease}"
         "ha-card:active{transform:scale(.95);filter:brightness(1.35);box-shadow:0 0 14px #2aa4ee99 !important}"
         "@keyframes fibpulse{0%,100%{transform:scale(1)}50%{transform:scale(1.09)}}"
         "@keyframes fibheat{0%,100%{filter:drop-shadow(0 0 2px #ff7a30)}50%{filter:drop-shadow(0 0 10px #ff4a10)}}")
SLIDE = "@keyframes fibin{from{transform:translateX(36px);opacity:0}to{transform:none;opacity:1}}"
NONE = {"action": "none"}
BARE = [{"background": "none"}, {"border": "none"}, {"box-shadow": "none"}, {"padding": "0"}]
ROW_BG = [{"background": "#0a1c3b"}, {"border": "1px solid #1a3a6a"}, {"border-radius": "9px"}]


def nav(path):
    return {"action": "navigate", "navigation_path": path if path.startswith("/") else f"{BASE}/{path}"}


def button(**kw):
    return {"type": "custom:button-card", **kw}


def pic(art, **kw):
    """A card whose picture is one of the drawings (stored once, as a button-card template)."""
    return button(template=f"i_{art}", show_entity_picture=True, **kw)


def grid_style(areas, columns, **extra):
    return [{"grid-template-areas": areas}, {"grid-template-columns": columns}] + [{k.replace("_", "-"): v} for k, v in extra.items()]


def wrap(card, top="11px"):
    """Side padding and a maximum width; do_not_eval leaves nested JS templates to the nested cards."""
    return button(tap_action=NONE, custom_fields={"c": {"card": card, "do_not_eval": True}}, extra_styles=SLIDE,
                  styles={"card": BARE + [{"padding": f"{top} 8px 0"}],
                          "grid": grid_style("'c'", "minmax(0, 1fr)"),
                          "custom_fields": {"c": [{"width": "min(calc(100vw - 16px), 544px)"}, {"justify-self": "center"}, {"text-align": "left"}, {"animation": "fibin .22s ease-out"}]}})


def stack(cards, columns=1):
    return wrap({"type": "grid", "columns": columns, "square": False, "cards": cards})


# ---------------------------------------------------------------- frame: header, second bar, bottom bar
UPDATES = "Object.values(states).filter(s => s.entity_id.startsWith('update.') && s.state === 'on')"
BADGE = ("[[[ const n = " + UPDATES + ".length; return n ? `<span style=\"display:block;min-width:20px;height:20px;line-height:20px;"
         "border-radius:10px;background:radial-gradient(#ff6a5c,#b5160b);border:1px solid #fff;font-size:12px;color:#fff\">${n}</span>` : ''; ]]]")


def small_button(art, action, badge=False):
    card = pic(art, show_name=False, tap_action=action, triggers_update="all", styles={
        "card": [{"height": "36px"}, {"padding": "2px"}, {"border-radius": "7px"}, {"border": "1px solid #2f86cf"},
                 {"background": "linear-gradient(#1c69b2,#0a3566)"}, {"overflow": "visible"}],
        "entity_picture": [{"width": "28px"}, {"height": "28px"}]})
    if badge:
        card["custom_fields"] = {"badge": BADGE}
        card["styles"]["custom_fields"] = {"badge": [{"position": "absolute"}, {"top": "-8px"}, {"right": "-8px"}]}
    return card


def header(title, parent):
    """parent=None (the home page): the back arrow leaves for the normal Home Assistant menus."""
    label = button(name=title, tap_action=NONE, styles={
        "card": BARE + [{"height": "36px"}],
        "name": [{"font-size": "19px"}, {"font-weight": "700"}, {"color": "#fff"}, {"text-shadow": "0 1px 3px #000a"}]})
    back = nav(parent if parent else HA_MENUS)
    return button(tap_action=NONE,
                  custom_fields={"a": {"card": small_button("home", nav("hem"))}, "b": {"card": small_button("envelope", nav("meddelanden"), True)},
                                 "t": {"card": label}, "c": {"card": small_button("back", back)}},
                  styles={"card": [{"border": "none"}, {"border-radius": "0"}, {"padding": "9px 10px"}, {"overflow": "visible"},
                                   {"background": "radial-gradient(ellipse 60% 120% at 50% 55%,#55c6f5 0%,#1579c4 40%,#0b4a8f 75%,#093a74 100%)"}],
                          "grid": grid_style("'a b t c'", "42px 42px 1fr 42px", column_gap="10px"),
                          "custom_fields": {k: [{"overflow": "visible"}] for k in "abtc"}})


BAR = [{"border": "none"}, {"border-radius": "0"}, {"height": "56px"}, {"background": "#091a38"}, {"border-bottom": "1px solid #1b3b6c"}]

# One power reading per device (Z-Wave exposes twin sensors); the 3-phase meter and solar forecast are skipped.
POWER = """[[[ const best = {};
Object.values(states).forEach(s => {
  const id = s.entity_id;
  if (!id.startsWith('sensor.') || s.attributes.device_class !== 'power' || /shellyem3|power_production/.test(id)) return;
  const v = parseFloat(s.state); if (isNaN(v)) return;
  const dev = (hass.entities[id] || {}).device_id || id;
  best[dev] = Math.max(best[dev] || 0, v);
});
return 'Energiförbrukning: ' + Math.round(Object.values(best).reduce((a, b) => a + b, 0)) + 'W'; ]]]"""


PRICE = "sensor.nordpool_kwh_se3_sek_3_10_025"
PEOPLE = ("[[[ const p = Object.values(states).filter(x => x.entity_id.startsWith('person.') && x.state === 'home');"
          " const faces = p.map(x => x.attributes.entity_picture ? `<img src=\"${x.attributes.entity_picture}\" title=\"${x.attributes.friendly_name}\" style=\"width:19px;height:19px;border-radius:10px;border:1px solid #6fd08c;object-fit:cover;margin-right:3px\">`"
          " : `<span style=\"display:inline-block;width:19px;height:19px;line-height:19px;border-radius:10px;background:#1c69b2;font-size:11px;margin-right:3px\">${x.attributes.friendly_name[0]}</span>`).join('');"
          " return `<div style=\"display:flex;align-items:center\"><ha-icon icon=\"mdi:home\" style=\"--mdc-icon-size:17px;margin-right:4px\"></ha-icon>${faces || '<span style=\"font-size:11px;color:#8a93a3\">Ingen hemma</span>'}</div>`; ]]]")


def link_text(template, path, align):
    return button(name=template, tap_action={**nav(path), "haptic": "light"}, extra_styles=PRESS, styles={
        "card": BARE + [{"color": "#fff"}],
        "name": [{"font-size": "11.500px"}, {"line-height": "17px"}, {"white-space": "nowrap"}, {"justify-self": align}, {"text-align": "right" if align == "end" else "left"}]})


def info_template():
    price = f"[[[ const s = states['{PRICE}']; if (!s || isNaN(s.state)) return ''; const a = s.attributes; const v = Number(s.state);" \
            " const c = v < a.average * 0.85 ? '#5fe08a' : v > a.average * 1.15 ? '#ff7a6b' : '#ffd24a';" \
            " return `Elpris: <b style=\"color:${c}\">${v.toFixed(2).replace('.', ',')} kr</b> ›`; ]]]"
    weather = "[[[ const w = states['weather.forecast_hem']; if (!w) return ''; const a = w.attributes; return `Temperatur: ${Math.round(a.temperature)}°C<br>Luftfuktighet: ${a.humidity}%<br>Vind: ${Math.round(a.wind_speed)}km/h ›`; ]]]"
    return {
        "triggers_update": "all", "tap_action": NONE,
        "custom_fields": {"left": PEOPLE, "power": POWER,
                          "price": {"card": link_text(price, "elpris", "start")},
                          "time": "[[[ return new Date().toLocaleTimeString('sv-SE', {hour: '2-digit', minute: '2-digit'}); ]]]",
                          "date": "[[[ return new Date().toLocaleDateString('sv-SE'); ]]]",
                          "wx": {"card": link_text(weather, "vader", "end")}},
        "styles": {
            "card": BAR + [{"height": "74px"}, {"padding": "4px 9px"}, {"color": "#fff"}],
            "grid": grid_style("'left time wx' 'power date wx' 'price date wx'", "1.3fr .95fr 1.25fr", align_items="center"),
            "custom_fields": {
                "left": [{"justify-self": "start"}], "power": [{"justify-self": "start"}, {"font-size": "11.500px"}, {"white-space": "nowrap"}],
                "price": [{"justify-self": "start"}],
                "time": [{"font-size": "28px"}, {"line-height": "32px"}, {"align-self": "end"}], "date": [{"font-size": "13px"}, {"align-self": "start"}],
                "wx": [{"justify-self": "end"}],
            },
        },
    }


def pills(items, active, dots=False):
    """The row of rounded filter tabs under the header. items: (key, label, path)."""
    fields = {}
    for i, (key, label, path) in enumerate(items):
        card = button(name=label, tap_action=nav(path), styles={
            "card": [{"height": "24px"}, {"padding": "0 4px"}, {"border-radius": "12px"}, {"border": "none"},
                     {"background": "linear-gradient(#38b4ff,#0a74d1)" if key == active else "#0d2348"}],
            "name": [{"font-size": "11.500px"}, {"color": "#fff"}, {"white-space": "nowrap"}]})
        if dots and len(items) < 5:
            card["custom_fields"] = {"d": '<span style="display:block;width:7px;height:7px;border-radius:4px;background:radial-gradient(#fff7b0,#f0a800)"></span>'}
            card["styles"]["custom_fields"] = {"d": [{"position": "absolute"}, {"left": "6px"}, {"top": "8px"}]}
        fields[f"p{i}"] = {"card": card}
    first = "1.35fr " if len(items) > 4 else ""
    columns = f"{first}repeat({len(items) - 1}, minmax(0, 1fr))" if first else f"repeat({len(items)}, minmax(0, 120px))"
    return button(tap_action=NONE, custom_fields=fields, styles={
        "card": BAR + [{"padding": "0 8px"}],
        "grid": grid_style("'" + " ".join(fields) + "'", columns, column_gap="5px", justify_content="space-evenly", align_items="center")})


def room_strip(rooms, prefix):
    """The row of neighbouring rooms shown on a room page."""
    fields = {}
    for i, r in enumerate(rooms[:5]):
        fields[f"r{i}"] = {"card": pic(r["art"], name=r["name"], tap_action=nav(f"{prefix}-{r['key']}"), styles={
            "card": BARE + [{"height": "50px"}], "grid": grid_style("'i' 'n'", "1fr", grid_template_rows="34px 14px"),
            "entity_picture": [{"width": "32px"}, {"height": "32px"}],
            "name": [{"font-size": "9.500px"}, {"color": "#fff"}, {"white-space": "nowrap"}]})}
    return button(tap_action=NONE, custom_fields=fields, styles={
        "card": BAR + [{"padding": "2px 6px"}],
        "grid": grid_style("'" + " ".join(fields) + "'", f"repeat({len(fields)}, minmax(0, 76px))", justify_content="start", align_items="center")})


BOTTOM = [("bulboff", "belysning"), ("thermo", "klimat"), ("clap", "scener"), ("blind", "jalusi"), ("house", "rum")]


def bottom_template():
    fields = {}
    for art, path in BOTTOM:
        fields[path] = {"card": pic(art, show_name=False, tap_action=nav(path), styles={
            "card": BARE + [{"height": "44px"}, {"padding": "6px 0"}],
            "entity_picture": [{"width": "32px"}, {"height": "32px"}, {"opacity": ".8"}, {"filter": "saturate(.45)"}]})}
    chevron = lambda c: f'<span style="color:#44679c;font-size:20px">{c}</span>'
    fields["l"] = chevron("‹")
    fields["r"] = chevron("›")
    return {"tap_action": NONE, "custom_fields": fields, "styles": {
        "card": [{"position": "fixed"}, {"bottom": "0"}, {"left": "0"}, {"right": "0"}, {"z-index": "5"}, {"border": "none"},
                 {"border-radius": "0"}, {"border-top": "1px solid #1b3b6c"}, {"background": "#091a38"},
                 {"padding": "3px 4px calc(3px + env(safe-area-inset-bottom))"}],
        "grid": grid_style("'l " + " ".join(p for _, p in BOTTOM) + " r'", "14px repeat(5, 1fr) 14px", align_items="center")}}


def zone_buttons(active):
    """Devices / Zones switch shown above the bottom bar on the climate pages."""
    fields = {}
    for key, label, path in (("d", "Enheter", "klimat-enheter"), ("z", "Zoner", "klimat")):
        fields[key] = {"card": button(name=label, tap_action=nav(path), styles={
            "card": [{"height": "28px"}, {"border-radius": "6px"}, {"border": "1px solid #1a3a6a"},
                     {"background": "linear-gradient(#2aa4ee,#0660b4)" if key == active else "#06142c"}],
            "name": [{"font-size": "12.500px"}, {"font-weight": "700"}, {"color": "#fff"}]})}
    return button(tap_action=NONE, custom_fields=fields, styles={
        "card": [{"position": "fixed"}, {"bottom": "calc(51px + env(safe-area-inset-bottom))"}, {"left": "0"}, {"right": "0"}, {"z-index": "5"},
                 {"border": "none"}, {"border-radius": "0"}, {"background": "#091a38"}, {"padding": "6px 14px"}],
        "grid": grid_style("'d z'", "minmax(0,150px) minmax(0,150px)", justify_content="space-between")})


views = []


def view(path, title, body, parent="hem", sub=None, extra=None):
    spacer = button(tap_action=NONE, styles={"card": BARE + [{"height": "104px" if extra else "66px"}]})
    cards = [header(title, parent), sub or button(template="info"), *body, spacer, *([extra] if extra else []), button(template="bottom")]
    v = {"path": path, "title": title, "type": "panel", "theme": THEME, "cards": [{"type": "vertical-stack", "cards": cards}]}
    if path != "hem":
        v["subview"] = True
    views.append(v)


# ---------------------------------------------------------------- tiles
def tile(name, art, path=None, greyed=False, action=None, temp=None, lamps=None, badge=False, live=None, look=None, count=None):
    fields, field_styles = {}, {}
    if live:
        fields["live"] = live
        field_styles["live"] = [{"position": "absolute"}, {"top": "4px"}, {"left": "7px"}, {"font-size": "10.500px"}, {"color": "#ffd24a"}, {"font-weight": "700"}]
    if count:
        fields["count"] = ("[[[ const n = " + count + "; return n ? `<span style=\"display:block;min-width:20px;height:20px;line-height:20px;"
                           "border-radius:10px;background:radial-gradient(#ffc04a,#d06a00);border:1px solid #fff;font-size:12px;color:#fff\">${n}</span>` : ''; ]]]")
        field_styles["count"] = [{"position": "absolute"}, {"top": "-5px"}, {"right": "-4px"}]
    if temp:
        fields["t"] = f"[[[ const s = states['{temp}']; return s && !isNaN(s.state) ? Number(s.state).toFixed(1).replace('.', ',') + '°C' : ''; ]]]"
        field_styles["t"] = [{"position": "absolute"}, {"top": "4px"}, {"left": "6px"}, {"font-size": "10.500px"}, {"color": "#fff"}]
    if lamps is not None:
        fields["l"] = (f"[[[ const on = {json.dumps(lamps)}.some(e => states[e] && states[e].state === 'on');"
                       " return `<span style=\"display:block;width:7px;height:7px;border-radius:4px;background:radial-gradient("
                       "${on ? '#fff7b0,#f0a800' : '#fff,#6c7787'})\"></span>`; ]]]")
        field_styles["l"] = [{"position": "absolute"}, {"top": "7px"}, {"right": "7px"}]
    if badge:
        fields["badge"] = BADGE
        field_styles["badge"] = [{"position": "absolute"}, {"top": "-5px"}, {"right": "-4px"}]
    card = pic(art, name=name, tap_action={**(action or nav(path)), "haptic": "light"}, triggers_update="all", extra_styles=PRESS, custom_fields=fields, styles={
        "card": [{"height": "124px"}, {"padding": "9px 3px 5px"}, {"border-radius": "11px"}, {"border": "1px solid #13335f"},
                 {"background": "#081a38"}, {"box-shadow": "0 0 0 1px #0004, inset 0 0 14px #0006"}, {"overflow": "visible"}],
        "grid": grid_style("'i' 'n'", "1fr", grid_template_rows="1fr 18px"),
        "img_cell": [{"width": "100%"}, {"height": "100%"}],
        "entity_picture": [{"width": "72%"}, {"max-height": "84px"}],
        "name": [{"font-size": "12px"}, {"color": "#fff"}], "custom_fields": field_styles})
    if greyed:
        card["styles"]["entity_picture"].append({"opacity": ".28"})
        card["styles"]["name"] = [{"font-size": "12px"}, {"color": "#4f6a93"}]
    for prop, value in (look or {}).items():
        card["styles"]["entity_picture"].append({prop: value})
    return card


# ---------------------------------------------------------------- device rows
LEFT = [{"justify-self": "start"}, {"text-align": "left"}]
TITLE = LEFT + [{"font-size": "12.500px"}, {"font-weight": "700"}, {"white-space": "nowrap"}, {"overflow": "hidden"}]
SUB = LEFT + [{"font-size": "11px"}, {"color": "#7f93b3"}]
END = [{"justify-self": "end"}]


def js(entity, body):
    return f"[[[ const s = states['{entity}']; const off = !s || s.state === 'unavailable'; {body} ]]]"


def row(kind, entity, areas, columns, fields, field_styles, action=None):
    card = button(template="row", entity=entity, show_name=False, show_icon=False, triggers_update="all",
                  tap_action={**(action or {"action": "more-info"}), "haptic": "light"}, hold_action={"action": "more-info"}, extra_styles=PRESS,
                  custom_fields=fields,
                  styles={"card": ROW_BG + [{"min-height": "66px"}, {"padding": "9px 12px"}, {"color": "#fff"}, {"overflow": "hidden"}],
                          "grid": grid_style(areas, columns, column_gap="10px", align_items="center"), "custom_fields": field_styles})
    card["kind"] = kind
    return card


def title_field(entity, name):
    return js(entity, f"return `<span style=\"color:${{off ? '#6d7f9e' : '#fff'}}\">{name}</span>`;")


def consumption(entity):
    return js(entity, f"if (off) return 'Ej tillgänglig'; const dev = (hass.entities['{entity}'] || {{}}).device_id;"
                      " const p = Object.values(states).filter(x => x.attributes.device_class === 'power' && (hass.entities[x.entity_id] || {}).device_id === dev"
                      " && !isNaN(x.state)).map(x => Number(x.state)); return p.length ? 'Förbrukning: ' + String(Math.max(...p)).replace('.', ',') + ' W' : '';")


def lamp(entity, name, confirm=False, kind="lamp"):
    """On/off switch row with the little rocker on the right."""
    rocker = js(entity, f"if (off) return `{img('cross', 42)}`; const on = s.state === 'on';"
                        " return `<div style=\"display:flex;gap:7px;align-items:center\"><div style=\"display:flex;flex-direction:column;align-items:center;gap:3px;"
                        "font-size:9px;color:${on ? '#35a8ff' : '#9aa8bf'}\">${on ? 'ON' : 'OFF'}<span style=\"width:9px;height:9px;border-radius:5px;background:radial-gradient("
                        "${on ? '#9fe0ff,#0a74d1' : '#ddd,#566'})\"></span></div><div style=\"width:18px;height:36px;border-radius:3px;border:2px solid #8b95a5;"
                        "background:linear-gradient(${on ? '#fff 55%,#b9c1cc' : '#b9c1cc,#fff 45%'})\"></div></div>`;")
    action = {"action": "toggle"}
    if confirm:
        action["confirmation"] = {"text": f"Växla {name}?"}
    return row(kind, entity, "'t r' 's r'", "minmax(0,1fr) 46px", {"t": title_field(entity, name), "s": consumption(entity), "r": rocker},
               {"t": TITLE, "s": SUB, "r": END}, action)


def control_row(kind, entity, name, features, sub, right, action=None):
    """Row with a tile card's slider or buttons under the title; the tile's own heading is clipped off the top."""
    height = len(features) * 54 + 2
    control = {"type": "tile", "entity": entity, "features": features}
    card = row(kind, entity, "'t r' 'c r' 's r'", "minmax(0,1fr) 46px",
               {"t": title_field(entity, name), "c": {"card": control}, "s": sub, "r": right},
               {"t": TITLE, "s": SUB, "r": END,
                "c": [{"height": f"{height}px"}, {"overflow": "hidden"}, {"display": "flex"}, {"flex-direction": "column"},
                      {"justify-content": "flex-end"}, {"--ha-card-background": "transparent"}, {"--ha-card-border-width": "0px"},
                      {"margin": "0 -12px"}]}, action)
    card["extra_styles"] = PRESS[PRESS.index("@keyframes"):]  # no press-shrink while dragging a slider
    return card


def dimmer(entity, name):
    bulb = js(entity, f"return off ? `{img('cross', 42)}` : s.state === 'on' ? `<div style=\"filter:drop-shadow(0 0 ${{4 + (s.attributes.brightness || 255) / 25}}px #ffd83b)\">{img('bulb', 42)}</div>` : `{img('bulboff', 42)}`;")
    return control_row("lamp", entity, name, [{"type": "light-brightness"}], consumption(entity), bulb, {"action": "toggle"})


def blind(entity, name):
    status = js(entity, "if (off) return 'Ej tillgänglig'; const p = s.attributes.current_position; return (s.state === 'closed' ? 'Stängd' : 'Öppen') + (p === undefined ? '' : ' · ' + p + '%');")
    return control_row("blind", entity, name, [{"type": "cover-open-close"}, {"type": "cover-position"}], status,
                       js(entity, f"if (off) return `{img('cross', 42)}`; const p = s.attributes.current_position ?? (s.state === 'closed' ? 0 : 100); const h = Math.round(30 * (100 - p) / 100);"
                                  " return `<svg width=\"42\" height=\"42\" viewBox=\"0 0 42 42\"><rect x=\"3\" y=\"3\" width=\"36\" height=\"36\" rx=\"2\" fill=\"#eef0ec\"/><rect x=\"6\" y=\"8\" width=\"30\" height=\"28\" fill=\"#6cbcf0\"/><path d=\"M21 8v28\" stroke=\"#eef0ec\" stroke-width=\"2\"/>"
                                  "<rect x=\"6\" y=\"8\" width=\"30\" height=\"${h * 28 / 30}\" fill=\"#9aa3ad\" style=\"transition:height .6s\"/><path d=\"M6 12h30M6 16h30M6 20h30M6 24h30M6 28h30M6 32h30\" stroke=\"#5f6975\" stroke-width=\".8\" opacity=\"${p < 90 ? .6 : 0}\"/><rect x=\"4\" y=\"4\" width=\"34\" height=\"5\" fill=\"#7b848e\"/></svg>`;"))


def thermostat(entity, name):
    values = js(entity, "if (off) return 'Ej tillgänglig'; const f = v => v === undefined || v === null ? '–' : Number(v).toFixed(1).replace('.', ',') + '°C';"
                        " return `<span style=\"display:inline-block;border:1px solid #7c2638;border-radius:4px;overflow:hidden;color:#fff\">"
                        "<span style=\"display:inline-block;padding:1px 6px;background:#0f2245\">${f(s.attributes.current_temperature)}</span>"
                        "<span style=\"display:inline-block;padding:1px 6px;background:#7c1f33\">${f(s.attributes.temperature)}</span></span>`;")
    return control_row("climate", entity, name, [{"type": "target-temperature"}], values,
                       js(entity, f"if (off) return `{img('cross', 42)}`; const hot = s.attributes.hvac_action === 'heating'; return `<div style=\"animation:${{hot ? 'fibheat 1.6s ease-in-out infinite' : 'none'}}\">{img('radiator', 42)}</div>`;"))


def sensor(entity, name, art=None):
    art = art or ("drop" if "humidity" in entity else "thermo" if "temperature" in entity else "tv" if "media" in entity else "siren")
    value = js(entity, f"if (off) return `{img('cross', 42)}`; const u = s.attributes.unit_of_measurement || '';"
                       " const t = isNaN(s.state) ? ({on: 'Ja', off: 'Nej', idle: 'Vilar', playing: 'Spelar', paused: 'Pausad'}[s.state] || s.state)"
                       " : Number(s.state).toFixed(1).replace('.', ',') + u; return `<span style=\"font-size:21px;font-weight:700\">${t}</span>`;")
    return row("climate" if entity.startswith("sensor.") else "other", entity, "'i t v'", "34px minmax(0,1fr) auto",
               {"i": static_img(art, 34), "t": title_field(entity, name), "v": value}, {"i": [{"justify-self": "start"}], "t": TITLE, "v": END})


# ---------------------------------------------------------------- devices (curated from the instance, 2026-12-04)
def room(key, name, art, floor, temp, devices):
    return {"key": key, "name": name, "art": art, "floor": floor, "temp": temp, "devices": devices}


ROOMS = [
    room("kallare", "0 Källare", "bike", "0", "sensor.multisensor_air_temperature", [
        sensor("sensor.multisensor_air_temperature", "Multisensor temperatur"), sensor("sensor.multisensor_humidity", "Multisensor fukt"),
        sensor("sensor.repeater_air_temperature", "Repeater temperatur"), sensor("sensor.repeater_humidity", "Repeater fukt"),
        sensor("sensor.las_kallare_air_temperature", "Lås källare temperatur"),
        lamp("switch.td2_luftavfuktare", "Luftavfuktare", True, "other")]),
    room("garage", "0 Garage", "wheel", "0", "sensor.element_f_garage_air_temperature", [thermostat("climate.element_f_garage", "Element garage")]),
    room("hall", "0 Hall", "hat", "0", "sensor.element_f_hall_air_temperature", [
        lamp("switch.belysning", "Belysning"), lamp("switch.belysning_2", "Belysning 2"), thermostat("climate.element_f_hall", "Element hall")]),
    room("bibliotek", "1 Bibliotek", "piano", "1", None, [lamp("switch.taklampor", "Taklampor"), lamp("switch.taklampor_2", "Taklampor 2")]),
    room("rum_e", "1.1 Rum E", "bed", "1", "sensor.element_f_rum_e_air_temperature", [
        lamp("switch.taklampa", "Taklampa"), lamp("switch.taklampa_2", "Taklampa 2"),
        blind("cover.rullgardin_rum_e", "Rullgardin"), thermostat("climate.element_f_rum_e", "Element")]),
    room("rum_d", "1.2 Rum D", "flower", "1", "sensor.element_df_rum_d_air_temperature", [
        blind("cover.rullgardin_2", "Rullgardin"), thermostat("climate.element_df_rum_d", "Element"), thermostat("climate.element_rum_d_df", "Element 2")]),
    room("hallbaksida", "1 Hall baksida", "frontdoor", "1", "sensor.aerq_temphumidity_air_temperature", [
        sensor("sensor.aerq_temphumidity_air_temperature", "Temperatur"), sensor("sensor.aerq_temphumidity_humidity", "Luftfuktighet")]),
    room("kok", "2 Kök", "pot", "2", "sensor.element_f_kok_air_temperature", [dimmer("light.dimmer_tungan", "Dimmer tungan"), thermostat("climate.element_f_kok", "Element")]),
    room("matrum", "2 Matrum", "table", "2", "sensor.element_f_matrum_air_temperature", [
        thermostat("climate.element_f_matrum", "Element"), lamp("switch.mikrofon", "Fd mikrofon", True, "other")]),
    room("rum_a", "2.1 Rum A", "bed", "2", "sensor.element_df_air_temperature", [blind("cover.rullgardin", "Rullgardin"), thermostat("climate.element_df", "Element")]),
    room("rum_b", "2.2 Rum B", "bed", "2", "sensor.element_rum_b_df_air_temperature", [
        lamp("light.vaggbrytare_nexa1", "Väggbrytare Nexa"), blind("cover.rullgardin_rum_b", "Rullgardin"), thermostat("climate.element_rum_b_df", "Element")]),
    room("rum_c", "2.3 Rum C", "bed", "2", "sensor.element_air_temperature", [blind("cover.rullgardin_3", "Rullgardin"), thermostat("climate.element", "Element")]),
    room("vardagsrum", "3 Vardagsrum", "tv", "3", None, [sensor("media_player.shield_4", "Shield", "tv")]),
    room("ute", "Ute", "car", "ute", "sensor.krypgrund_limat_air_temperature", [
        lamp("switch.poolbelysning_3", "Poolbelysning 1"), lamp("switch.poolbelysning_2_2", "Poolbelysning 2"),
        sensor("sensor.krypgrund_limat_air_temperature", "Krypgrund temperatur"), sensor("sensor.krypgrund_limat_humidity", "Krypgrund fukt")]),
    room("vaggbrytare", "Väggbrytare", "power", None, None, [
        dimmer("light.vaggbrytare_dimmer_pb1", "Väggbrytare dimmer PB1"),
        lamp("switch.indoor_outdoor_wall_plug_switch", "Väggbrytare Duwi", True, "other"),
        lamp("switch.vaggbrytare_f1", "Råttfälla vind", True, "other")]),
]
FLOORS = [("0", "Plan 0"), ("1", "Plan 1"), ("2", "Plan 2"), ("3", "Plan 3"), ("ute", "Ute")]


def clean(card):
    return {k: v for k, v in card.items() if k != "kind"}


def action_bar(actions):
    """Large buttons above the room tiles. actions: (label, service, entity ids, question)."""
    cards = [button(name=label, extra_styles=PRESS,
                    tap_action={"action": "perform-action", "perform_action": service, "target": {"entity_id": entities},
                                "confirmation": {"text": question}, "haptic": "medium"},
                    styles={"card": [{"height": "36px"}, {"border-radius": "9px"}, {"border": "1px solid #2f86cf"},
                                     {"background": "linear-gradient(#1c69b2,#0a3566)"}],
                            "name": [{"font-size": "13px"}, {"font-weight": "700"}, {"color": "#fff"}]})
             for label, service, entities, question in actions]
    return wrap({"type": "grid", "columns": len(cards), "square": False, "cards": cards})


def category(prefix, title, kinds, temps=False, dots=False, extra=None, actions=None):
    """Zone overview with floor tabs, plus one page per room showing that category's devices."""
    selected = [(r, [d for d in r["devices"] if kinds is None or d["kind"] in kinds]) for r in ROOMS]
    selected = [(r, d) for r, d in selected if d]
    floors = [f for f in FLOORS if any(r["floor"] == f[0] for r, _ in selected)]
    tabs = [("all", "Alla Rum", prefix)] + [(k, label, f"{prefix}-plan-{k}") for k, label in floors]
    for key, _label, path in tabs:
        cards = [tile(r["name"], r["art"], f"{prefix}-{r['key']}", temp=r["temp"] if temps else None,
                      lamps=[d["entity"] for d in r["devices"] if d["kind"] == "lamp"] if dots else None)
                 for r, _ in selected if key in ("all", r["floor"])]
        found = [d["entity"] for r, ds in selected if key in ("all", r["floor"]) for d in ds]
        top = [action_bar(actions(found, "" if key == "all" else " på " + _label))] if actions else []
        view(path, title, [*top, stack(cards, 3)], sub=pills(tabs, key, dots), extra=extra)
    for r, found in selected:
        neighbours = [x for x, _ in selected if x["floor"] == r["floor"]]
        view(f"{prefix}-{r['key']}", r["name"], [stack([clean(d) for d in found])], parent=prefix, sub=room_strip(neighbours, prefix))


def simple(path, title, cards, sub=None, columns=1, parent="hem"):
    view(path, title, [stack([clean(c) for c in cards], columns)], parent=parent, sub=sub or pills([("all", "Alla Rum", path)], "all"))


# ---------------------------------------------------------------- views
def ids(kind):
    return json.dumps([d["entity"] for r in ROOMS for d in r["devices"] if d["kind"] == kind])


LAMPS_ON = f"{ids('lamp')}.filter(e => states[e] && states[e].state === 'on').length"
TEMPS = json.dumps([r["temp"] for r in ROOMS if r["temp"] and r["floor"] != "ute"])
LOW_BATTERY = ("Object.values(states).filter(x => x.entity_id.startsWith('sensor.') && x.attributes.device_class === 'battery' && !/pixel|ne2213|phone|iphone/.test(x.entity_id)"
               " && !isNaN(x.state) && Number(x.state) <= 25)")
WATCHED = sorted({d["entity"] for r in ROOMS for d in r["devices"]} | {"camera.enhet1_lag_klarhet", "camera.enhet2_lag_klarhet", "siren.hub_siren"})
OFFLINE = f"{json.dumps(WATCHED)}.filter(e => !states[e] || states[e].state === 'unavailable')"
DAMP = "(Number(states['sensor.krypgrund_limat_humidity']?.state) > 75 ? 1 : 0)"
PROBLEMS = f"(new Set({LOW_BATTERY}.map(x => (hass.entities[x.entity_id] || {{}}).device_id || x.entity_id)).size + {OFFLINE}.length + {DAMP})"

view("hem", "Välkommen hem", [stack([
    tile("Belysning", "bulb", "belysning", live=f"[[[ const n = {LAMPS_ON}; return n ? n + ' på' : ''; ]]]",
         look={"filter": f"[[[ return {LAMPS_ON} ? 'drop-shadow(0 0 9px #ffd83bcc)' : 'saturate(.55) brightness(.85)'; ]]]"}),
    tile("Klimat", "thermo", "klimat", live=f"[[[ const v = {TEMPS}.map(e => Number(states[e]?.state)).filter(x => !isNaN(x)); return v.length ? (v.reduce((a, b) => a + b, 0) / v.length).toFixed(1).replace('.', ',') + '°C' : ''; ]]]"),
    tile("Scener", "clap", "scener"),
    tile("Jalusistyrning", "blind", "jalusi", live=f"[[[ const n = {ids('blind')}.filter(e => states[e] && states[e].state === 'closed').length; return n ? n + ' stängda' : ''; ]]]"),
    tile("Rum", "house", "rum"), tile("Larm", "siren", "larm", greyed=True),
    tile("Kameror", "camera", "kameror"),
    tile("Plugins", "stereo", "plugins", look={"animation": "[[[ return Object.values(states).some(x => x.entity_id.startsWith('media_player.') && x.state === 'playing') ? 'fibpulse 1s ease-in-out infinite' : 'none'; ]]]"}),
    tile("Dörrar & fönster", "door", "dorrar"),
    tile("Rörelsevakter", "motion", "rorelse", greyed=True), tile("Notifications", "mail", "meddelanden", badge=True),
    tile("Hälsa", "health", "halsa", count=PROBLEMS)], 3)], parent=None)

category("belysning", "Belysning", {"lamp"}, dots=True, actions=lambda e, where: [("Släck alla", "homeassistant.turn_off", e, f"Släcka all belysning{where}?")])
category("klimat", "Klimat", {"climate"}, temps=True, extra=zone_buttons("z"))
category("jalusi", "Jalusistyrning", {"blind"}, actions=lambda e, where: [("Alla upp", "cover.open_cover", e, f"Öppna alla rullgardiner{where}?"), ("Alla ner", "cover.close_cover", e, f"Stänga alla rullgardiner{where}?")])
category("rum", "Rum", None, temps=True, dots=True)
view("klimat-enheter", "Klimat", [stack([clean(d) for r in ROOMS for d in r["devices"] if d["kind"] == "climate"])],
     sub=pills([("all", "Alla Rum", "klimat-enheter")], "all"), extra=zone_buttons("d"))

simple("scener", "Scener", [row(
    "other", entity, "'t i'", "minmax(0,1fr) 44px", {"t": title_field(entity, name), "i": static_img("clap", 44)}, {"t": TITLE, "i": END},
    {"action": "perform-action", "perform_action": "scene.turn_on", "target": {"entity_id": entity}, "confirmation": {"text": f"Starta {name}?"}})
    for entity, name in (("scene.lyssna_pa_musik", "Lyssna på musik"), ("scene.nytt_scenario", "Nytt scenario"))])
simple("larm", "Larm", [sensor(e, n, "siren") for e, n in (("siren.hub_siren", "Hubbens siren"), ("siren.enhet1_siren", "Siren enhet 1"), ("siren.enhet2_siren", "Siren enhet 2"))])

camera_tabs = [("1", "01", "kameror"), ("2", "02", "kameror-2")]
for key, label, path in camera_tabs:
    view(path, "Kameror", [wrap({"type": "picture-entity", "entity": f"camera.enhet{key}_lag_klarhet", "name": f"{label} Enhet {key}"}, "26px")],
         sub=pills(camera_tabs, key))

links = [tile(name, art, action=nav(url)) for name, art, url in (
    ("Z-Wave JS", "cube", "/a0d7b954_zwavejs2mqtt"), ("motionEye", "camera", "/a0d7b954_motioneye"),
    ("Energi", "bulb", "/energy"), ("Elpris", "bulb", "elpris"), ("Väder", "thermo", "vader"), ("Hälsa", "health", "halsa"), ("Home Assistant", "house", HA_MENUS))]
plugin_tabs = [("all", "Alla Rum", "plugins"), ("media", "Media", "plugins-media"), ("other", "Ej tilldelade", "plugins-ovrigt")]
view("plugins", "Plugins", [stack([tile("3 Vardagsrum", "tv", "plugins-media"), tile("Ej tilldelade", "question", "plugins-ovrigt"), *links], 3)],
     sub=pills(plugin_tabs, "all"))
view("plugins-media", "Plugins", [stack([{"type": "media-control", "entity": f"media_player.{e}"} for e in ("sovrum", "matrum", "bibliotek", "matsal")])],
     parent="plugins", sub=pills(plugin_tabs, "media"))
simple("plugins-ovrigt", "Plugins", [lamp(e, n, True) for e, n in (
    ("switch.td2_luftavfuktare", "Luftavfuktare"), ("switch.bergvarme_av", "Bergvärme av"), ("switch.mikrofon", "Fd mikrofon"),
    ("switch.indoor_outdoor_wall_plug_switch", "Väggbrytare Duwi"), ("switch.vaggbrytare_f1", "Råttfälla vind"))],
    parent="plugins", sub=pills(plugin_tabs, "other"))

view("dorrar", "Dörrar & fönster", [stack([tile("0 Källare", "frontdoor", "dorrar-kallare")], 3)], sub=pills([("all", "Alla Rum", "dorrar")], "all"))
simple("dorrar-kallare", "0 Källare", [
    lamp("switch.las_kallare", "Lås källare kanal 1", True), lamp("switch.las_kallare_6", "Lås källare kanal 2", True),
    sensor("binary_sensor.las_kallare_intrusion_2", "Intrång kanal 2", "frontdoor")],
    parent="dorrar", sub=room_strip([{"key": "kallare", "name": "0 Källare", "art": "frontdoor"}], "dorrar"))
simple("rorelse", "Rörelsevakter", [sensor(f"binary_sensor.enhet{n}_{k}", f"Enhet {n} {label}", "motion") for n in (1, 2)
                                    for k, label in (("rorelse", "rörelse"), ("person", "person"), ("fordon", "fordon"), ("djur", "djur"))])

note = button(template="row", triggers_update="all", tap_action=nav("/config/updates"), show_name=False, show_icon=False,
              custom_fields={"i": static_img("shield", 34), "t": "[[[ const u = " + UPDATES + ";"
                             " return u.length ? '<b>Uppdateringar</b><br>' + u.map(s => s.attributes.friendly_name).join('<br>') : '<b>Inga nya meddelanden</b>'; ]]]"},
              styles={"card": ROW_BG + [{"padding": "10px 12px"}, {"color": "#fff"}],
                      "grid": grid_style("'i t'", "34px minmax(0,1fr)", column_gap="10px", align_items="center"),
                      "custom_fields": {"t": LEFT + [{"font-size": "12.500px"}, {"white-space": "normal"}]}})
note_tabs = [("now", "Nuvarande", "meddelanden"), ("log", "Historik", "historik")]
view("meddelanden", "Notifications", [stack([note])], sub=pills(note_tabs, "now"))
view("historik", "Notifications", [wrap({"type": "logbook", "hours_to_show": 24, "target": {"entity_id": [
    "switch.belysning", "switch.taklampa", "switch.taklampor", "cover.rullgardin", "switch.las_kallare", "light.dimmer_tungan"]}})],
    sub=pills(note_tabs, "log"))
CHART = r"""[[[ const s = states['__P__']; if (!s) return 'Inget elpris'; const a = s.attributes; const now = Date.now();
const kr = v => v.toFixed(2).replace('.', ',');
const hm = t => new Date(t).toLocaleTimeString('sv-SE', {hour: '2-digit', minute: '2-digit'});
const today = (a.raw_today || []).filter(x => x.value !== null); const tomorrow = a.tomorrow_valid ? (a.raw_tomorrow || []).filter(x => x.value !== null) : [];
const all = today.concat(tomorrow); const top = Math.max(...all.map(x => x.value), 0.1); const low = Math.min(...all.map(x => x.value), 0);
const chart = (title, list) => { if (!list.length) return ''; const v = list.map(x => x.value); const mean = v.reduce((p, q) => p + q, 0) / v.length; const w = 384 / list.length;
 const bars = list.map((x, i) => { const cur = now >= Date.parse(x.start) && now < Date.parse(x.end); const c = cur ? '#ffffff' : x.value < mean * 0.85 ? '#3fcf70' : x.value > mean * 1.15 ? '#e8584a' : '#f0b53a';
  const h = Math.max(1, (x.value - low) / (top - low) * 100); return `<rect x="${i * w}" y="${104 - h}" width="${Math.max(w - 0.6, 0.8)}" height="${h}" fill="${c}" opacity="${Date.parse(x.end) < now ? 0.35 : 1}"/>`; }).join('');
 const ticks = [0, 6, 12, 18, 24].map(t => `<text x="${Math.min(Math.max(t * 16, 8), 374)}" y="117" fill="#8fa6c8" font-size="10" text-anchor="middle">${String(t).padStart(2, '0')}</text>`).join('');
 return `<div style="margin-top:14px"><b>${title}</b> <span style="color:#8fa6c8;font-size:11px">lägst ${kr(Math.min(...v))} · snitt ${kr(mean)} · högst ${kr(Math.max(...v))}</span><svg viewBox="0 0 384 120" style="width:100%;display:block;margin-top:6px">${bars}${ticks}</svg></div>`; };
const ahead = all.filter(x => Date.parse(x.end) > now); const n = ahead.length >= 96 ? 8 : Math.min(8, ahead.length); let best = null;
for (let i = 0; i + n <= ahead.length; i++) { const m = ahead.slice(i, i + n).reduce((p, q) => p + q.value, 0) / n; if (!best || m < best.m) best = {m, i}; }
const cheap = best ? `<div style="margin-top:14px;padding:8px 10px;border:1px solid #2c7d4a;border-radius:8px;background:#0e2c2a">Billigaste 2 timmarna framåt: <b>${new Date(ahead[best.i].start).getDate() === new Date().getDate() ? 'idag' : 'imorgon'} ${hm(ahead[best.i].start)}–${hm(ahead[best.i + n - 1].end)}</b><br>Snitt ${kr(best.m)} kr/kWh</div>` : '';
return `<div style="text-align:left;white-space:normal;font-size:12.500px">Just nu<br><span style="font-size:34px;font-weight:700">${kr(Number(s.state))}</span> kr/kWh${cheap}${chart('Idag', today)}${tomorrow.length ? chart('Imorgon', tomorrow) : '<div style="margin-top:14px;color:#8fa6c8">Morgondagens priser är inte publicerade än.</div>'}</div>`; ]]]""".replace("__P__", PRICE)


def panel(template):
    return button(show_name=False, show_icon=False, triggers_update="all", tap_action=NONE, custom_fields={"x": template},
                  styles={"card": ROW_BG + [{"padding": "12px"}, {"color": "#fff"}], "grid": grid_style("'x'", "minmax(0, 1fr)"),
                          "custom_fields": {"x": [{"justify-self": "stretch"}, {"min-width": "0"}]}})


def heading(text):
    return {"type": "markdown", "content": f"**{text}**"}


view("elpris", "Elpris", [stack([panel(CHART)])], sub=button(template="info"))
view("vader", "Väder", [stack([
    {"type": "weather-forecast", "entity": "weather.forecast_hem", "forecast_type": "hourly", "show_current": True},
    {"type": "weather-forecast", "entity": "weather.forecast_hem", "forecast_type": "daily", "show_current": False}])], sub=button(template="info"))

LIST = "const row = (l, r, c) => `<div style=\"display:flex;justify-content:space-between;gap:10px;padding:4px 0;border-top:1px solid #1a3a6a\"><span>${l}</span><b style=\"color:${c};white-space:nowrap\">${r}</b></div>`;" \
       " const box = (t, rows, ok) => `<div style=\"text-align:left;white-space:normal;font-size:12.500px\"><b style=\"font-size:14px\">${t}</b><div style=\"margin-top:6px\">${rows.join('') || row(ok, '✓', '#5fe08a')}</div></div>`;"
BATTERIES = f"[[[ {LIST} const seen = new Set(); const low = {LOW_BATTERY}.sort((a, b) => a.state - b.state).filter(x => {{ const d = (hass.entities[x.entity_id] || {{}}).device_id || x.entity_id; if (seen.has(d)) return false; seen.add(d); return true; }});" \
            " return box('Svaga batterier', low.map(x => row(x.attributes.friendly_name.replace(/ Battery level/i, ''), Math.round(x.state) + ' %', x.state <= 10 ? '#ff7a6b' : '#ffd24a')), 'Alla batterier över 25 %'); ]]]"
GONE = f"[[[ {LIST} return box('Enheter utan kontakt', {OFFLINE}.map(e => row(states[e]?.attributes.friendly_name || e, 'Offline', '#ff7a6b')), 'Alla enheter svarar'); ]]]"
SYSTEM = f"[[[ {LIST} const when = e => {{ const v = states[e]?.state; return v && !isNaN(Date.parse(v)) ? new Date(v).toLocaleString('sv-SE', {{dateStyle: 'short', timeStyle: 'short'}}) : 'okänt'; }};" \
         " const last = Date.parse(states['sensor.backup_senaste_lyckade_automatiska_sakerhetskopiering']?.state); const old = !(Date.now() - last < 3 * 864e5);" \
         " const h = Number(states['sensor.krypgrund_limat_humidity']?.state);" \
         f" const u = {UPDATES}.length;" \
         " return box('System', [row('Senaste säkerhetskopia', when('sensor.backup_senaste_lyckade_automatiska_sakerhetskopiering'), old ? '#ff7a6b' : '#5fe08a')," \
         " row('Uppdateringar', u, u ? '#ffd24a' : '#5fe08a'), row('Fukt i krypgrunden', isNaN(h) ? 'okänt' : Math.round(h) + ' %', h > 75 ? '#ff7a6b' : '#5fe08a')], ''); ]]]"
view("halsa", "Hälsa", [stack([panel(SYSTEM), panel(BATTERIES), panel(GONE),
                               {"type": "history-graph", "title": "Krypgrunden, 7 dagar", "hours_to_show": 168,
                                "entities": [{"entity": "sensor.krypgrund_limat_humidity", "name": "Fukt"}]},
                               {"type": "history-graph", "hours_to_show": 168, "entities": [{"entity": "sensor.krypgrund_limat_air_temperature", "name": "Temperatur"}]}])],
     sub=button(template="info"))

templates = {f"i_{n}": {"entity_picture": icon(n)} for n in ART}
templates["info"] = info_template()
templates["row"] = {"variables": {"pics": {n: icon(n) for n in ("cross", "bulb", "bulboff", "blind", "radiator", "drop", "thermo", "tv", "siren", "motion", "frontdoor", "clap", "shield")}}}
templates["bottom"] = bottom_template()
config = {"title": "Fibaro", "kiosk_mode": {"hide_header": True, "hide_sidebar": True}, "button_card_templates": templates, "views": views}

THEME_YAML = f"""{THEME}:
  primary-color: "#2196f3"
  accent-color: "#2196f3"
  primary-text-color: "#ffffff"
  secondary-text-color: "#8fa6c8"
  text-primary-color: "#ffffff"
  primary-background-color: "#0b1c3e"
  secondary-background-color: "#0b2a55"
  lovelace-background: "linear-gradient(180deg, #17386a 0%, #122e5a 35%, #0a1b3d 100%) fixed"
  card-background-color: "#0a1c3b"
  ha-card-background: "#0a1c3b"
  ha-card-border-color: "#1a3a6a"
  ha-card-border-radius: "10px"
  divider-color: "#1c4a7e"
  app-header-background-color: "#0f5da8"
  app-header-text-color: "#ffffff"
  state-light-active-color: "#2196f3"
  state-switch-active-color: "#2196f3"
  state-cover-active-color: "#2196f3"
  state-climate-heat-color: "#2196f3"
  vertical-stack-card-gap: "0px"
  grid-card-gap: "9px"
"""

paths = [v["path"] for v in views]
assert len(set(paths)) == len(paths), "duplicate view path"
(OUT / "dashboard.json").write_text(json.dumps(config, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
(OUT / "fibaro.yaml").write_text(THEME_YAML, encoding="utf-8")
print(len(views), "views,", (OUT / "dashboard.json").stat().st_size, "bytes")
