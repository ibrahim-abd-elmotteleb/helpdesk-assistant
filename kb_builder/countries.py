"""The same HR topics with different rules in each country. All values are invented."""

NAMES = {"EG": "Egypt", "SA": "Saudi Arabia", "AE": "the UAE", "JO": "Jordan"}

VALUES = {
    "EG": dict(leave=21, leave_more=30, after=10, carry=7, carry_until="31 March", notice=10,
        sick_full=30, sick_part=60, part=75, certificate=2, mother=17, father=7, week=40,
        office_days="Sunday to Thursday", night=35, day=25, cap=2, probation=3, short_notice=7,
        notice_period=60, bonus="half a month's salary for each full year", insurer="Nile Care",
        share=20, dental="4,000 EGP", hospitals="line 1770", payday="27th", currency="EGP",
        housing="No housing payment.", transport="900 EGP a month", holiday=14, holiday_pay=2,
        advance=1, hajj=30),
    "SA": dict(leave=22, leave_more=30, after=5, carry=10, carry_until="30 April", notice=14,
        sick_full=30, sick_part=60, part=75, certificate=1, mother=12, father=3, week=45,
        office_days="Sunday to Thursday", night=50, day=50, cap=3, probation=3, short_notice=14,
        notice_period=60, bonus="half a month for each of the first 5 years, then one month",
        insurer="Riyada Health", share=0, dental="2,000 SAR", hospitals="line 1771",
        payday="25th", currency="SAR", housing="25% of basic salary.",
        transport="10% of basic salary", holiday=11, holiday_pay=2.5, advance=2, hajj=15),
    "AE": dict(leave=25, leave_more=30, after=5, carry=8, carry_until="31 March", notice=14,
        sick_full=15, sick_part=30, part=50, certificate=1, mother=10, father=5, week=45,
        office_days="Monday to Friday", night=50, day=25, cap=2, probation=6, short_notice=14,
        notice_period=30, bonus="21 days of salary for each of the first 5 years, then 30 days",
        insurer="Gulf Shield", share=10, dental="1,500 AED", hospitals="line 1772",
        payday="28th", currency="AED", housing="Included in the monthly salary.",
        transport="700 AED a month", holiday=13, holiday_pay=2.5, advance=1, hajj=20),
    "JO": dict(leave=16, leave_more=22, after=5, carry=5, carry_until="28 February", notice=10,
        sick_full=14, sick_part=14, part=50, certificate=2, mother=12, father=4, week=44,
        office_days="Sunday to Thursday", night=40, day=25, cap=2, probation=3, short_notice=7,
        notice_period=30, bonus="nothing extra, because social security pays the pension",
        insurer="Petra Medical", share=25, dental="250 JOD", hospitals="line 1773",
        payday="26th", currency="JOD", housing="No housing payment.",
        transport="45 JOD a month", holiday=15, holiday_pay=2, advance=1, hajj=14),
}  # fmt: skip

TOPICS = [
    (
        "Annual leave",
        """Employees in {name} receive **{leave} working days** of annual leave a year.
After {after} years at Nilway it becomes {leave_more} days. In the first year you earn it month by month.
## How to ask
1. Open PeopleDesk, then Leave, then New request.
2. Choose Annual leave and the dates.
3. Send it at least {notice} days before the first day.
Your manager answers within 5 working days. Do not book flights before the approval.
## Days you did not use
You can take {carry} days into the next year. Use them before {carry_until}, or they are lost. They are not paid out, except when you leave the company.""",
    ),
    (
        "Sick leave",
        """Tell your manager before your shift starts, by phone and not only by message.
| Days in one year | Salary |
|---|---|
| First {sick_full} days | 100% |
| Next {sick_part} days | {part}% |
| After that | Unpaid, HR contacts you |
A doctor's certificate is needed from day {certificate}. Upload it in PeopleDesk within 3 days. Your manager may see the dates, but not the illness.
If you become ill during annual leave, send the certificate to HR. The leave days can be given back.""",
    ),
    (
        "Leave for new parents",
        """**Mothers** in {name} receive {mother} weeks of paid leave. It can start up to 4 weeks before the birth.
**Fathers** receive {father} paid working days, to be used within 2 months after the birth.
1. Tell HR at least 10 weeks before the planned date.
2. Upload the birth certificate within 30 days.
3. Add the child to the medical insurance in the same 30 days.
After returning, mothers may take one paid hour a day for feeding until the child is 18 months old. Adoption of a child younger than 2 years follows the same rules.""",
    ),
    (
        "Public holidays and work on holidays",
        """Nilway in {name} has {holiday} paid public holidays a year. The dates are published in PeopleDesk every December. Religious dates can move by one day.
Drivers, hubs and customer service also work on some holidays. For work on a public holiday you receive {holiday_pay} times your normal daily pay, or one more free day if you prefer.
Volunteers are asked first. Nobody works on more than half of the holidays in one year.
Leave for Hajj: {hajj} paid days, one time, after 2 years in the company.""",
    ),
    (
        "Working hours and overtime",
        """The normal week is {week} hours. Offices work {office_days}. Hubs and stations follow the shift plan.
| Overtime | Extra pay |
|---|---|
| During the day | {day}% |
| At night, 22:00 to 06:00 | {night}% |
Overtime needs the supervisor's approval before it starts. The limit is {cap} hours a day. Managers from grade G5 do not receive overtime pay.
In Ramadan, the working day is 2 hours shorter without a change in salary.""",
    ),
    (
        "Probation period",
        """The probation period in {name} is {probation} months. Your manager talks with you in the middle and two weeks before the end.
During this time you or the company can end the contract with {short_notice} days' notice.
You can use sick leave and public holidays from the first day. Annual leave is possible after the probation period, except in special cases.
Working from home, paid courses and the second half of a recommendation bonus also start after probation.""",
    ),
    (
        "End of service and notice",
        """After probation, the notice period in {name} is {notice_period} days for both sides.
**End-of-service payment:** {bonus}.
You need at least 1 full year. The basic salary counts, without extra payments or bonus.
Unused annual leave is paid. Money you owe, for example for a course, is taken off after you agree in writing.
You receive a service letter on your last day. For the steps, see Leaving the company.""",
    ),
    (
        "Medical insurance",
        """The insurance company in {name} is **{insurer}**. Cover starts on your first day.
| Item | Rule |
|---|---|
| You pay for a doctor or medicine | {share}% |
| Dental care each year | Up to {dental} |
| Family | Husband or wife and up to 3 children |
| Find a hospital | {hospitals} |
Show your ID at the reception. You do not need a card.
In an emergency, go to the nearest hospital first and call the line within 24 hours. An injury at work is not paid by this insurance. The company pays it directly.""",
    ),
    (
        "Transport and housing payments",
        """**Transport:** {transport}. Employees with a company vehicle do not receive it.
**Housing:** {housing}
Both are paid with the monthly salary and are shown on the payslip. When you move to another site, the change starts in the next month.
If you move to another country for Nilway, you receive the rules of the new country, plus a one-time moving payment of one month's basic salary.""",
    ),
    (
        "Salary day and salary advance",
        """Salaries in {name} are paid in {currency} on the **{payday}** of each month. If the bank is closed, the money comes one working day earlier.
Changes sent after the 15th are included in the next month.
## Salary advance
1. Ask in PeopleDesk, then Pay, then Advance.
2. The limit is half of your basic salary. Number of advances allowed each year: {advance}.
3. It is paid within 3 working days and taken back in 4 equal parts.
You need 6 months at Nilway. The manager does not see the reason, only HR does.""",
    ),
]
