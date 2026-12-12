const study = {
  "buses": {
    "pools": {
      "drafts": {
        "order": {
          "A": [
            "original"
          ],
          "B": [
            "balanced"
          ],
          "C": [
            "bold"
          ],
          "D": [
            "radical"
          ],
          "E": [
            "restrained"
          ]
        },
        "versions": {
          "original": "# The last bus\n\nIn our simulation, an assessment of service reliability was carried out using the percentage of scheduled buses arriving on time. The removal of the last bus of the night, which was consistently late, resulted in an improvement in the on-time arrival rate from 90% to 100%. There was no change in the arrival time of any of the remaining buses.\n\nFor the simulated passengers who finished work after the departure of the second-to-last bus, the consequence of this change was that there was no longer a bus available to take them home.\n",
          "restrained": "# The last bus\n\nIn our simulation, we assessed service reliability using the percentage of scheduled buses that arrived on time. Removing the last bus of the night, which was consistently late, raised the on-time arrival rate from 90% to 100%. Each remaining bus arrived at the same time as before.\n\nSimulated passengers who finished work after the second-to-last bus departed no longer had a bus home.\n",
          "balanced": "# The last bus\n\nIn our simulation, we assessed service reliability using the percentage of scheduled buses that arrived on time. Removing the last bus of the night, which was consistently late, raised the on-time arrival rate from 90% to 100%. The arrival time of each remaining bus stayed the same.\n\nSimulated passengers who finished work after the second-to-last bus departed no longer had a bus home.\n",
          "bold": "# The last bus\n\nIn our simulation, we measured service reliability by the percentage of scheduled buses that arrived on time. The last bus of the night was consistently late. When we removed it from the schedule, the on-time arrival rate rose from 90% to 100%. Every remaining bus arrived at the same time as before.\n\nSimulated passengers who finished work after the second-to-last bus departed no longer had a bus home.\n",
          "radical": "# The last bus\n\nIn our simulation, we measured service reliability by the percentage of scheduled buses that arrived on time. The last bus of the night was consistently late. When we removed it from the schedule, the on-time arrival rate rose from 90% to 100%. Every remaining bus arrived at the same time as before.\n\nIn the simulation, passengers who finished work after the second-to-last bus had departed no longer had a bus home.\n"
        },
        "picks": {
          "gpt-6.3-astra": [
            "C",
            "C"
          ],
          "claude-opus-5-5": [
            "C",
            "C"
          ]
        }
      },
      "selector": {
        "order": {
          "A": [
            "explanatory"
          ],
          "B": [
            "conservative"
          ],
          "C": [
            "expressive"
          ],
          "D": [
            "radical"
          ],
          "E": [
            "narrative"
          ],
          "F": [
            "original"
          ]
        },
        "versions": {
          "explanatory": "In our simulation, we assessed service reliability by dividing the number of buses that arrived on time by the total number of scheduled buses and expressing the result as a percentage. The last bus of the night was consistently late. When we removed it from the schedule, the total number of scheduled buses fell, but the number that arrived on time stayed the same. The on-time arrival rate rose from 90% to 100%, even though every remaining bus arrived at the same time as before.",
          "expressive": "In our simulation, we measured service reliability by the percentage of scheduled buses that arrived on time. The last bus of the night was consistently late. When we removed it from the schedule, the on-time arrival rate rose from 90% to 100%. Every remaining bus arrived at the same time as before.",
          "conservative": "In our simulation, we assessed service reliability by measuring the percentage of scheduled buses that arrived on time. Removing the last bus of the night, which was consistently late, raised the on-time arrival rate from 90% to 100%. The arrival time of each remaining bus stayed the same.",
          "original": "In our simulation, an assessment of service reliability was carried out using the percentage of scheduled buses arriving on time. The removal of the last bus of the night, which was consistently late, resulted in an improvement in the on-time arrival rate from 90% to 100%. There was no change in the arrival time of any of the remaining buses.",
          "radical": "In the authors’ simulation of bus service, the percentage of scheduled buses that arrived on time rose from 90% to 100%, although every bus still in service arrived at the same time as before. The authors had removed the last bus each night because it was consistently late. With that bus off the schedule, every scheduled bus counted as on time, but simulated passengers who finished work after the second-to-last bus departed had no bus home.",
          "narrative": "In our simulation, the on-time arrival rate rose from 90% to 100% without any of the remaining buses arriving earlier or later. We measured service reliability as the percentage of scheduled buses that arrived on time. The rate rose because we removed the last bus of the night, which was consistently late."
        },
        "picks": {
          "gpt-6.3-astra": [
            "C",
            "C"
          ],
          "claude-opus-5-5": [
            "C",
            "C"
          ]
        }
      }
    }
  },
  "essay": {
    "pools": {
      "drafts": {
        "order": {
          "A": [
            "radical"
          ],
          "B": [
            "balanced"
          ],
          "C": [
            "bold"
          ],
          "D": [
            "restrained"
          ],
          "E": [
            "original"
          ]
        },
        "versions": {
          "original": "# The return slip\n\nThe other day I found the date slip in the book that my mother kept on the blue shelf. It would be easy to say that the slip brought the whole shelf back. What I remember is smaller. At the bottom of the slip, next to the last date, there is a greasy thumbprint. I cannot tell whose it is.\n",
          "restrained": "# The return slip\n\nThe other day I found the date slip in the book that my mother kept on the blue shelf. It would be easy to say the slip brought the whole shelf back. What I remember is smaller. At the bottom of the slip, next to the last date, there is a greasy thumbprint. I cannot tell whose it is.\n",
          "balanced": "# The return slip\n\nThe other day I found the date slip in the book my mother kept on the blue shelf. It would be easy to say that the slip brought the whole shelf back. What I remember is smaller. At the bottom of the slip, next to the last date, there is a greasy thumbprint. I cannot tell whose it is.\n",
          "bold": "# The return slip\n\nThe other day I found the date slip in the book my mother kept on the blue shelf. It would be easy to say the slip brought the whole shelf back. What I remember is smaller. At the bottom of the slip, next to the last date, there is a greasy thumbprint. I cannot tell whose it is.\n",
          "radical": "# The return slip\n\nThe other day I found the date slip in the book my mother kept on the blue shelf. It would be easy to say the slip brought the whole shelf back. What I remember is smaller. At the bottom of the slip, beside the last date, there is a greasy thumbprint. I cannot tell whose it is.\n"
        },
        "picks": {
          "gpt-6.3-astra": [
            "A",
            "B"
          ],
          "claude-opus-5-5": [
            "A",
            "A"
          ]
        }
      },
      "selector": {
        "order": {
          "A": [
            "narrative"
          ],
          "B": [
            "expressive",
            "explanatory"
          ],
          "C": [
            "original"
          ],
          "D": [
            "radical"
          ],
          "E": [
            "conservative"
          ]
        },
        "versions": {
          "conservative": "The other day I found the date slip in the book my mother kept on the blue shelf. It would be easy to say that the slip brought the whole shelf back. What I remember is smaller. At the bottom of the slip, next to the last date, there is a greasy thumbprint. I cannot tell whose it is.",
          "expressive": "The other day I found the date slip in the book my mother kept on the blue shelf. It would be easy to say the slip brought the whole shelf back. What I remember is smaller. At the bottom of the slip, beside the last date, there is a greasy thumbprint. I cannot tell whose it is.",
          "radical": "I recently found a date slip inside a book my mother kept on a blue shelf. How easy it would be to write that the whole shelf came back to me. I remember the blue. At the foot of the slip, beside the last date, there’s still a greasy thumbprint. I don’t know whose it is.",
          "explanatory": "The other day I found the date slip in the book my mother kept on the blue shelf. It would be easy to say the slip brought the whole shelf back. What I remember is smaller. At the bottom of the slip, beside the last date, there is a greasy thumbprint. I cannot tell whose it is.",
          "original": "The other day I found the date slip in the book that my mother kept on the blue shelf. It would be easy to say that the slip brought the whole shelf back. What I remember is smaller. At the bottom of the slip, next to the last date, there is a greasy thumbprint. I cannot tell whose it is.",
          "narrative": "The other day I found the date slip in the book my mother kept on the blue shelf. It would be easy to say the slip brought the whole shelf back. What I remember is smaller. At the bottom of the slip, next to the last date, there is a greasy thumbprint. I cannot tell whose it is."
        },
        "picks": {
          "gpt-6.3-astra": [
            "B",
            "B"
          ],
          "claude-opus-5-5": [
            "A",
            "B"
          ]
        }
      }
    }
  },
  "manual": {
    "pools": {
      "drafts": {
        "order": {
          "A": [
            "balanced"
          ],
          "B": [
            "restrained"
          ],
          "C": [
            "bold"
          ],
          "D": [
            "radical"
          ],
          "E": [
            "original"
          ]
        },
        "versions": {
          "original": "# Two ways to leave\n\nCollection yield among closures. Top: collected. Bottom: both exits, collection and cancellation, mutually exclusive. Open requests outside.\n",
          "restrained": "# Two ways a request can close\n\nTo calculate collection yield, count only closed requests. A request can close with either a collection or a cancellation, never both. Divide the number of requests that ended in collection by the total number that ended in collection or cancellation. Exclude open requests from both counts.\n",
          "balanced": "# How to calculate collection yield\n\nCollection yield is the fraction of closed requests that were collected. Divide the number of collected requests by the total number of collected and cancelled requests. Each closed request counts as either collected or cancelled, never both. Exclude open requests.\n",
          "bold": "# Collection yield among closed requests\n\nCollection yield is the share of closed requests that ended in collection. Each closed request ended in either collection or cancellation, never both. To calculate the yield, divide the number of requests that ended in collection by the total number of closed requests. Exclude open requests.\n",
          "radical": "# Collection yield among closed requests\n\nCollection yield is the share of closed requests that ended in collection. A request can close by collection or cancellation, but never both. To calculate the yield, divide the number of requests that ended in collection by the total number of closed requests. Exclude open requests.\n"
        },
        "picks": {
          "gpt-6.3-astra": [
            "D",
            "D"
          ],
          "claude-opus-5-5": [
            "C",
            "A"
          ]
        }
      },
      "selector": {
        "order": {
          "A": [
            "original"
          ],
          "B": [
            "narrative"
          ],
          "C": [
            "explanatory"
          ],
          "D": [
            "expressive"
          ],
          "E": [
            "conservative"
          ],
          "F": [
            "radical"
          ]
        },
        "versions": {
          "radical": "Collection yield is the share of closed requests that ended in collection. A request can close by collection or cancellation, but never both. To calculate the yield, divide the number of requests closed by collection by the total number closed by either outcome. Exclude open requests.",
          "explanatory": "Collection yield is the fraction of closed requests that were closed by collection. To calculate it, first count the requests closed by collection and those closed by cancellation separately. Each closed request belongs to exactly one of these two groups. Add the two counts to get the total number of closed requests. Divide the number closed by collection by that total. Exclude open requests from both counts.",
          "expressive": "Collection yield is the fraction of closed requests that ended in collection. To calculate it, divide the number of requests closed by collection by the total number closed by collection or cancellation. Each closed request counts in exactly one category. Exclude open requests.",
          "narrative": "Collection yield is the share of closed requests that ended in collection. To calculate it, divide the number of requests closed by collection by the sum of the requests closed by collection and those closed by cancellation. Each closed request counts in only one category. Exclude open requests.",
          "conservative": "To calculate collection yield among closures, divide the number of requests closed by collection by the total number of requests closed by collection or cancellation. No request counts in both categories. Exclude open requests.",
          "original": "Collection yield among closures. Top: collected. Bottom: both exits, collection and cancellation, mutually exclusive. Open requests outside."
        },
        "picks": {
          "gpt-6.3-astra": [
            "F",
            "F"
          ],
          "claude-opus-5-5": [
            "F",
            "F"
          ]
        }
      }
    }
  },
  "challenge": {
    "original": "We call the time between a book’s return and its next loan the shelf interval. A book returned on Monday and borrowed again on Friday has a shelf interval of four days. We measured the shelf interval for every book in the study.",
    "awkward": "We measured the shelf interval for every book in the study. A book returned on Monday and borrowed again on Friday has a shelf interval of four days. We call the time between a book’s return and its next loan the shelf interval.",
    "final": "We call the time between a book’s return and its next loan the shelf interval. A book returned on Monday and borrowed again on Friday has a shelf interval of four days. We measured the shelf interval for every book in the study."
  }
};
