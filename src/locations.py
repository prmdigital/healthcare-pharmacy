"""Turns src/locations.json into the address blocks, cards, menus and search data used across the site.

To add or change a branch's address, phone or hours, edit locations.json and run build.py.
A branch with no street, postal code, phone or hours is "pending": its page says the details
are coming soon, search engines are asked not to list it, and it stays out of the sitemap.
"""
from html import escape
from pathlib import Path
from urllib.parse import quote_plus
import json

DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
LOCATIONS = json.loads((Path(__file__).parent / "locations.json").read_text(encoding="utf-8"))
MAIN = LOCATIONS[0]


def pending(loc):
    return not all(loc[k] for k in ("street", "postal", "phone", "hours"))


def tel(number):
    digits = "".join(c for c in number if c.isdigit())
    return "+" + digits if digits.startswith("1") else "+1" + digits


def clock(t):
    h, m = map(int, t.split(":"))
    return f"{(h + 11) % 12 + 1}:{m:02d} {'pm' if h >= 12 else 'am'}"


def hour_rows(loc):
    """[("Mon–Fri", "9:00 am – 5:00 pm"), ...] with matching neighbouring days grouped."""
    groups = []
    for day in DAYS:
        span = loc["hours"].get(day)
        text = f"{clock(span[0])} – {clock(span[1])}" if span else "Closed"
        if groups and groups[-1][2] == text:
            groups[-1][1] = day
        else:
            groups.append([day, day, text])
    short = lambda d: d[:3].title()
    return [(short(a) if a == b else f"{short(a)}–{short(b)}", t) for a, b, t in groups]


def address(loc, br="<br>"):
    return f"{escape(loc['street'])}{br}{loc['city']}, BC {loc['postal']}"


def place_query(loc):
    if loc["latitude"] and loc["longitude"]:
        return f"{loc['latitude']},{loc['longitude']}"
    return quote_plus(f"{loc['street']}, {loc['city']}, BC {loc['postal']}")


def directions(loc):
    return f"https://www.google.com/maps/dir/?api=1&amp;destination={place_query(loc)}"


def details(loc):
    soon = '<span class="soon">Coming soon</span>'
    addr = address(loc) if loc["street"] and loc["postal"] else f"{soon}<br>{loc['city']}, BC"
    out = [f"<dt>Address</dt><dd>{addr}</dd>"]
    out.append(f'<dt>Phone</dt><dd><a href="tel:{tel(loc["phone"])}">{loc["phone"]}</a></dd>' if loc["phone"]
               else f"<dt>Phone</dt><dd>{soon}</dd>")
    if loc["fax"]:
        out.append(f"<dt>Fax</dt><dd>{loc['fax']}</dd>")
    rows = "".join(f"<tr><td>{d}</td><td>{t}</td></tr>" for d, t in hour_rows(loc)) if loc["hours"] else ""
    hours = f'<table class="hours"><tbody>{rows}</tbody></table>' if rows else soon
    out.append(f"<dt>Hours</dt><dd>{hours}</dd>")
    return f'<dl class="detail-list">{"".join(out)}</dl>'


def map_embed(loc):
    if not (loc["street"] and loc["postal"]):
        return f'<div class="map map--soon"><p>The map for our {loc["city"]} pharmacy will appear here soon.</p></div>'
    return (f'<iframe class="map" title="Map of Healthcare Pharmacy, {address(loc, ", ")}" loading="lazy" '
            f'referrerpolicy="no-referrer-when-downgrade" '
            f'src="https://www.google.com/maps?q={place_query(loc)}&amp;z=16&amp;output=embed"></iframe>')


def buttons(loc):
    out = []
    if loc["phone"]:
        out.append(f'<a class="btn btn--white" href="tel:{tel(loc["phone"])}">Call {loc["phone"]}</a>')
    else:
        out.append(f'<a class="btn btn--white" href="contact.html?location={loc["slug"]}#message">Send a message</a>')
    if loc["street"] and loc["postal"]:
        out.append(f'<a class="btn btn--red" href="{directions(loc)}" target="_blank" rel="noopener">Get directions</a>')
    else:
        out.append(f'<a class="btn btn--red" href="transfer-prescription.html?location={loc["slug"]}">Transfer to us</a>')
    return f'<div class="btn-row">{"".join(out)}</div>'


def contact_link(loc):
    if loc["phone"]:
        return f'<a href="tel:{tel(loc["phone"])}">call us</a>'
    return f'<a href="contact.html?location={loc["slug"]}#message">send us a message</a>'


def cards(skip=None):
    out = []
    for loc in LOCATIONS:
        if loc is skip:
            continue
        lines = (f"<p>{address(loc)}</p>" if loc["street"] and loc["postal"]
                 else '<p><span class="soon">Full address coming soon</span></p>')
        phone = f'<p><a href="tel:{tel(loc["phone"])}">{loc["phone"]}</a></p>' if loc["phone"] else ""
        out.append(f'<li class="loc-card"><h3>{loc["city"]}</h3><p>{loc["blurb"]}</p>{lines}{phone}'
                   f'<a class="link-arrow" href="{loc["page"]}">{loc["city"]} pharmacy</a></li>')
    return f'<ul class="loc-cards">{"".join(out)}</ul>'


def select():
    opts = "".join(f'<option value="{l["slug"]}">{l["city"]}</option>' for l in LOCATIONS)
    return ('<div class="full"><label for="pharmacy-location">Which pharmacy?</label>'
            '<select id="pharmacy-location" name="pharmacy_location" required>'
            f'<option value="">Choose a location</option>{opts}</select></div>')


ICONS = {
    "pin": '<path d="M12 21s7-6.2 7-11.5a7 7 0 0 0-14 0C5 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A15 15 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m4 7 8 6 8-6"/>',
}


def footer_cards():
    """One contact card per branch. Phone and email lines appear once they are in locations.json."""
    def line(icon, text):
        return (f'<li><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
                f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[icon]}</svg><span>{text}</span></li>')
    out = []
    for l in LOCATIONS:
        lines = [line("pin", address(l, ", ").replace(f'BC {l["postal"]}', f'<span class="nowrap">BC {l["postal"]}</span>') if l["street"] and l["postal"] else "Address coming soon")]
        lines.append(line("phone", f'<a href="tel:{tel(l["phone"])}">{l["phone"]}</a>' if l["phone"] else "Phone coming soon"))
        if l["email"]:
            lines.append(line("mail", f'<a href="mailto:{escape(l["email"])}">{escape(l["email"])}</a>'))
        out.append(f'<div class="foot-card"><h3><a href="{l["page"]}">Healthcare Pharmacy - {l["city"]}</a></h3><ul>{"".join(lines)}</ul></div>')
    return "".join(out)


def fill_shared(html, page_loc=None):
    """Header and footer: show this page's branch once its details are in, otherwise the main one."""
    loc = page_loc if page_loc and not pending(page_loc) else MAIN
    # Opening times appear only on a branch's own page
    status = (f'<span data-open-status data-city="{loc["city"]}" data-hours="{escape(json.dumps(loc["hours"]), quote=True)}">'
              f'<span class="status-dot"></span>{loc["city"]} pharmacy</span>') if page_loc and page_loc is loc else ""
    menu = "".join(f'<li><a href="{l["page"]}" data-key="{l["slug"]}">{l["city"]}</a></li>' for l in LOCATIONS)
    for key, value in {
        "nav_locations": menu, "footer_cards": footer_cards(),
        "here_note": "Free prescription delivery" if page_loc in (None, MAIN) else "Walk-ins welcome",
        "here_city": loc["city"], "here_phone": loc["phone"], "here_tel": tel(loc["phone"]),
        "here_status": status, "note_class": ' class="hide-sm"' if status else "",
    }.items():
        html = html.replace("{{" + key + "}}", value)
    return html


def fill_body(html, loc=None):
    html = html.replace("{{location_select}}", select())
    if loc:
        for key, value in {
            "loc_details": details(loc), "loc_map": map_embed(loc), "loc_buttons": buttons(loc),
            "loc_contact": contact_link(loc), "loc_slug": loc["slug"],
        }.items():
            if key == "loc_contact":
                html = html.replace("<div>{{loc_contact}}", "<div>" + value.replace(">call", ">Call").replace(">send", ">Send"))
                html = html.replace(". {{loc_contact}}", ". " + value.replace(">call", ">Call").replace(">send", ">Send"))
            html = html.replace("{{" + key + "}}", value)
    return html.replace("{{location_cards}}", cards(skip=loc))


def schema(base, page, title, loc=None):
    """Search-engine data for the branch this page is about (the main branch on general pages)."""
    graph = []
    who = loc or MAIN
    if not pending(who):
        item = {
            "@type": "Pharmacy", "@id": f"{base}{who['page']}#pharmacy",
            "name": "Healthcare Pharmacy" if who is MAIN else f"Healthcare Pharmacy {who['city']}",
            "url": base + who["page"], "image": base + "assets/hero-poster.jpg", "logo": base + "assets/logo.png",
            "telephone": tel(who["phone"]), "priceRange": "$",
            "address": {"@type": "PostalAddress", "streetAddress": who["street"], "addressLocality": who["city"],
                        "addressRegion": "BC", "postalCode": who["postal"], "addressCountry": "CA"},
            "areaServed": {"@type": "City", "name": f"{who['city']}, BC"},
            "hasMap": f"https://www.google.com/maps/search/?api=1&query={place_query(who)}",
            "openingHoursSpecification": [
                {"@type": "OpeningHoursSpecification", "dayOfWeek": d.title(), "opens": s[0], "closes": s[1]}
                for d, s in who["hours"].items()],
        }
        if who["fax"]:
            item["faxNumber"] = tel(who["fax"])
        if who["latitude"] and who["longitude"]:
            item["geo"] = {"@type": "GeoCoordinates", "latitude": float(who["latitude"]), "longitude": float(who["longitude"])}
        graph.append(item)
    if loc:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": base},
            {"@type": "ListItem", "position": 2, "name": "Locations", "item": base + "contact.html"},
            {"@type": "ListItem", "position": 3, "name": loc["city"], "item": base + page}]})
    if not graph:
        return ""
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)
    return f'<script type="application/ld+json">\n{data}\n  </script>'
