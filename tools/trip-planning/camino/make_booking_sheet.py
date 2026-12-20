"""Build the Camino de Santiago booking review sheet (xlsx).

Usage: python3 make_booking_sheet.py OUT.xlsx
Internal planning file only: not published on the website or the app.
"""
import sys
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

INK = "1F2326"
RED = "C8553D"
GREEN = "3E5C4D"
HEAD_FILL = PatternFill("solid", fgColor=GREEN)
HEAD_FONT = Font(bold=True, color="FFFFFF", name="Calibri")
LINK_FONT = Font(color="1155CC", underline="single")
WRAP = Alignment(wrap_text=True, vertical="top")

AS_OF = "2026-12-20"

README = [
    ("Camino de Santiago 5-day trip: booking review sheet", ""),
    ("As of", AS_OF),
    ("Status", "Internal planning only. Not on the website or the app."),
    ("Options", "A Sarria to Santiago (Francés) · B Tui to Santiago (Portugués, recommended) · "
                "B2 Spiritual Variant with boat · C Ferrol to Santiago (Inglés) · D Santiago to Finisterre and Muxía"),
    ("Where availability comes from",
     "There is no live calendar for the Camino, unlike the Via Alpina and Vajolet hut calendars. "
     "Lodging is private pensions, casas rurales and small hotels, each with its own availability. "
     "Check each night on Booking.com or the lodging's own site, or email for a group rate. "
     "The stage guides in the 'Lodging by night' tab list every place to stay in each town. "
     "If a Camino trip goes on the website later, we would sell fixed departure dates "
     "with rooms held in advance, and the calendar would show those dates and places left."),
    ("Tabs", "Booking links · Lodging by night · Check before booking"),
]

# (option, item, what it is for, link, book how far ahead, notes)
LINKS = [
    ("All", "Pilgrim's Reception Office: online registration (single)",
     "Guests pre-register here before collecting the Compostela in Santiago",
     "https://oficinadelperegrino.com/en/sigle-register/", "On arrival day",
     "Official Compostela rules: https://oficinadelperegrino.com/en/?p=292"),
    ("All", "Pilgrim's Reception Office: online registration (groups)",
     "Group registration if we send a group together",
     "https://oficinadelperegrino.com/en/groups-register/", "Before arrival", ""),
    ("All", "Pilgrim credential (credencial)",
     "The stamp passport guests need. American Pilgrims posts them in the US",
     "https://americanpilgrims.org", "6 to 8 weeks before",
     "Also sold at Pilgrim Office, cathedrals and many albergues on the route"),
    ("All", "Paq Mochila (Correos) luggage transfer",
     "Moves one bag a day between lodgings; covers Francés, Portugués (Tui), Inglés and Finisterre",
     "https://www.elcaminoconcorreos.com/en/rucksack-transfer", "By 8 pm the day before each stage",
     "Example: Sarria to Santiago approx. €30 per bag total. One bag, max 15 kg, max 60 km a day. Bag at reception by 8 am"),
    ("All", "Booking.com", "Checking and booking most pensions and hotels on every route",
     "https://www.booking.com", "6+ months for 2027 (Holy Year)",
     "Check each property's cancellation terms against our deposit rules"),
    ("All", "Renfe trains", "Trains within Spain (Madrid, A Coruña, Vigo, Sarria)",
     "https://www.renfe.com", "Tickets open approx. 2 to 3 months ahead", ""),
    ("All", "ETIAS (EU travel authorisation)",
     "New pre-travel authorisation for US visitors; launch delayed to 2027",
     "https://travel-europe.europa.eu/etias_en", "Before travel, once launched",
     "€20, valid 3 years. Status: https://www.afar.com/magazine/europe-delays-etias-travel-authorization-until-2027"),
    ("All", "Holy Year 2027 dates and crowd guide", "Peak and quiet periods, Holy Door",
     "https://santiagoways.com/en/xacobeo/", "Reference", "Holy Door opens 31 Dec 2026; busiest 15 to 25 July 2027"),
    ("A Sarria", "Paq Mochila: Sarria to Santiago", "Luggage transfer for Option A",
     "https://www.elcaminoconcorreos.com/en/rucksack-transfer/paqs/from-sarria-to-santiago-de-compostela",
     "By 8 pm the day before", ""),
    ("A Sarria", "Lodging list: Camino from Sarria", "Every albergue, pension and hotel by town",
     "https://www.alberguescaminosantiago.com/camino-de-santiago-desde-sarria/albergues-y-otros-alojamientos",
     "Reference", "Spanish-language site"),
    ("A Sarria", "Stage guide: Sarria to Santiago", "Stage distances and climbs",
     "https://santiagoways.com/en/stages-camino-frances-from-sarria/", "Reference", ""),
    ("B Tui", "Stage guide: Tui to Santiago in 5 stages", "Stage distances",
     "https://www.pilgrim.es/en/experiences/portuguese-way-from-tui-5-stages/", "Reference", ""),
    ("B Tui", "Lodging list: Camino Portugués stages", "Places to stay by stage",
     "https://www.alberguescaminosantiago.com/camino-portugues/guia-etapas/", "Reference", "Spanish-language site"),
    ("B2 Spiritual", "Spiritual Variant guide", "Stages, boat times and prices",
     "https://stingynomads.com/spiritual-variant-portuguese-camino/", "Reference",
     "Boat approx. €30 pp, approx. 1.5 h, leaves 7 to 8 am depending on tide"),
    ("B2 Spiritual", "La Barca del Peregrino (boat, Vilanova de Arousa)",
     "The boat leg from Vilanova to Pontecesures",
     "https://www.paxinasgalegas.es/la-barca-del-peregrino-628809em.html", "Confirm the day before",
     "No official booking site found: directory listing with phone. Regular sailings April to October only"),
    ("C Ferrol", "Paq Mochila: Ferrol to Santiago", "Luggage transfer for Option C",
     "https://www.elcaminoconcorreos.com/en/rucksack-transfer/paqs/from-ferrol-to-santiago-de-compostela",
     "By 8 pm the day before", ""),
    ("C Ferrol", "Camino Inglés information (Gronze)", "Stages and lodging by town",
     "https://www.gronze.com/camino-ingles/informacion", "Reference", "Spanish-language site"),
    ("C Ferrol", "Stage guide: Camino Inglés", "Stage distances and climbs",
     "https://santiagoways.com/en/stages-camino-ingles/", "Reference", ""),
    ("D Finisterre", "Camino de Fisterra y Muxía information (Gronze)", "Stages and lodging by town",
     "https://www.gronze.com/santiago-finisterre/informacion", "Reference", "Spanish-language site"),
    ("D Finisterre", "Stage guide: Camino Finisterre", "Stage distances",
     "https://santiagoways.com/en/camino-finisterre-stages/", "Reference", ""),
    ("D Finisterre", "Monbus timetables (Muxía and Fisterra to Santiago)", "Bus back to Santiago on day 5",
     "https://www.checkmybus.com/fisterra/santiago-de-compostela", "Day before",
     "Monbus runs the route; timetables change by season"),
]

# (option, night, town, where to look, availability source, notes)
NIGHTS = [
    ("A Sarria", "Before day 1", "Sarria", "Lodging list (A)", "Booking.com / lodging site", "Not included; guests arrive the evening before"),
    ("A Sarria", "1", "Portomarín", "Lodging list (A)", "Booking.com / lodging site", ""),
    ("A Sarria", "2", "Palas de Rei", "Lodging list (A)", "Booking.com / lodging site", ""),
    ("A Sarria", "3", "Arzúa", "Lodging list (A)", "Booking.com / lodging site", "After the longest day (29 km)"),
    ("A Sarria", "4", "O Pedrouzo", "Lodging list (A)", "Booking.com / lodging site", ""),
    ("A Sarria", "Add-on", "Santiago", "Booking.com", "Booking.com / hotel site", "Extra night after the walk; book first in 2027"),
    ("B Tui", "Before day 1", "Tui", "Lodging list (B)", "Booking.com / lodging site", "Not included"),
    ("B Tui", "1", "Redondela", "Lodging list (B)", "Booking.com / lodging site", "After 31.6 km"),
    ("B Tui", "2", "Pontevedra", "Lodging list (B)", "Booking.com / lodging site", ""),
    ("B Tui", "3", "Caldas de Reis", "Lodging list (B)", "Booking.com / lodging site", "Thermal hotels here"),
    ("B Tui", "4", "Padrón", "Lodging list (B)", "Booking.com / lodging site", ""),
    ("B Tui", "Add-on", "Santiago", "Booking.com", "Booking.com / hotel site", ""),
    ("B2 Spiritual", "Before day 1", "Redondela", "Lodging list (B)", "Booking.com / lodging site", "Not included"),
    ("B2 Spiritual", "1", "Pontevedra", "Lodging list (B)", "Booking.com / lodging site", ""),
    ("B2 Spiritual", "2", "Armenteira", "Spiritual Variant guide", "Booking.com / email", "Very few beds: book first"),
    ("B2 Spiritual", "3", "Vilanova de Arousa", "Spiritual Variant guide", "Booking.com / email", "Near the boat pier for the early sailing"),
    ("B2 Spiritual", "4", "Padrón", "Lodging list (B)", "Booking.com / lodging site", ""),
    ("B2 Spiritual", "Add-on", "Santiago", "Booking.com", "Booking.com / hotel site", ""),
    ("C Ferrol", "Before day 1", "Ferrol", "Gronze (C)", "Booking.com / lodging site", "Not included"),
    ("C Ferrol", "1", "Pontedeume", "Gronze (C)", "Booking.com / lodging site", ""),
    ("C Ferrol", "2", "Betanzos", "Gronze (C)", "Booking.com / lodging site", ""),
    ("C Ferrol", "3", "Bruma (or nearby with a shuttle)", "Gronze (C)", "Email / phone", "Almost no private rooms in Bruma; arrange a taxi to a nearby hotel and back"),
    ("C Ferrol", "4", "Sigüeiro", "Gronze (C)", "Booking.com / lodging site", ""),
    ("C Ferrol", "Add-on", "Santiago", "Booking.com", "Booking.com / hotel site", ""),
    ("D Finisterre", "Before day 1", "Santiago", "Booking.com", "Booking.com / hotel site", "Not included"),
    ("D Finisterre", "1", "Negreira", "Gronze (D)", "Booking.com / lodging site", ""),
    ("D Finisterre", "2", "Olveiroa", "Gronze (D)", "Booking.com / email", "Small village, few rooms; after 33.4 km"),
    ("D Finisterre", "3", "Cee", "Gronze (D)", "Booking.com / lodging site", ""),
    ("D Finisterre", "4", "Finisterre", "Gronze (D)", "Booking.com / lodging site", ""),
    ("D Finisterre", "Add-on", "Muxía or Santiago", "Booking.com", "Booking.com / hotel site", "Or bus straight back to Santiago on day 5"),
]

# (area, what to check, why)
CHECKS = [
    ("Demand", "2027 is a Holy Year: book lodging 6+ months ahead",
     "Record crowds expected; Holy Week, May to early September and 15 to 25 July are the peaks"),
    ("Demand", "Start with late April to early May and late September to October departures",
     "Quietest Holy Year windows, cooler walking, easier rooms"),
    ("Cancellations", "Match each lodging's cancellation terms to our $200 deposit and 45-day balance rule",
     "Non-refundable rates could leave Contour paying for a guest's cancellation"),
    ("Compostela", "Recheck the official rules before selling",
     "100 km on foot, stamps dated at the start and end of each stage; rules changed in 2025"),
    ("Compostela", "Option B2: confirm whether the boat leg counts",
     "Walking is only approx. 90 km, and the Pilgrim Office excludes other forms of travel. If it does not count, sell B2 without a Compostela promise"),
    ("Option D", "Make clear it does not earn the Compostela",
     "Guests get the Fisterrana and Muxiana instead"),
    ("Route", "Option B day 1 is 31.6 km",
     "Consider a 6-day version with a night in O Porriño for less experienced walkers"),
    ("Route", "Option C night 3: Bruma has almost no private rooms",
     "Plan a taxi shuttle to nearby lodging and back the next morning"),
    ("Route", "Option D day 2 is 33.4 km and remote",
     "Offer a taxi split if guests want shorter days"),
    ("Luggage", "Paq Mochila: one bag per person, max 15 kg, booked by 8 pm the day before",
     "Decide whether Contour books it for guests or includes instructions in the trip sheet"),
    ("Guests", "ETIAS for US visitors is expected in 2027 (€20, 3 years)",
     "Add to the welcome pack once the launch date is set; EES biometric checks can mean long airport queues"),
    ("Guests", "Spanish lodgings must record full guest details at check-in",
     "Guests need passports at every check-in; collect names and passport details when booking"),
    ("Guests", "Credential must arrive before departure",
     "Order 6 to 8 weeks ahead or have guests pick one up in the start town"),
    ("Season", "July and August can be hot inland; April and October can be wet",
     "Set the packing list and start times by month"),
    ("Business", "Check that Contour's insurance covers self-guided trips in Spain",
     "First European walking trip outside the Alps and Dolomites"),
    ("Business", "Decide: Contour books each lodging, or a local Galician ground operator does",
     "Direct booking keeps margin; an operator handles changes on the ground"),
    ("Business", "Set real prices after collecting 2027 rates",
     "The $895 pp in the options doc is a placeholder"),
]


LODGING_URLS = {
    "Lodging list (A)": "https://www.alberguescaminosantiago.com/camino-de-santiago-desde-sarria/albergues-y-otros-alojamientos",
    "Lodging list (B)": "https://www.alberguescaminosantiago.com/camino-portugues/guia-etapas/",
    "Spiritual Variant guide": "https://stingynomads.com/spiritual-variant-portuguese-camino/",
    "Gronze (C)": "https://www.gronze.com/camino-ingles/informacion",
    "Gronze (D)": "https://www.gronze.com/santiago-finisterre/informacion",
    "Booking.com": "https://www.booking.com",
}


def write_table(ws, headers, rows, widths, link_cols=()):
    ws.append(headers)
    for c in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = HEAD_FILL
        cell.font = HEAD_FONT
        cell.alignment = WRAP
    for r in rows:
        ws.append(list(r))
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = WRAP
            if cell.column in link_cols and isinstance(cell.value, str) and cell.value.startswith("http"):
                cell.hyperlink = cell.value
                cell.font = LINK_FONT
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions


def main(out):
    wb = Workbook()
    ws = wb.active
    ws.title = "Read me"
    for k, v in README:
        ws.append([k, v])
    ws["A1"].font = Font(bold=True, size=14, color=RED)
    for row in ws.iter_rows(min_row=2):
        row[0].font = Font(bold=True, color=INK)
        for cell in row:
            cell.alignment = WRAP
    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 110

    write_table(wb.create_sheet("Booking links"),
                ["Option", "Item", "What it's for", "Link", "Book how far ahead", "Notes", "Reviewed?"],
                [r + ("",) for r in LINKS], [13, 38, 45, 55, 24, 55, 11], link_cols=(4,))
    write_table(wb.create_sheet("Lodging by night"),
                ["Option", "Night", "Town", "Where to find lodging", "Availability source", "Notes", "Booked?"],
                [r[:3] + (LODGING_URLS[r[3]],) + r[4:] + ("",) for r in NIGHTS],
                [13, 12, 28, 55, 26, 55, 10], link_cols=(4,))
    write_table(wb.create_sheet("Check before booking"),
                ["Area", "What to check", "Why", "Done?"],
                [r + ("",) for r in CHECKS], [14, 55, 75, 8])
    wb.save(out)


if __name__ == "__main__":
    main(sys.argv[1])
