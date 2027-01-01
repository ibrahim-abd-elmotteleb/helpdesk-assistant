# How well we read the documents

Created by `evaluation/reading.py`. The README has the command.

We compare every file with the original text we made it from.

| Type | Files | Words | Lost or wrong | Extra | Table rows still right |
|---|---|---|---|---|---|
| Web page | 233 | 17,468 | 0 | 0 | 138 of 138 |
| Word | 48 | 4,066 | 0 | 0 | 64 of 64 |
| PDF | 80 | 18,849 | 0 | 0 | 380 of 380 |
| Scanned page | 8 | 549 | 4 | 2 | 7 of 8 |

**Every mistake:**

- WH-0604_v3: `with a` became `witha`
- WH-0608_v2: `14:00 to` became `14:00to`

**Pieces:** 497 from 369 documents. The longest has 167 words. Words lost by splitting: 0.

Weak point: our scanned pages are clean. A bad photo or handwriting gives more errors.

## Ten pieces to check

Do the steps stay together? Is each table row complete? Is anything missing?

### IT-0305_v2, piece 1 of 1 (Web page)

```text
Connect to an office printer

Number: IT-0305 | Version: 2 | Updated: 11 March 2026 | Owner: IT | For: All employees
Office printers use one shared queue, so you can collect your pages at any office printer in your building.
1. Connect the laptop to NW-STAFF or a network cable.
2. Open Software Centre, then Printers.
3. Choose NW-Print and press Install.
4. Print your document.
5. Hold your badge on any printer and choose your document.
Documents you do not collect are deleted after 24 hours.
If it does not print
- Check the printer's screen for a paper or toner message.
- Remove NW-Print and install it again.
- If your badge is not known, sign in on the printer with your email once.
Other printers
Shipping labels are printed on label printers, not NW-Print. See NT-5040. For toner, use the button Order toner on the printer's screen.
```

### NT-4102_v1, piece 1 of 1 (Web page)

```text
NT-4102: Duplicate label

Number: NT-4102 | Version: 1 | Updated: 21 August 2026 | Owner: IT | For: All employees
What you see
"This label was already scanned at another site".
Why it happens
The merchant printed the same label twice.
What to do
1. Put both parcels in the red cage.
2. Search the order and compare the contents with the description.
3. Print a new label for the second parcel under Actions, then Split order.
If it does not help
Order Support, with photos of both parcels.
Good to know
Do not send either parcel out before the check.
```

### DRV-0504_v4, piece 1 of 1 (Word)

```text
Traffic accident: what to do

Number: DRV-0504 | Version: 4 | Updated: 10 October 2026 | Owner: Drivers | For: All employees
People first, parcels last.
1. Stop, turn on the hazard lights and check yourself.
2. If anyone is hurt, call the emergency services.
Country | Ambulance | Police
Egypt | 123 | 122
Saudi Arabia | 997 | 999
UAE | 998 | 999
Jordan | 911 | 911
3. Do not move an injured person unless there is danger.
4. Call the Fleet line 1650, open day and night.
5. Take photos of the vehicles, plates, road and damage.
6. Do not admit fault, and do not agree on money.
7. Wait for the police if anyone is hurt or a driver leaves.
8. Send the accident report in FleetCare in the same shift.
Your supervisor calls you the same day. You can speak to a counsellor free of charge.
```

### MER-1104_v2, piece 1 of 1 (Word)

```text
Answers for merchants about returns

Number: MER-1104 | Version: 2 | Updated: 29 May 2026 | Owner: Merchant Services | For: All employees
What does a return cost? 60% of the delivery price in the Start group, 40% in Grow.
How long does it take? 5 to 7 working days after the customer hands it over.
Who decides about the refund? The shop.
The returned item is damaged. Look at the photos in MerchantHub. Open a claim within 5 days.
Can we have a longer return time? Yes: 14 days is normal, 30 days on request.
```

### FIN-0902_v4, piece 1 of 1 (PDF)

```text
Cash on delivery: limits and deposits

Number: FIN-0902 | Version: 4 | Updated: 01 August 2026 | Owner: Finance | For: All employees
Country | A driver may carry | Deposit before
Egypt | 15,000 EGP | 21:00
Saudi Arabia | 4,000 SAR | 22:00
UAE | 3,500 AED | 22:00
Jordan | 600 JOD | 20:00
- Count the money in front of the customer.
- Accept only local currency.
- Do not keep company cash at home. If you cannot deposit it, call 1850.
- Never lend or exchange company cash.
Holding cash overnight without permission leads to a written warning.
```

### IT-0312_v3, piece 1 of 1 (PDF)

```text
Standard equipment and replacement

Number: IT-0312 | Version: 3 | Updated: 30 April 2026 | Owner: IT | For: All employees
Job | Laptop | Phone | Other
Office staff | Standard 14 inch | No | Headset
Managers | Light 13 inch | Yes | Headset
Developers and data | Power 16 inch | No | Two screens
Customer service | Desk computer | No | Two headsets
Drivers | No | Work phone | Card reader
Warehouse | Shared computer | No | Scanner, wrist computer
Laptops are replaced every 4 years, phones every 3 years. Broken equipment is repaired or replaced at any age.
Damage by accident is paid by the company the first time. For a second time in 12 months, your manager's cost centre pays.
```

### WH-0608_v2, piece 1 of 1 (Scanned page)

```text
Shift times, breaks and handover

Number. WH-0608 | Version: 2 | Updated: 10 February 2026 | Owner: Warehouse | For. Alemployees
Shift | Time | Break
Morning | 06:00 to 14:00 | 45 minutes
Afternoon | 14:00to 22:00 | 45 minutes
Night | 22:00 to 06:00 | 60 minutes
Come 10 minutes before the start for the handover. Swapping a shift needs both people and the shift lead to agree in PeopleDesk at least 24 hours before. There must be 11 hours of rest between two shifts.
```

### WH-0604_v3, piece 1 of 1 (Scanned page)

```text
Forklift rules

Number: WH-0604 | Version: 3 | Updated: 03 March 2026 | Owner: Warehouse | For: Allemployees
- Only certified people with their own badge may drive a forklift.
- The speed limit is 8 km/h inside and 12 km/h outside.
- Wear the seat belt.
- Nobody may stand on or under the forks. -
- Park with the forks on the ground and take the key.
- Keep 3 metres away from people. Stop if they do not see you.
Certificates last 2 years. Book the renewal course 6 weeks before the end. Any crash, even witha shelf, must be reported at once, because the shelf may fall later.
```

### HB-WH_v1, piece 3 of 8 (PDF)

```text
Warehouse and safety handbook 2026

Chapter 3: Pack fragile goods, liquids and batteries
Goods | Packing | Label
Glass | 5 cm of protection on each side, double box | Fragile
Liquids | Closed bag, then box, upright | This way up
Perfume | At most 1 litre in each parcel, road only | Flammable
Lithium batteries | Inside the device or its own box, at most 2 loose batteries | Battery mark
Medicine | Cool box with indicator | Keep cold
Damaged or swollen batteries must never be shipped. Put them in the metal sand box outside and call the shift lead.
(Source: WH-0603)
```

### HB-IT_v1, piece 10 of 23 (PDF)

```text
IT and security handbook 2026

Chapter 10: Meeting room screens and video calls
1. Tap the panel on the table.
2. Choose your meeting and press Join.
3. To show your screen, press Share and type the code on the wall screen.
No sound
Press the speaker button on the panel and turn the volume up. Check that nobody in the room joined with their own laptop sound.
Room booked but empty
Rooms are released if nobody joins within 10 minutes.
The screen is black
Hold the panel's power button for 10 seconds. If it stays black, send a ticket with the room name on the door.
(Source: IT-0310)
```
