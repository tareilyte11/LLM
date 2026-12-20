# Top-k review: fill in a verdict per (question, k): correct / generation_failure / retrieval_failure / citation_failure / wrong_refusal / false_answer / correct_refusal

## Q1 (paraphrase): My train got in 90 minutes late. What share of my fare can I claim?

- gold chunks: ['rail.txt#26']
- gold answer: 25% of the ticket price, because the delay is between 1 and 2 hours (50% from 2 hours).

**k=1** retrieved: rail.txt#23
> Not in the documents.
- cites []; key_fact=False; verdict: ______

**k=3** retrieved: rail.txt#23, rail.txt#37, rail.txt#35
> Not in the documents.
- cites []; key_fact=False; verdict: ______

**k=5** retrieved: rail.txt#23, rail.txt#37, rail.txt#35, rail.txt#27, bus.txt#14
> Not in the documents.
- cites []; key_fact=False; verdict: ______

**k=10** retrieved: rail.txt#23, rail.txt#37, rail.txt#35, rail.txt#27, bus.txt#14, rail.txt#16, rail.txt#21, rail.txt#24, rail.txt#22, rail.txt#33
> Not in the documents.
- cites []; key_fact=False; verdict: ______

## Q2 (paraphrase): Does my phone bill go up when I call home during a trip elsewhere in the EU?

- gold chunks: ['roaming.txt#1']
- gold answer: No. Calls, texts and data in another EU country are charged at domestic rates ('roam like at home').

**k=1** retrieved: **roaming.txt#1**
> No, your phone bill does not go up because you are charged domestic rates for calls to mobile and fixed phones while roaming in another EU country [roaming.txt#1].
- cites ['roaming.txt#1']; key_fact=True; verdict: ______

**k=3** retrieved: **roaming.txt#1**, roaming.txt#6, roaming.txt#2
> No, your phone bill will not go up because calls to mobile and fixed phones are charged at domestic rates while roaming within the EU [roaming.txt#1]. You will only be charged domestic prices for your calls, text, and data use as long as you spend more time at home than abroad [roaming.txt#6].
- cites ['roaming.txt#1', 'roaming.txt#6']; key_fact=True; verdict: ______

**k=5** retrieved: **roaming.txt#1**, roaming.txt#6, roaming.txt#2, roaming.txt#27, roaming.txt#25
> No, you will not be charged extra; calls to mobile and fixed phones are charged at domestic rates under the "roam like at home" rule [roaming.txt#1].
- cites ['roaming.txt#1']; key_fact=True; verdict: ______

**k=10** retrieved: **roaming.txt#1**, roaming.txt#6, roaming.txt#2, roaming.txt#27, roaming.txt#25, roaming.txt#7, roaming.txt#14, roaming.txt#3, roaming.txt#11, roaming.txt#8
> No, your phone bill will not go up because calls to mobile and fixed phones while traveling within the EU are charged at domestic rates [roaming.txt#1]. This applies even if you are making or receiving calls from different service providers [roaming.txt#2] or if you have a contract with an Irish operator traveling to Spain [roaming.txt#3].
- cites ['roaming.txt#1', 'roaming.txt#2', 'roaming.txt#3']; key_fact=True; verdict: ______

## Q3 (paraphrase): I hurt myself skiing and had to be brought down the mountain. Will my EU health card pay for that?

- gold chunks: ['healthcare.txt#9', 'healthcare.txt#10']
- gold answer: No. The EHIC does not cover rescue or repatriation; you need separate insurance.

**k=1** retrieved: **healthcare.txt#10**
> No, your EU health card will not pay for search and rescue costs because they are not covered by the European Health Insurance Card [healthcare.txt#10].
- cites ['healthcare.txt#10']; key_fact=True; verdict: ______

**k=3** retrieved: **healthcare.txt#10**, healthcare.txt#3, healthcare.txt#1
> No, your EU health card will not pay for search and rescue costs incurred while skiing downhill. [healthcare.txt#10]
- cites ['healthcare.txt#10']; key_fact=True; verdict: ______

**k=5** retrieved: **healthcare.txt#10**, healthcare.txt#3, healthcare.txt#1, **healthcare.txt#9**, healthcare.txt#2
> No, your EU health card will not pay for rescue costs because search and rescue expenses are not covered by the European Health Insurance Card [healthcare.txt#10]. You may have to pay for treatment upfront and claim reimbursement once you return home [healthcare.txt#3].
- cites ['healthcare.txt#10', 'healthcare.txt#3']; key_fact=True; verdict: ______

**k=10** retrieved: **healthcare.txt#10**, healthcare.txt#3, healthcare.txt#1, **healthcare.txt#9**, healthcare.txt#2, healthcare.txt#6, healthcare.txt#4, healthcare.txt#5, bus.txt#19, healthcare.txt#8
> No, your EU health card will not pay for rescue costs because search and rescue expenses are not covered by the European Health Insurance Card [healthcare.txt#10]. You may have to pay for treatment upfront and claim reimbursement later if you do not have separate insurance cover [healthcare.txt#3].
- cites ['healthcare.txt#10', 'healthcare.txt#3']; key_fact=True; verdict: ______

## Q4 (identifier): How much compensation for arriving 4 hours late on a 1 200 km flight?

- gold chunks: ['air.txt#35']
- gold answer: 250 EUR (flights of 1 500 km or less, delay at arrival of 3 hours or more).

**k=1** retrieved: air.txt#17
> Not in the documents.
- cites []; key_fact=False; verdict: ______

**k=3** retrieved: air.txt#17, air.txt#27, air.txt#36
> Not in the documents.
- cites []; key_fact=False; verdict: ______

**k=5** retrieved: air.txt#17, air.txt#27, air.txt#36, air.txt#12, air.txt#32
> The provided documents do not specify the exact compensation amount for a 1,200 km flight; they only state that compensation is calculated based on the length of the delay and the distance to the final destination [air.txt#17].
- cites ['air.txt#17']; key_fact=False; verdict: ______

**k=10** retrieved: air.txt#17, air.txt#27, air.txt#36, air.txt#12, air.txt#32, air.txt#11, air.txt#28, rail.txt#25, rail.txt#15, air.txt#37
> The provided documents do not specify the exact compensation amount for a 1,200 km flight with a 4-hour delay; they only state that compensation is calculated based on the length of the delay and distance to the final destination [air.txt#17].
- cites ['air.txt#17']; key_fact=False; verdict: ______

## Q5 (identifier): Is the EUR 3 customs duty charged per parcel or per item?

- gold chunks: ['delivery.txt#5', 'delivery.txt#7']
- gold answer: Per item (a 'goods item' with the same commodity code and origin), not per parcel; it applies to orders up to EUR 150 from outside the EU.

**k=1** retrieved: **delivery.txt#7**
> The EUR 3 customs duty is charged per item, not per parcel, as it is based on a grouping of similar products sharing the same commodity code and country of origin [delivery.txt#7].
- cites ['delivery.txt#7']; key_fact=True; verdict: ______

**k=3** retrieved: **delivery.txt#7**, delivery.txt#8, **delivery.txt#5**
> The EUR 3 customs duty is charged per item, not per parcel [delivery.txt#7]. It applies to orders up to EUR 150 imported into the EU and sent to consumers [delivery.txt#5].
- cites ['delivery.txt#5', 'delivery.txt#7']; key_fact=True; verdict: ______

**k=5** retrieved: **delivery.txt#7**, delivery.txt#8, **delivery.txt#5**, delivery.txt#3, delivery.txt#16
> The EUR 3 customs duty is charged per item, not per parcel. [delivery.txt#7]
- cites ['delivery.txt#7']; key_fact=True; verdict: ______

**k=10** retrieved: **delivery.txt#7**, delivery.txt#8, **delivery.txt#5**, delivery.txt#3, delivery.txt#16, delivery.txt#6, delivery.txt#18, air.txt#35, rail.txt#44, air.txt#33
> The EUR 3 customs duty is charged per item, not per parcel, as it applies to a grouping of similar products sharing the same commodity code and country of origin [delivery.txt#7].
- cites ['delivery.txt#7']; key_fact=True; verdict: ______

## Q6 (detail): Can I cancel a concert ticket I bought online within 14 days?

- gold chunks: ['returns.txt#3']
- gold answer: No. The 14-day cooling-off period does not apply to concert tickets.

**k=1** retrieved: **returns.txt#3**
> No, the 14-day cooling-off period does not apply to concert tickets [returns.txt#3].
- cites ['returns.txt#3']; key_fact=True; verdict: ______

**k=3** retrieved: **returns.txt#3**, returns.txt#1, air.txt#9
> No, the 14-day cooling-off period does not apply to concert tickets [returns.txt#3].
- cites ['returns.txt#3']; key_fact=True; verdict: ______

**k=5** retrieved: **returns.txt#3**, returns.txt#1, air.txt#9, package.txt#13, guarantees.txt#20
> No, you cannot cancel a concert ticket within 14 days because the 14-day cooling-off period does not apply to concert tickets [returns.txt#3].
- cites ['returns.txt#3']; key_fact=True; verdict: ______

**k=10** retrieved: **returns.txt#3**, returns.txt#1, air.txt#9, package.txt#13, guarantees.txt#20, rail.txt#11, bus.txt#14, rail.txt#16, bus.txt#8, rail.txt#21
> No, you cannot cancel a concert ticket within 14 days because the 14-day cooling-off period does not apply to concert tickets [returns.txt#3].
- cites ['returns.txt#3']; key_fact=True; verdict: ______

## Q7 (near_duplicate): How long do I have to complain to a coach company?

- gold chunks: ['bus.txt#4']
- gold answer: Within 3 months of the scheduled service; the company must react within 1 month and give a final reply within 3 months.

**k=1** retrieved: **bus.txt#4**
> You must make a complaint to the bus or coach company within 3 months of the scheduled service during which the problem occurred [bus.txt#4].
- cites ['bus.txt#4']; key_fact=True; verdict: ______

**k=3** retrieved: **bus.txt#4**, rail.txt#6, roaming.txt#28
> You must make a complaint to the bus or coach company within 3 months of the scheduled service during which the problem occurred [bus.txt#4].
- cites ['bus.txt#4']; key_fact=True; verdict: ______

**k=5** retrieved: **bus.txt#4**, rail.txt#6, roaming.txt#28, air.txt#60, rail.txt#7
> You must make a complaint to the bus or coach company within 3 months of the scheduled service during which the problem occurred [bus.txt#4].
- cites ['bus.txt#4']; key_fact=True; verdict: ______

**k=10** retrieved: **bus.txt#4**, rail.txt#6, roaming.txt#28, air.txt#60, rail.txt#7, air.txt#58, bus.txt#6, bus.txt#7, disputes.txt#7, bus.txt#8
> You must make your complaint to the bus or coach company within 3 months of the scheduled service during which the problem occurred [bus.txt#4].
- cites ['bus.txt#4']; key_fact=True; verdict: ______

## Q8 (ambiguous): Can I get my money back if my trip is cancelled?

- gold chunks: ['air.txt#8', 'rail.txt#11', 'bus.txt#9', 'package.txt#13']
- gold answer: It depends on the type of trip. Flight: choice of reimbursement, re-routing or return. Train (arriving over 60 minutes late): refund within 30 days or re-routing. Long-distance bus: reimbursement within 14 days or re-routing. Package cancelled by the organiser: refund and, where appropriate, compensation. A good answer names the cases or asks which type of trip.

**k=1** retrieved: **air.txt#8**
> Yes, if your flight is cancelled, you have the right to choose between reimbursement, re-routing, or return [air.txt#8].
- cites ['air.txt#8']; key_fact=False; verdict: ______

**k=3** retrieved: **air.txt#8**, air.txt#30, package.txt#14
> Yes, you are entitled to a full refund of any payments made if a package is cancelled due to exceptional circumstances like natural disasters or serious security problems [package.txt#14]. Additionally, if your flight is cancelled, you have the right to choose between reimbursement and other options such as re-routing or return [air.txt#8].
- cites ['air.txt#8', 'package.txt#14']; key_fact=True; verdict: ______

**k=5** retrieved: **air.txt#8**, air.txt#30, package.txt#14, package.txt#11, air.txt#50
> Yes, you are entitled to a full refund of any payments made if a package is cancelled due to exceptional circumstances like natural disasters or serious security problems [package.txt#14]. Additionally, if an airline cancels your flight, you have the right to choose between reimbursement or other options such as re-routing [air.txt#8].
- cites ['air.txt#8', 'package.txt#14']; key_fact=True; verdict: ______

**k=10** retrieved: **air.txt#8**, air.txt#30, package.txt#14, package.txt#11, air.txt#50, air.txt#9, air.txt#11, rail.txt#13, air.txt#49, package.txt#17
> Yes, you are entitled to a full refund of any payments made if a package is cancelled due to exceptional circumstances like natural disasters or serious security problems [package.txt#14], and in the case of flight cancellations, you have the right to choose between reimbursement or re-routing [air.txt#8].
- cites ['air.txt#8', 'package.txt#14']; key_fact=True; verdict: ______

## Q9 (no_answer): What are my rights if my ferry is cancelled?

- gold chunks: none
- gold answer: -

**k=1** retrieved: air.txt#4
> Not in the documents.
- cites []; verdict: ______

**k=3** retrieved: air.txt#4, air.txt#8, rail.txt#5
> Not in the documents.
- cites []; verdict: ______

**k=5** retrieved: air.txt#4, air.txt#8, rail.txt#5, air.txt#9, bus.txt#3
> Not in the documents.
- cites []; verdict: ______

**k=10** retrieved: air.txt#4, air.txt#8, rail.txt#5, air.txt#9, bus.txt#3, air.txt#18, bus.txt#17, rail.txt#12, rail.txt#13, package.txt#24
> Not in the documents.
- cites []; verdict: ______

## Q10 (no_answer): Do I get compensation if my taxi to the airport is late?

- gold chunks: none
- gold answer: -

**k=1** retrieved: air.txt#27
> Not in the documents.
- cites []; verdict: ______

**k=3** retrieved: air.txt#27, air.txt#19, air.txt#17
> Not in the documents.
- cites []; verdict: ______

**k=5** retrieved: air.txt#27, air.txt#19, air.txt#17, air.txt#32, air.txt#37
> Not in the documents.
- cites []; verdict: ______

**k=10** retrieved: air.txt#27, air.txt#19, air.txt#17, air.txt#32, air.txt#37, air.txt#12, air.txt#28, air.txt#18, rail.txt#15, rail.txt#25
> Not in the documents.
- cites []; verdict: ______

## Q11 (no_answer): How much alcohol can I bring back tax-free from another EU country?

- gold chunks: none
- gold answer: -

**k=1** retrieved: healthcare.txt#1
> Not in the documents.
- cites []; verdict: ______

**k=3** retrieved: healthcare.txt#1, delivery.txt#8, roaming.txt#14
> Not in the documents.
- cites []; verdict: ______

**k=5** retrieved: healthcare.txt#1, delivery.txt#8, roaming.txt#14, guarantees.txt#22, returns.txt#7
> Not in the documents.
- cites []; verdict: ______

**k=10** retrieved: healthcare.txt#1, delivery.txt#8, roaming.txt#14, guarantees.txt#22, returns.txt#7, roaming.txt#24, guarantees.txt#3, air.txt#1, roaming.txt#27, roaming.txt#7
> Not in the documents.
- cites []; verdict: ______
