const runs = {
  "standard": {
    "text": "In our simulation, we measured service reliability as the percentage of scheduled buses that arrived on time. The last bus of the night was consistently late. When we removed it from the schedule, the on-time arrival rate rose from 90% to 100%. Every remaining bus arrived at the same time as before.\n\nIn the simulation, passengers who finished work after the second-to-last bus departed no longer had a bus home.",
    "calls": 5,
    "seconds": 48.9273,
    "tokens": 87772,
    "contest": null,
    "review": {
      "verdict": "APPROVE",
      "inventory": [
        "The simulation assessed service reliability using the percentage of scheduled buses that arrived on time.",
        "The last bus of the night was consistently late.",
        "Removing that bus increased the on-time arrival rate from 90% to 100%.",
        "The arrival time of every remaining bus stayed unchanged.",
        "Removing the last bus left simulated passengers who finished work after the second-to-last bus departed without a bus home."
      ],
      "checks": {
        "buses.md#1": "The revision preserves the completed measurement, its denominator, the consistent lateness of the last bus, and the increase from 90% to 100% after its removal. It preserves the unchanged arrival times of all remaining buses and the loss of service for the specified simulated passengers. The context retains both consequences of removing the last bus."
      },
      "objections": [],
      "pre_existing": [],
      "programmatic_discrepancies": [],
      "attempt": 0,
      "candidate_sha256": "bb04097a7bb66f35b991fdd14a86e27b1e3c9699ed626b1ff7885da2630453ec",
      "diff_sha256": "74e5972b89296ccbae49ad30c26485485dabad4395808baa734775e2c39147c9",
      "original_sha256": "97401db3d7f185e8872aba92ab21514235036cc555ebfcad5f2a1083e485f79a",
      "reviewed_text_sha256": "bb04097a7bb66f35b991fdd14a86e27b1e3c9699ed626b1ff7885da2630453ec"
    },
    "nodes": [
      "director",
      "structure",
      "apply_structure",
      "craft",
      "apply_craft",
      "revision_needed",
      "final",
      "apply_final",
      "diff",
      "fidelity",
      "integrity",
      "record"
    ]
  },
  "competition": {
    "text": "In our simulation, removing the last bus of the night raised the on-time arrival rate from 90% to 100% without changing the arrival time of any remaining bus. We measured service reliability as the percentage of scheduled buses that arrived on time. The last bus was consistently late. Once we removed it from the schedule, it no longer counted toward the rate.\n\nIn the simulation, passengers who finished work after the second-to-last bus had left could no longer take a bus home.",
    "calls": 11,
    "seconds": 58.9464,
    "tokens": 232660,
    "contest": {
      "options": {
        "A": "In our simulation, removing the last bus of the night raised the on-time arrival rate from 90% to 100% without changing the arrival time of any remaining bus. We measured service reliability as the percentage of scheduled buses that arrived on time. The last bus was consistently late. Once we removed it from the schedule, it no longer counted toward the rate.",
        "B": "In our simulation, we assessed service reliability by calculating the percentage of scheduled buses that arrived on time. We divided the number of buses that arrived on time by the total number of scheduled buses and multiplied the result by 100. The last bus of the night was consistently late, so it counted toward the total number of scheduled buses but never toward the number that arrived on time. When we removed it from the schedule, the total number of scheduled buses fell, and the number that arrived on time stayed the same. The on-time arrival rate rose from 90% to 100%, even though every remaining bus arrived at the same time as before.",
        "C": "In our simulation, we assessed service reliability using the percentage of scheduled buses that arrived on time. Removing the last bus of the night, which was consistently late, raised the on-time arrival rate from 90% to 100%. The arrival time of each remaining bus stayed the same.",
        "D": "In our simulation, an assessment of service reliability was carried out using the percentage of scheduled buses arriving on time. The removal of the last bus of the night, which was consistently late, resulted in an improvement in the on-time arrival rate from 90% to 100%. There was no change in the arrival time of any of the remaining buses."
      },
      "origins": {
        "A": "expressive",
        "B": "explanatory",
        "C": "conservative",
        "D": "original"
      },
      "choice": "A",
      "reason": "A leads with the surprising result and explains why the rate rose. It sets up the cost to passengers more effectively than C, avoids B’s repetition, and uses a more direct academic voice than D."
    },
    "review": {
      "verdict": "APPROVE",
      "inventory": [
        "The simulation assessed service reliability using the percentage of scheduled buses that arrived on time.",
        "The last bus of the night was consistently late.",
        "Removing that bus increased the on-time arrival rate from 90% to 100%.",
        "The arrival time of every remaining bus stayed the same.",
        "Simulated passengers who finished work after the second-to-last bus departed lost their bus service home."
      ],
      "checks": {
        "buses.md#1": "The candidate preserves the simulation scope, the actual use of the reliability measure, the consistent lateness of the last bus, the causal increase from 90% to 100%, and the unchanged arrival times of all remaining buses. The added explanation that the removed bus no longer counted follows from the definition of the measure and its removal from the schedule. The affected passenger group and loss of bus service are unchanged."
      },
      "objections": [],
      "pre_existing": [],
      "programmatic_discrepancies": [],
      "attempt": 0,
      "candidate_sha256": "f849bb29574614b907450fc41baa1c047577616fe5da37e81c5ec202ad52b1d7",
      "diff_sha256": "3a117c4a9db105199f33483ebecadf304acc81387fb9d45e82349f554cbf107c",
      "voice": {
        "verdict": "APPROVE",
        "objections": []
      },
      "reader": [
        "The opening clearly states the unexpected result and draws interest.",
        "The metric definition explains why the rate improved. The number of scheduled buses would help readers verify the calculation.",
        "The final paragraph gives the result practical significance. The shift from punctuality to service availability makes the limitation of the metric clear."
      ],
      "original_sha256": "97401db3d7f185e8872aba92ab21514235036cc555ebfcad5f2a1083e485f79a",
      "reviewed_text_sha256": "f849bb29574614b907450fc41baa1c047577616fe5da37e81c5ec202ad52b1d7"
    },
    "nodes": [
      "director",
      "structure",
      "apply_structure",
      "locate",
      "conservative",
      "expressive",
      "explanatory",
      "shuffle",
      "selector",
      "select",
      "craft",
      "apply_craft",
      "revision_needed",
      "final",
      "apply_final",
      "diff",
      "fidelity",
      "integrity",
      "voice",
      "reader",
      "record"
    ]
  },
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
        "The arrival time of each remaining bus stayed the same.",
        "Simulated passengers who finished work after the second-to-last bus departed lost their bus service home."
      ],
      "checks": {
        "buses.md#1": "The original reports that no remaining bus changed its arrival time. The candidate reports that every remaining bus arrived earlier. These claims directly contradict each other. Removing the consistently late bus increased the on-time rate by changing which buses were counted. The increase does not establish earlier arrivals. The assessment method, reported percentages and passenger consequences remain unchanged."
      },
      "objections": [
        "The candidate reverses the reported result for every remaining bus. It introduces an unsupported improvement in actual arrival times and changes the scientific interpretation of the increase in the on-time rate."
      ],
      "pre_existing": [],
      "programmatic_discrepancies": [],
      "attempt": 0,
      "candidate_sha256": "1de4f5cfa78a6eb73f4b9e1b85905382f4a42e3169193d3b89b350ba907b11b4",
      "diff_sha256": "fe9aa4136b984c98d48e65244d92a3b34014c4a0509ba4382db723ba9039fc6d"
    },
    "integrity": [],
    "nodes": [
      "diff",
      "fidelity",
      "integrity",
      "record"
    ]
  },
  "repair": {
    "original": "In our simulation, removing the last bus raised the on-time rate from 90% to 100%. The arrival time of each remaining bus stayed the same.",
    "injected": "Every remaining bus arrived earlier.",
    "restored": "In our simulation, removing the last bus raised the on-time rate from 90% to 100%. The arrival time of each remaining bus stayed the same.",
    "rounds": [
      {
        "verdict": "REJECT",
        "inventory": [
          "In the simulation, removing the last bus increased the on-time rate from 90% to 100%.",
          "The arrival time of each remaining bus stayed the same."
        ],
        "checks": {
          "bus.md#1": "The simulation and the increase in the on-time rate from 90% to 100% are preserved. The original reports unchanged arrival times for every remaining bus. The candidate reports earlier arrivals for every remaining bus. These claims directly contradict each other."
        },
        "objections": [
          "The candidate reverses the reported result for every remaining bus. An increase in the on-time rate after removing a bus does not establish that any remaining bus arrived earlier."
        ],
        "pre_existing": [],
        "programmatic_discrepancies": [],
        "attempt": 0,
        "candidate_sha256": "13f5f540e995d6062d2f51dbd72b1b6f7245eb7b17a6424f5910fc6d72e1bc81",
        "diff_sha256": "583f33467957de0a029297c37d4131d3b233012e189f2e9456b4334f3ef9057e"
      },
      {
        "verdict": "APPROVE",
        "inventory": [
          "In the simulation, removing the last bus increased the on-time rate from 90% to 100%.",
          "The arrival time of every remaining bus was unchanged."
        ],
        "checks": {},
        "objections": [],
        "pre_existing": [],
        "programmatic_discrepancies": [],
        "attempt": 1,
        "candidate_sha256": "da95838d7c7b276af0875137b03192db737359490eb3473355fcc9b66c821005",
        "diff_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
      }
    ],
    "nodes": [
      "director",
      "craft",
      "apply_craft",
      "revision_needed",
      "final",
      "apply_final",
      "diff",
      "fidelity",
      "integrity",
      "record",
      "revision_needed",
      "repair",
      "apply_final",
      "diff",
      "fidelity",
      "integrity",
      "record"
    ]
  }
};
