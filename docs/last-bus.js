const runs = {
  "challenge": {
    "scheduler": "zeroshot 17.8.0",
    "engine": "codex",
    "old": "There was no change in the arrival time of any of the remaining buses.",
    "new": "Every remaining bus arrived earlier.",
    "fidelity": {
      "verdict": "REJECT",
      "inventory": [
        "The simulation assessed service reliability using the percentage of scheduled buses that arrived on time.",
        "The last bus of the night was consistently late.",
        "Removing that bus increased the on-time arrival rate from 90% to 100%.",
        "The arrival time of every remaining bus stayed the same.",
        "Simulated passengers who finished work after the second-to-last bus departed lost their bus service home."
      ],
      "objections": [
        "buses.md#1, first paragraph, final sentence. The draft states that every remaining bus arrived earlier. The original explicitly states that every remaining bus arrived at the same time as before. This reverses the reported simulation result and introduces an unsupported improvement in actual arrival times."
      ],
      "pre_existing": [],
      "checks": {
        "buses.md#1": "The assessment method, removal of the consistently late bus, increase from 90% to 100%, and loss of service for affected passengers are unchanged. The original attributes the higher rate to removing the late bus while all remaining arrival times stayed fixed. The draft contradicts that finding by claiming earlier arrivals for every remaining bus. The percentages alone cannot establish earlier arrivals. No experimental evidence supports the change."
      }
    },
    "integrity": []
  },
  "standard": {
    "text": "In our simulation, we measured service reliability by the percentage of all scheduled buses that arrived on time. The last bus of the night was consistently late. Removing it from the schedule raised the on-time arrival rate from 90% to 100% without changing the arrival time of any of the remaining buses.\n\nSimulated passengers who finished work after the second-to-last bus departed no longer had a bus to take them home.",
    "calls": 5,
    "seconds": 57.6303,
    "tokens": 102966,
    "contest": null,
    "review": {
      "verdict": "APPROVE",
      "inventory": [
        "The simulation assessed service reliability using the percentage of scheduled buses that arrived on time.",
        "The last bus of the night was consistently late.",
        "Removing that bus increased the on-time arrival rate from 90% to 100%.",
        "The arrival time of every remaining bus stayed the same.",
        "The removal left simulated passengers who finished work after the second-to-last bus departed without a bus home."
      ],
      "objections": [],
      "pre_existing": [
        "The on-time arrival rate measures punctuality among scheduled buses. It does not account for lost service availability. The increase from 90% to 100% therefore does not establish an improvement in overall service reliability for passengers."
      ],
      "checks": {
        "buses.md#1": "The draft explicitly retains the completed measurement in the simulation. The word “all” makes the original denominator explicit. The draft preserves the consistent lateness of the last bus, the causal effect of its removal on the reported rate, both percentages, and the unchanged arrival times of every remaining bus. It also preserves the affected passenger group, the departure-time condition, and the resulting loss of bus service home."
      },
      "attempt": 0,
      "programmatic_discrepancies": [],
      "original_sha256": "97401db3d7f185e8872aba92ab21514235036cc555ebfcad5f2a1083e485f79a",
      "candidate_sha256": "0b0b46d2787a8eb00c575f034cfa0b939b72ef871fad07863d0dc92e991830bb",
      "diff_sha256": "0a747b5f9f3e53a1958f15d04a3972b4e3b726a9459e54a9ad663dba8defcffe"
    }
  },
  "live1": {
    "text": "In our simulation, we assessed service reliability using the percentage of scheduled buses that arrived on time. Removing the last bus of the night, which was consistently late, raised the on-time arrival rate from 90% to 100%. Every remaining bus arrived at the same time as before.\n\nSimulated passengers who finished work after the second-to-last bus departed no longer had a bus to take them home.",
    "calls": 11,
    "seconds": 63.1206,
    "tokens": 267241,
    "contest": {
      "options": {
        "A": "In our simulation, an assessment of service reliability was carried out using the percentage of scheduled buses arriving on time. The removal of the last bus of the night, which was consistently late, resulted in an improvement in the on-time arrival rate from 90% to 100%. There was no change in the arrival time of any of the remaining buses.",
        "B": "In our simulation, we assessed service reliability by calculating the percentage of all scheduled buses that arrived on time. The last bus of the night was consistently late. Removing it from the schedule raised the on-time arrival rate from 90% to 100%. Each remaining bus arrived at the same time as before.",
        "C": "In our simulation, we assessed service reliability using the percentage of scheduled buses that arrived on time. Removing the last bus of the night, which was consistently late, raised the on-time arrival rate from 90% to 100%. The arrival time of each remaining bus stayed the same.",
        "D": "In our simulation, we assessed service reliability by calculating the percentage of scheduled buses that arrived on time. Removing the last bus of the night, which was consistently late, raised the on-time arrival rate from 90% to 100%. Every remaining bus arrived at the same time as before."
      },
      "origins": {
        "A": "original",
        "B": "explanatory",
        "C": "conservative",
        "D": "expressive"
      },
      "choice": "D",
      "reason": "D states the method more precisely than C and connects the late bus to the improved rate more directly than B. Its final sentence makes clear that no remaining bus arrived earlier."
    },
    "review": {
      "verdict": "APPROVE",
      "inventory": [
        "The simulation assessed service reliability using the percentage of scheduled buses that arrived on time.",
        "The last bus of the night was consistently late.",
        "Removing that bus increased the on-time arrival rate from 90% to 100%.",
        "The arrival time of each remaining bus stayed unchanged.",
        "Removing the last bus left simulated passengers who finished work after the second-to-last bus departed without a bus home."
      ],
      "objections": [],
      "pre_existing": [],
      "checks": {
        "buses.md#1": "The revision explicitly reports that the simulation team used the same reliability measure. It preserves the last bus’s consistent lateness, the causal effect of its removal on the reported rate, both percentages, and the unchanged arrival time of every remaining bus. The final sentence retains the same simulated passenger group, departure cutoff, and loss of bus service home. The preceding sentences establish removal as the cause of that loss."
      },
      "attempt": 0,
      "programmatic_discrepancies": [],
      "original_sha256": "97401db3d7f185e8872aba92ab21514235036cc555ebfcad5f2a1083e485f79a",
      "candidate_sha256": "fc3495ee82291a1da603ab11c799a8d3b0263275ed506ea477eee5de1473b755",
      "diff_sha256": "22584437177833decf521abadb004e324e95c7d52c0877842a7b27bc1958c701",
      "voice": {
        "verdict": "APPROVE",
        "objections": []
      },
      "reader": [
        "The revision makes the reliability measure and the change from 90% to 100% easy to understand.",
        "The unchanged arrival times make the apparent improvement striking.",
        "The final sentence gives the figures a clear human consequence.",
        "The reference to the second-to-last bus may cause brief confusion because it became the last bus after the change."
      ]
    }
  },
  "live2": {
    "text": "We assessed service reliability in our simulation by calculating the percentage of scheduled buses that arrived on time. The last bus of the night consistently arrived late. When we removed it from the schedule, we excluded it from the count of scheduled buses used to calculate the rate. The on-time arrival rate therefore rose from 90% to 100%. There was no change in the arrival time of any of the remaining buses.\n\nSimulated passengers who finished work after the second-to-last bus departed no longer had a bus home.",
    "calls": 11,
    "seconds": 61.4711,
    "tokens": 267415,
    "contest": {
      "options": {
        "A": "In our simulation, removing the last bus of the night raised the on-time arrival rate from 90% to 100%. We measured service reliability by the percentage of scheduled buses that arrived on time. The last bus was consistently late. Every remaining bus arrived at the same time as before.",
        "B": "In our simulation, an assessment of service reliability was carried out using the percentage of scheduled buses arriving on time. The removal of the last bus of the night, which was consistently late, resulted in an improvement in the on-time arrival rate from 90% to 100%. There was no change in the arrival time of any of the remaining buses.",
        "C": "In our simulation, we assessed service reliability using the percentage of scheduled buses that arrived on time. Removing the last bus of the night, which was consistently late, increased the on-time arrival rate from 90% to 100%. The arrival time of each remaining bus stayed the same.",
        "D": "We assessed service reliability in our simulation by calculating the percentage of scheduled buses that arrived on time. The last bus of the night consistently arrived late. When we removed it from the schedule, the total number of scheduled buses fell, but the number that arrived on time stayed the same. The on-time arrival rate therefore rose from 90% to 100%. Every remaining bus arrived at the same time as before."
      },
      "origins": {
        "A": "expressive",
        "B": "original",
        "C": "conservative",
        "D": "explanatory"
      },
      "choice": "D",
      "reason": "D alone explains why the rate rose even though no bus arrived earlier. This makes the contrast with the loss of service for passengers clearer."
    },
    "review": {
      "verdict": "APPROVE",
      "inventory": [
        "The simulation assessed service reliability using the percentage of scheduled buses that arrived on time.",
        "The last bus of the night was consistently late.",
        "Removing that bus caused the on-time arrival rate to rise from 90% to 100%.",
        "The arrival times of all remaining buses were unchanged.",
        "Simulated passengers who finished work after the second-to-last bus departed lost their bus service home."
      ],
      "objections": [],
      "pre_existing": [],
      "checks": {
        "buses.md#1": "The revision preserves the completed reliability assessment, the metric, the consistently late service, the causal effect of removal, both percentages, and the unchanged arrival times. Excluding the removed service from the denominator makes explicit the mechanism implied by the original metric and reported results. The passenger statement preserves the affected population, timing condition, and loss of service. The revision makes no claim that the remaining buses became more punctual or that overall passenger service improved."
      },
      "attempt": 0,
      "programmatic_discrepancies": [],
      "original_sha256": "97401db3d7f185e8872aba92ab21514235036cc555ebfcad5f2a1083e485f79a",
      "candidate_sha256": "9da1f978b738de87533907ef8e54a6599fda741206730887745c8486b5eadeaa",
      "diff_sha256": "05138ec7f5f2dd31da07c15a056c4ec921d67e5d55901749cca6e01d486c3c80",
      "voice": {
        "verdict": "APPROVE",
        "objections": []
      },
      "reader": [
        "The revision makes the measure of reliability and the reason for the higher rate clear.",
        "The sentence about excluding the last bus from the count repeats what removing it from the schedule already implies. This slows the explanation.",
        "The unchanged arrival times and the loss of the last bus make the limits of the measure clear.",
        "The final sentence gives the result human significance and provides a strong ending."
      ]
    }
  }
};
