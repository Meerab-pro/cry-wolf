/*
  model.js - the same rules as cry_wolf/model.py, written in JavaScript.
  test_site.py checks that both give the same answers.
  data.js holds the numbers from settings.py and the same random events that Python uses.
*/

// Trust after a warning was sent.
function nextTrust(trust, flood, trustLost, settings) {
  if (flood) return trust + settings.TRUST_REGAINED * (1 - trust);   // correct warning
  return trust - trustLost * trust;                                  // false alarm
}

// Each event is one small number: 2 x (how many thresholds would warn) + (1 if it floods).
function unpackEvents(text) {
  const letters = atob(text);
  const events = new Uint8Array(letters.length);
  for (let i = 0; i < letters.length; i++) events[i] = letters.charCodeAt(i);
  return events;
}

// Run every history for one threshold. thresholdNumber is its place in the list (0, 1, 2 ...).
function runModel(events, thresholdNumber, trustLost, settings) {
  const histories = events.length / settings.EVENTS;
  let cost = 0, unprotected = 0, floods = 0, warnings = 0, falseAlarms = 0, trustSum = 0;

  for (let h = 0, i = 0; h < histories; h++) {
    let trust = settings.TRUST_START;
    for (let e = 0; e < settings.EVENTS; e++, i++) {
      const flood = (events[i] & 1) === 1;
      const warned = thresholdNumber < (events[i] >> 1);
      const acting = warned ? trust : 0;

      cost += acting * settings.COST_ACT;
      if (flood) {
        floods++;
        cost += (1 - acting) * settings.COST_FLOOD;
        unprotected += 1 - acting;
      }
      if (warned) {
        warnings++;
        if (!flood) falseAlarms++;
        trust = nextTrust(trust, flood, trustLost, settings);
      }
      trustSum += trust;
    }
  }

  return {
    cost: cost / histories,                 // total cost per person, average history
    warnings: warnings / histories,
    falseAlarms: falseAlarms / histories,
    trust: trustSum / events.length,        // average share who trust a warning
    unprotected: unprotected / floods,      // share unprotected in an average flood
  };
}

if (typeof module !== "undefined") module.exports = { nextTrust, unpackEvents, runModel };
