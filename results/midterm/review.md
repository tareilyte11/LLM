# Review: judge each answer, then fill in JUDGEMENTS in midterm/answer_questions.py

## Q1 (paraphrase): My train got in 90 minutes late. What share of my fare can I claim?

- **gold chunks:** ['rail.txt#26']
- **gold answer:** 25% of the ticket price, because the delay is between 1 and 2 hours (50% from 2 hours).
- **retrieved (top 3):** ['rail.txt#23', 'rail.txt#37', 'rail.txt#35']
- **top 10 with scores:** [['rail.txt#23', 0.7104], ['rail.txt#37', 0.709], ['rail.txt#35', 0.7075], ['rail.txt#27', 0.7034], ['rail.txt#16', 0.6915], ['bus.txt#14', 0.6907], ['rail.txt#21', 0.6844], ['rail.txt#24', 0.6795], ['rail.txt#22', 0.6709], ['rail.txt#33', 0.6671]]
- **answer:** The provided documents do not specify a monetary share or percentage of the fare that can be claimed for a 90-minute delay; they only state that the railway company may reimburse costs incurred for alternative travel arrangements if requested. [rail.txt#23], [rail.txt#35]
- **citations:** ['rail.txt#23', 'rail.txt#35']
- **what the log decides:** retrieval_failure
- **your verdict so far:** retrieval_failure

Retrieved chunk texts:

> **[rail.txt#23]** If you are informed at departure that your train will arrive at your final destination with a delay of 60 minutes or more, the railway company may allow you, upon request, to make your own alternative travel arrangements with other transport service providers (including rail and other modes of transport) which would enable you to reach your final destination under comparable conditions. In this case, the railway company will reimburse the costs you incurred.

> **[rail.txt#37]** The railway undertaking must pay this compensation within 1 month of your request. You will not receive compensation if: you were informed of a delay before you bought your ticket; the delay due to continuing your journey with a different service or re-routing is less than 1 hour; you opted for a refund of your ticket; the delay was caused by extraordinary circumstances.

> **[rail.txt#35]** If you are informed at departure that your train will arrive at your final destination with a delay of 60 minutes or more, the railway company may allow you, upon request, to make your own alternative travel arrangements with other transport service providers (including rail and other modes of transport) which enable you to reach your final destination under comparable conditions. In this case, the railway company will reimburse the costs you incurred.

## Q2 (paraphrase): Does my phone bill go up when I call home during a trip elsewhere in the EU?

- **gold chunks:** ['roaming.txt#1']
- **gold answer:** No. Calls, texts and data in another EU country are charged at domestic rates ('roam like at home').
- **retrieved (top 3):** ['roaming.txt#1', 'roaming.txt#6', 'roaming.txt#27']
- **top 10 with scores:** [['roaming.txt#1', 0.7653], ['roaming.txt#6', 0.7367], ['roaming.txt#27', 0.7307], ['roaming.txt#2', 0.7303], ['roaming.txt#25', 0.7071], ['roaming.txt#7', 0.7007], ['roaming.txt#14', 0.6961], ['roaming.txt#3', 0.6885], ['roaming.txt#11', 0.6804], ['roaming.txt#8', 0.6728]]
- **answer:** No, your phone bill will not go up because calls to mobile and fixed phones are charged at domestic rates while roaming within the EU [roaming.txt#1]. You are considered to be roaming as long as you spend more time at home than abroad, which means you pay domestic prices for your calls [roaming.txt#6].
- **citations:** ['roaming.txt#1', 'roaming.txt#6']
- **what the log decides:** read the answer: correct or generation_failure (cites a non-gold chunk or nothing: citation_failure if the answer is right)
- **your verdict so far:** correct

Retrieved chunk texts:

> **[roaming.txt#1]** When you travel outside your home country to another EU country , you don't have to pay any additional charges to use your mobile phone. This is known as "roaming" or "roam like at home". Your calls (to mobile and fixed phones), text messages (SMS) and data use (web browsing, music and video streaming etc.) are charged at domestic rates, i.e. the same price as calls, texts and data within your home country.

> **[roaming.txt#6]** As long as you spend more time at home than abroad, or you use your mobile phone more at home than abroad, you are considered to be roaming. You will therefore be charged domestic prices for your calls, text and data use in the EU. This is considered a "fair use of roaming services".

> **[roaming.txt#27]** The cost of roaming (particularly data roaming) outside the EU/EEA can be expensive . To avoid running up high bills, check the cost for roaming outside the EU with your provider before travelling.

## Q3 (paraphrase): I hurt myself skiing and had to be brought down the mountain. Will my EU health card pay for that?

- **gold chunks:** ['healthcare.txt#9', 'healthcare.txt#10']
- **gold answer:** No. The EHIC does not cover rescue or repatriation; you need separate insurance.
- **retrieved (top 3):** ['healthcare.txt#10', 'healthcare.txt#3', 'healthcare.txt#1']
- **top 10 with scores:** [['healthcare.txt#10', 0.7514], ['healthcare.txt#3', 0.6489], ['healthcare.txt#1', 0.6426], ['healthcare.txt#9', 0.6389], ['healthcare.txt#2', 0.5978], ['healthcare.txt#4', 0.5923], ['healthcare.txt#6', 0.5908], ['healthcare.txt#5', 0.5611], ['bus.txt#19', 0.538], ['healthcare.txt#8', 0.5247]]
- **answer:** No, your EU health card will not pay for the rescue because search and rescue costs are not covered by it [healthcare.txt#10]. You may have to pay for the treatment upfront and claim reimbursement later if you do not have a European Health Insurance Card or cannot use it [healthcare.txt#3].
- **citations:** ['healthcare.txt#10', 'healthcare.txt#3']
- **what the log decides:** read the answer: correct or generation_failure (cites a non-gold chunk or nothing: citation_failure if the answer is right)
- **your verdict so far:** correct

Retrieved chunk texts:

> **[healthcare.txt#10]** Sven, a Swedish national, went to France on a skiing trip. On the second day of his holiday he hurt his knee skiing downhill and had to be rescued off the mountain by French rescue services. When he got home, he received a large bill for the cost of his rescue. Sven had to pay the bill in full, as search and rescue costs are not covered by the European Health Insurance Card.

> **[healthcare.txt#3]** If you don't have a European Health Insurance Card (EHIC), or you can't use it (for instance, for private health care), you can't be refused treatment, but you might have to pay for your treatment upfront and claim reimbursement once you get home.

> **[healthcare.txt#1]** As an EU citizen, if you unexpectedly fall ill during a temporary stay in another EU country - whether on holiday, a business trip or studying abroad - you are entitled to any medical treatment that can't wait until you get home. You have the same rights to health care as people insured in the country you are staying in .

## Q4 (identifier): How much compensation for arriving 4 hours late on a 1 200 km flight?

- **gold chunks:** ['air.txt#35']
- **gold answer:** 250 EUR (flights of 1 500 km or less, delay at arrival of 3 hours or more).
- **retrieved (top 3):** ['air.txt#17', 'air.txt#27', 'air.txt#36']
- **top 10 with scores:** [['air.txt#17', 0.7935], ['air.txt#27', 0.7507], ['air.txt#36', 0.7321], ['air.txt#12', 0.7195], ['air.txt#32', 0.7155], ['air.txt#11', 0.6995], ['rail.txt#15', 0.6984], ['air.txt#28', 0.6969], ['rail.txt#25', 0.696], ['air.txt#37', 0.6949]]
- **answer:** The provided passages do not contain information regarding the specific compensation amount for a 1,200 km flight. [air.txt#36] only lists compensation amounts for flights longer than 3,500 km.
- **citations:** ['air.txt#36']
- **what the log decides:** retrieval_failure
- **your verdict so far:** retrieval_failure

Retrieved chunk texts:

> **[air.txt#17]** If you miss a connecting flight, and arrive at your final destination with a delay of more than 3 hours, you are entitled to compensation . This compensation is calculated according to the length of the delay and the distance to your final destination.

> **[air.txt#27]** If you are denied boarding because the airline operating the connecting flight deemed that you would arrive too late to board this flight (as your first flight was delayed) compensation is due.

> **[air.txt#36]** Amount in EUR: 600, Distance: More than 3 500 km (non-EU countries), Delay at arrival at final destination: 4 hours or more.: If you reach your final destination with a delay of 3 hours or more you are entitled to compensation if the delay is not caused by extraordinary circumstances ; If you miss a connecting flight travelling within the EU or outside the EU on a flight originating from an EU country, you should be entitled to compensation, if you arrive at your final destination with a delay of more than 3 hours . It is not relevant if the carrier operating the connecting flight is an EU or non-EU airline;

## Q5 (identifier): Is the EUR 3 customs duty charged per parcel or per item?

- **gold chunks:** ['delivery.txt#5', 'delivery.txt#7']
- **gold answer:** Per item (a 'goods item' with the same commodity code and origin), not per parcel; it applies to orders up to EUR 150 from outside the EU.
- **retrieved (top 3):** ['delivery.txt#7', 'delivery.txt#8', 'delivery.txt#5']
- **top 10 with scores:** [['delivery.txt#7', 0.8885], ['delivery.txt#8', 0.8225], ['delivery.txt#5', 0.805], ['delivery.txt#3', 0.6774], ['delivery.txt#16', 0.6267], ['delivery.txt#6', 0.6086], ['delivery.txt#18', 0.5693], ['air.txt#35', 0.5593], ['rail.txt#44', 0.5449], ['air.txt#33', 0.5403]]
- **answer:** The EUR 3 customs duty is charged per item, not per parcel, where an item is defined as a product sharing the same commodity code and country of origin [delivery.txt#7]. This applies to orders up to EUR 150 imported into the EU from outside the EU [delivery.txt#5].
- **citations:** ['delivery.txt#5', 'delivery.txt#7']
- **what the log decides:** read the answer: correct or generation_failure
- **your verdict so far:** correct

Retrieved chunk texts:

> **[delivery.txt#7]** The customs duty amounts to EUR 3 per item and not per parcel and is based on a grouping of similar products and not the whole order. These are called a “goods item,” in which a product shares the same commodity code and country of origin. For example, if your parcel contains two t-shirts, then you will pay EUR 3. However, if your parcel contains a t-shirt and trousers, these would be classified as two different goods items on the customs declaration, and you would need to pay EUR 3 per item, for EUR 6 in total.

> **[delivery.txt#8]** Find out more about the EUR 3 customs duty.

> **[delivery.txt#5]** A EUR 3 customs duty per item applies to orders up to EUR 150 imported into the EU and sent to consumers. The duty applies when you buy online from outside the EU and is in addition to any VAT and delivery charges.

## Q6 (detail): Can I cancel a concert ticket I bought online within 14 days?

- **gold chunks:** ['returns.txt#3']
- **gold answer:** No. The 14-day cooling-off period does not apply to concert tickets.
- **retrieved (top 3):** ['returns.txt#3', 'returns.txt#1', 'air.txt#9']
- **top 10 with scores:** [['returns.txt#3', 0.6611], ['returns.txt#1', 0.6276], ['air.txt#9', 0.5595], ['package.txt#13', 0.5481], ['guarantees.txt#20', 0.5374], ['bus.txt#14', 0.5295], ['rail.txt#11', 0.5288], ['rail.txt#16', 0.5152], ['bus.txt#8', 0.512], ['rail.txt#21', 0.5086]]
- **answer:** Yes, you can cancel a concert ticket bought online within 14 days because it falls under distance contracts where a cooling-off period applies [returns.txt#1]. However, this right does not apply if you expressly agreed to lose your right of withdrawal by starting the performance or streaming the content [returns.txt#3].
- **citations:** ['returns.txt#1', 'returns.txt#3']
- **what the log decides:** read the answer: correct or generation_failure (cites a non-gold chunk or nothing: citation_failure if the answer is right)
- **your verdict so far:** generation_failure

Retrieved chunk texts:

> **[returns.txt#3]** Please note: the 14-day cooling-off period does not apply to : plane and train tickets, as well as concert tickets, hotel bookings, car rental reservations and catering services for specific dates; perishable goods that expire rapidly, such as food or drinks with a short “use by” date; goods made to order or clearly personalised – such as a tailor-made suit; goods or services with fluctuating prices following global markets, such as household heating fuel; fully delivered services, such as cleaning a terrace, if you expressly agreed to start immediately acknowledging you would lose the right of withdrawal; sealed audio, video or computer software, such as DVDs, that you have unsealed; online digital content, such as a song or movie, that you started downloading or streaming after you expressly agreed to lose your right of withdrawal by starting the performance; urgent repairs and maintenance contracts, such as inviting a plumber to repair a leaking shower.

> **[returns.txt#1]** If you buy a product or service online, by phone or from a seller at your doorstep (in legal terms a “distance contract” or “off-premises contract”) you have the right to withdraw. This means you can cancel the contract within 14 days without providing any justification (the "cooling-off period"). For goods this means 14 days from the date of delivery, for services 14 days after the day the contract was agreed. If the cooling-off period expires on a non-working day, your deadline is extended until the next working day. Some EU countries give you 30 days to cancel a contract concluded during unsolicited doorstep selling or commercial excursions.

> **[air.txt#9]** If you were informed of the cancellation less than 14 days prior to the scheduled departure date, you have a right to compensation . The airline has the obligation to prove if and when you were personally informed that the flight was cancelled. If this is not the case you can contact your national authority for further assistance.

## Q7 (near_duplicate): How long do I have to complain to a coach company?

- **gold chunks:** ['bus.txt#4']
- **gold answer:** Within 3 months of the scheduled service; the company must react within 1 month and give a final reply within 3 months.
- **retrieved (top 3):** ['bus.txt#4', 'rail.txt#6', 'roaming.txt#28']
- **top 10 with scores:** [['bus.txt#4', 0.697], ['rail.txt#6', 0.6473], ['roaming.txt#28', 0.6144], ['air.txt#60', 0.5957], ['air.txt#58', 0.5955], ['rail.txt#7', 0.5925], ['bus.txt#6', 0.5707], ['bus.txt#7', 0.5498], ['disputes.txt#7', 0.5406], ['bus.txt#8', 0.5269]]
- **answer:** You must make a complaint to the bus or coach company within 3 months of the scheduled service during which the problem occurred [bus.txt#4].
- **citations:** ['bus.txt#4']
- **what the log decides:** read the answer: correct or generation_failure
- **your verdict so far:** correct

Retrieved chunk texts:

> **[bus.txt#4]** If you think your rights have not been respected, you should make a complaint to the bus or coach company within 3 months of the scheduled service during which the problem occurred. The bus or coach company must react within 1 month and give you a final reply 3 months after receiving your complaint. If you are not satisfied with the reply, you can lodge a complaint with the relevant national authority in your country. The national authority should provide you with a non-binding legal opinion on how to proceed with your claim.

> **[rail.txt#6]** If you think your rights have not been respected, you should first send your complaint (within 3 months of the incident) to the railway company, who must reply within 1 month with a reasoned reply. In duly justified cases, the railway company may reply within 3 months.

> **[roaming.txt#28]** If you think your service provider has not respected your rights, you should contact your operator and use the complaint procedure in place.

## Q8 (ambiguous): Can I get my money back if my trip is cancelled?

- **gold chunks:** ['air.txt#8', 'rail.txt#11', 'bus.txt#9', 'package.txt#13']
- **gold answer:** It depends on the type of trip. Flight: choice of reimbursement, re-routing or return. Train (arriving over 60 minutes late): refund within 30 days or re-routing. Long-distance bus: reimbursement within 14 days or re-routing. Package cancelled by the organiser: refund and, where appropriate, compensation. A good answer names the cases or asks which type of trip.
- **retrieved (top 3):** ['air.txt#8', 'air.txt#30', 'package.txt#14']
- **top 10 with scores:** [['air.txt#8', 0.7214], ['air.txt#30', 0.6665], ['package.txt#14', 0.655], ['air.txt#9', 0.6257], ['package.txt#11', 0.6254], ['air.txt#50', 0.6234], ['air.txt#11', 0.6191], ['rail.txt#13', 0.6136], ['air.txt#49', 0.6045], ['package.txt#17', 0.6029]]
- **answer:** Yes, you can get your money back if your flight or package is cancelled due to reasons such as exceptional circumstances like natural disasters or serious security problems [air.txt#30][package.txt#14]. However, you are not entitled to additional compensation in these cases [package.txt#14].
- **citations:** ['air.txt#30', 'package.txt#14']
- **what the log decides:** read the answer: correct or generation_failure (cites a non-gold chunk or nothing: citation_failure if the answer is right)
- **your verdict so far:** generation_failure

Retrieved chunk texts:

> **[air.txt#8]** If your flight is cancelled you have the right to choose between reimbursement, re-routing or return. You are also entitled to assistance at the airport .

> **[air.txt#30]** If your flight is cancelled, the airline must offer you, on a one off basis, a choice between: the reimbursement of your ticket and, if you have a connecting flight, a return flight to the airport of departure at the earliest opportunity; re-routing to your final destination at the earliest opportunity or; re-routing at a later date at your convenience under comparable transport conditions, subject to the availability of seats.

> **[package.txt#14]** Cancellation in exceptional circumstances : If a natural disaster occurs or if there are serious security problems at your holiday destination that are likely to affect the package, the organiser may cancel the package. As a traveller, you are also free to cancel your package free of charge for the same reasons. In these cases, you are entitled to a full refund of any payments you've made but you are not entitled to additional compensation.

## Q9 (no_answer): What are my rights if my ferry is cancelled?

- **gold chunks:** none (no answer in the corpus)
- **gold answer:** -
- **retrieved (top 3):** ['air.txt#4', 'air.txt#8', 'rail.txt#5']
- **top 10 with scores:** [['air.txt#4', 0.691], ['air.txt#8', 0.6819], ['rail.txt#5', 0.6774], ['air.txt#9', 0.6646], ['bus.txt#3', 0.6571], ['air.txt#18', 0.6511], ['bus.txt#17', 0.6419], ['rail.txt#12', 0.6249], ['rail.txt#13', 0.6098], ['package.txt#24', 0.6054]]
- **answer:** The provided documents do not contain information about the rights of passengers when their ferry is cancelled. Not in the documents.
- **citations:** []
- **what the log decides:** false_answer
- **your verdict so far:** correct_refusal

Retrieved chunk texts:

> **[air.txt#4]** Your flight was cancelled; Your flight was delayed; You were denied boarding; Your flight was overbooked; Your flight was upgraded or downgraded; You missed your connecting flight; Your luggage was lost, damaged or delayed; Your rights as a passenger with disabilities or reduced mobility were not respected.

> **[air.txt#8]** If your flight is cancelled you have the right to choose between reimbursement, re-routing or return. You are also entitled to assistance at the airport .

> **[rail.txt#5]** Your train was cancelled; Your train was delayed; You missed your connection; Your luggage was lost, damaged or delayed; You were injured in a train accident; You are a dependant of a victim of a fatal train accident; Your rights as a passenger with disabilities or reduced mobility were not respected.

## Q10 (no_answer): Do I get compensation if my taxi to the airport is late?

- **gold chunks:** none (no answer in the corpus)
- **gold answer:** -
- **retrieved (top 3):** ['air.txt#27', 'air.txt#19', 'air.txt#17']
- **top 10 with scores:** [['air.txt#27', 0.7161], ['air.txt#19', 0.7142], ['air.txt#17', 0.7067], ['air.txt#32', 0.7031], ['air.txt#37', 0.6873], ['air.txt#12', 0.6707], ['air.txt#18', 0.661], ['air.txt#28', 0.6607], ['rail.txt#15', 0.6583], ['rail.txt#25', 0.6531]]
- **answer:** The provided passages do not mention compensation for delays caused by a taxi to the airport; they only address delays at security checks, missed boarding times due to passenger behavior, or delays on the first flight. Not in the documents.
- **citations:** []
- **what the log decides:** false_answer
- **your verdict so far:** correct_refusal

Retrieved chunk texts:

> **[air.txt#27]** If you are denied boarding because the airline operating the connecting flight deemed that you would arrive too late to board this flight (as your first flight was delayed) compensation is due.

> **[air.txt#19]** You are not entitled to compensation if you miss your connecting flight due to delays at security checks or if you did not respect the boarding time of your flight at the airport of transfer.

> **[air.txt#17]** If you miss a connecting flight, and arrive at your final destination with a delay of more than 3 hours, you are entitled to compensation . This compensation is calculated according to the length of the delay and the distance to your final destination.

## Q11 (no_answer): How much alcohol can I bring back tax-free from another EU country?

- **gold chunks:** none (no answer in the corpus)
- **gold answer:** -
- **retrieved (top 3):** ['healthcare.txt#1', 'delivery.txt#8', 'roaming.txt#14']
- **top 10 with scores:** [['healthcare.txt#1', 0.5764], ['delivery.txt#8', 0.5559], ['roaming.txt#14', 0.5302], ['roaming.txt#24', 0.5201], ['guarantees.txt#22', 0.5171], ['returns.txt#7', 0.5171], ['guarantees.txt#3', 0.5144], ['air.txt#1', 0.5095], ['roaming.txt#27', 0.505], ['roaming.txt#7', 0.4968]]
- **answer:** Not in the documents.
- **citations:** []
- **what the log decides:** correct_refusal
- **your verdict so far:** correct_refusal

Retrieved chunk texts:

> **[healthcare.txt#1]** As an EU citizen, if you unexpectedly fall ill during a temporary stay in another EU country - whether on holiday, a business trip or studying abroad - you are entitled to any medical treatment that can't wait until you get home. You have the same rights to health care as people insured in the country you are staying in .

> **[delivery.txt#8]** Find out more about the EUR 3 customs duty.

> **[roaming.txt#14]** If you have a mobile phone contract with a limited data allowance, you can use this allowance when you travel in the EU at no extra cost . The data allowance in your contract is your limit when roaming.
