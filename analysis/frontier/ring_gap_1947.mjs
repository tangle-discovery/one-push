// 1947: twenty piston rings measured after a year on boiler oil. Two columns of his table can check each other.
// A ring that wears by w all round springs out by w to follow the wall, so its gap opens by 2 pi w. (He took the mean of the greatest and the least wear, not of all nine points, so expect a few per cent.)
// Table 8, Journal of the American Society of Naval Engineers, May 1948, p.218: mean wear mm, gap mm in an unworn liner; the gap was 2 mm when new, the ring 21 mm thick, the bore 650 mm.
const T = { 3: [[5.80, 35.5], [5.05, 33], [4.35, 26], [3.35, 22], [2.5, 16.5]], 4: [[5, 32], [4.5, 27.5], [4.35, 25.5], [3.45, 20], [3.05, 18.5]], 5: [[5.55, 35], [4.3, 27], [3.9, 25.5], [3.2, 21.5], [2.85, 19]], 6: [[4.35, 27.5], [3.65, 23], [3.75, 21.5], [2.95, 19], [2.75, 17]] };
const q = Object.values(T).flat().map(([w, g]) => (g - 2) / (2 * Math.PI * w)).sort((a, b) => a - b), mean = i => Object.values(T).reduce((s, r) => s + r[i][0], 0) / 4;
const hours = 6136, turns = 42.33e6, bore = 650;
console.log(JSON.stringify({ rings: q.length, gap_opened_over_2_pi_wear: { least: +q[0].toFixed(2), middle: +((q[9] + q[10]) / 2).toFixed(2), most: +q[19].toFixed(2) },
  mean_wear_mm_ring_1_to_5: [0, 1, 2, 3, 4].map(i => +mean(i).toFixed(2)), top_ring_wear_mm_per_1000_h: +(mean(0) / hours * 1000).toFixed(2), top_ring_loses_nm_per_turn: +(mean(0) * 1e6 / turns).toFixed(2), widest_gap_share_of_the_circle: +(35.5 / (Math.PI * bore) * 100).toFixed(1) + ' %' }, null, 1));
