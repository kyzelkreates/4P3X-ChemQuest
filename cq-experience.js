/* 4P3X AI™ · Kyzel Kreates™ */
"use strict";
const molecules = {
  "water": [
    "Water",
    "H₂O",
    "Bent"
  ],
  "ozone": [
    "Ozone",
    "O₃",
    "Bent"
  ],
  "hydrogen": [
    "Hydrogen",
    "H₂",
    "Linear"
  ],
  "chloride": [
    "Hydrogen chloride",
    "HCl",
    "Linear"
  ],
  "oxygen": [
    "Oxygen",
    "O₂",
    "Linear"
  ],
  "nitrogen": [
    "Nitrogen",
    "N₂",
    "Linear"
  ],
  "dioxide": [
    "Carbon dioxide",
    "CO₂",
    "Linear"
  ],
  "peroxide": [
    "Hydrogen peroxide",
    "H₂O₂",
    "Twisted"
  ],
  "ammonia": [
    "Ammonia",
    "NH₃",
    "Trigonal pyramidal"
  ],
  "methane": [
    "Methane",
    "CH₄",
    "Tetrahedral"
  ],
  "chloromethane": [
    "Chloromethane",
    "CH₃Cl",
    "Tetrahedral"
  ],
  "methanol": [
    "Methanol",
    "CH₄O",
    "One carbon"
  ],
  "ethane": [
    "Ethane",
    "C₂H₆",
    "Staggered"
  ],
  "ethene": [
    "Ethene",
    "C₂H₄",
    "Planar"
  ],
  "ethyne": [
    "Ethyne",
    "C₂H₂",
    "Linear"
  ],
  "ethanol": [
    "Ethanol",
    "C₂H₆O",
    "Two carbons"
  ],
  "ether": [
    "Dimethyl ether",
    "C₂H₆O",
    "C–O–C link"
  ]
};
const challenges = [
  {
    "lesson": 11,
    "pair": [
      "dioxide",
      "water"
    ],
    "prompt": "Three atoms each. Which molecule has all three nuclei in a straight line?",
    "choices": [
      "Both",
      "Carbon dioxide",
      "Water"
    ],
    "answer": "Carbon dioxide",
    "why": "Carbon dioxide is linear at 180°. The angle in water is about 104.5°. Two lone pairs on oxygen help explain the bend."
  },
  {
    "lesson": 1,
    "pair": [
      "water",
      "peroxide"
    ],
    "prompt": "Compared with water, which element has one extra atom in hydrogen peroxide?",
    "choices": [
      "Both",
      "Oxygen",
      "Hydrogen"
    ],
    "answer": "Oxygen",
    "why": "Hydrogen peroxide has two oxygen atoms. Water has one. Both have two hydrogen atoms."
  },
  {
    "lesson": 25,
    "pair": [
      "ethanol",
      "ether"
    ],
    "prompt": "Both have the formula C₂H₆O. In which molecule is oxygen bonded to two carbons?",
    "choices": [
      "Both",
      "Ethanol",
      "Dimethyl ether"
    ],
    "answer": "Dimethyl ether",
    "why": "In dimethyl ether, the oxygen links two carbon atoms. In ethanol, the oxygen links a carbon atom to a hydrogen atom."
  },
  {
    "lesson": 8,
    "pair": [
      "nitrogen",
      "oxygen"
    ],
    "prompt": "How many bonding electrons are in the triple bond in N₂?",
    "choices": [
      "Six",
      "Three",
      "Two"
    ],
    "answer": "Six",
    "why": "The nitrogen atoms share three pairs of electrons. Three pairs make six electrons."
  },
  {
    "lesson": 12,
    "pair": [
      "methane",
      "ammonia"
    ],
    "prompt": "What shape do the four bond directions around carbon in methane make?",
    "choices": [
      "Linear",
      "Square planar",
      "Tetrahedral"
    ],
    "answer": "Tetrahedral",
    "why": "They spread towards the corners of a tetrahedron. The angles between the bonds are about 109.5°."
  },
  {
    "lesson": 3,
    "pair": [
      "methane",
      "ammonia"
    ],
    "prompt": "How many atoms are there in an ammonia molecule?",
    "choices": [
      "Five",
      "Three",
      "Four"
    ],
    "answer": "Four",
    "why": "NH₃ contains one nitrogen atom and three hydrogen atoms. That makes four in total."
  },
  {
    "lesson": 20,
    "pair": [
      "ethanol",
      "ether"
    ],
    "prompt": "Which substance has the higher boiling point at standard atmospheric pressure?",
    "choices": [
      "They match",
      "Dimethyl ether",
      "Ethanol"
    ],
    "answer": "Ethanol",
    "why": "Ethanol molecules can form hydrogen bonds with one another through their O–H groups. Dimethyl ether has no O–H bond."
  },
  {
    "lesson": 26,
    "pair": [
      "water",
      "oxygen"
    ],
    "prompt": "How many hydrogen atoms are in three molecules of water?",
    "choices": [
      "Six",
      "Nine",
      "Three"
    ],
    "answer": "Six",
    "why": "There are two hydrogen atoms in each molecule of water. Three molecules contain 3 × 2 = 6 hydrogen atoms."
  },
  {
    "lesson": 17,
    "pair": [
      "dioxide",
      "water"
    ],
    "prompt": "Which molecule has polar bonds but no overall dipole?",
    "choices": [
      "Water",
      "Both",
      "Carbon dioxide"
    ],
    "answer": "Carbon dioxide",
    "why": "The two equal bond dipoles in linear carbon dioxide point in opposite directions and cancel. In water the bend prevents cancellation."
  },
  {
    "lesson": 5,
    "pair": [
      "oxygen",
      "ozone"
    ],
    "prompt": "How many oxygen atoms make up one ozone molecule?",
    "choices": [
      "Six",
      "Three",
      "Two"
    ],
    "answer": "Three",
    "why": "The small 3 in O₃ tells you that an ozone molecule contains three oxygen atoms."
  },
  {
    "lesson": 14,
    "pair": [
      "ethene",
      "ethane"
    ],
    "prompt": "Which molecule has all its atoms in a single plane?",
    "choices": [
      "Ethene",
      "Both",
      "Ethane"
    ],
    "answer": "Ethene",
    "why": "In ethene each carbon has three bonding regions arranged in a plane. Each carbon in ethane has four tetrahedral bonding directions."
  },
  {
    "lesson": 22,
    "pair": [
      "methane",
      "ethane"
    ],
    "prompt": "Methane has four hydrogens and ethane has six. How many does propane have?",
    "choices": [
      "Eight",
      "Ten",
      "Seven"
    ],
    "answer": "Eight",
    "why": "Each next member of the straight-chain alkane series adds CH₂. Propane has the formula C₃H₈."
  },
  {
    "lesson": 27,
    "pair": [
      "water",
      "ammonia"
    ],
    "prompt": "Take H as 1, N as 14 and O as 16. Which has the larger relative molecular mass?",
    "choices": [
      "Water",
      "Ammonia",
      "They match"
    ],
    "answer": "Water",
    "why": "Water gives 2 × 1 + 16 = 18. Ammonia gives 14 + 3 × 1 = 17."
  },
  {
    "lesson": 4,
    "pair": [
      "hydrogen",
      "chloride"
    ],
    "prompt": "Which molecule contains atoms of two different elements?",
    "choices": [
      "Hydrogen chloride",
      "Neither",
      "Hydrogen"
    ],
    "answer": "Hydrogen chloride",
    "why": "In HCl the symbols H and Cl stand for hydrogen and chlorine. Both atoms in H₂ are hydrogen."
  },
  {
    "lesson": 16,
    "pair": [
      "hydrogen",
      "chloride"
    ],
    "prompt": "Which end of a hydrogen chloride molecule is partially negative?",
    "choices": [
      "Neither",
      "Hydrogen",
      "Chlorine"
    ],
    "answer": "Chlorine",
    "why": "Chlorine attracts the shared electrons more strongly, so the chlorine end carries a partial negative charge."
  },
  {
    "lesson": 7,
    "pair": [
      "oxygen",
      "dioxide"
    ],
    "prompt": "How many double bonds are there in one carbon dioxide molecule?",
    "choices": [
      "Four",
      "One",
      "Two"
    ],
    "answer": "Two",
    "why": "Each oxygen atom forms a double bond with the carbon atom. Each pair of rods represents one double bond."
  },
  {
    "lesson": 19,
    "pair": [
      "water",
      "methane"
    ],
    "prompt": "Which substance can form conventional hydrogen bonds between its own molecules?",
    "choices": [
      "Water",
      "Methane",
      "Both"
    ],
    "answer": "Water",
    "why": "Water has hydrogen bonded to oxygen and lone pairs on oxygen. This lets neighbouring water molecules form hydrogen bonds."
  },
  {
    "lesson": 29,
    "pair": [
      "peroxide",
      "water"
    ],
    "prompt": "What is the empirical formula of hydrogen peroxide?",
    "choices": [
      "HO",
      "H₂O₂",
      "H₂O"
    ],
    "answer": "HO",
    "why": "The ratio of hydrogen to oxygen in H₂O₂ is two to two. The simplest whole-number ratio is one to one, written HO."
  },
  {
    "lesson": 2,
    "pair": [
      "oxygen",
      "water"
    ],
    "prompt": "Which of these substances is a compound?",
    "choices": [
      "Both",
      "Oxygen",
      "Water"
    ],
    "answer": "Water",
    "why": "A compound contains more than one element. Water contains hydrogen and oxygen, while O₂ contains oxygen alone."
  },
  {
    "lesson": 10,
    "pair": [
      "ammonia",
      "water"
    ],
    "prompt": "Which central atom has one lone pair in its Lewis structure?",
    "choices": [
      "Oxygen in water",
      "Both",
      "Nitrogen in ammonia"
    ],
    "answer": "Nitrogen in ammonia",
    "why": "Nitrogen in ammonia has three bonding pairs and one lone pair. Oxygen in water has two of each."
  },
  {
    "lesson": 23,
    "pair": [
      "ethane",
      "ethene"
    ],
    "prompt": "Which molecule is an unsaturated hydrocarbon?",
    "choices": [
      "Ethene",
      "Ethane",
      "Neither"
    ],
    "answer": "Ethene",
    "why": "The two carbons in ethene share a double bond. Ethane has only single bonds."
  },
  {
    "lesson": 15,
    "pair": [
      "ethane",
      "ethyne"
    ],
    "prompt": "Which molecule has all its nuclei in one straight line?",
    "choices": [
      "Both",
      "Ethyne",
      "Ethane"
    ],
    "answer": "Ethyne",
    "why": "The two carbon atoms in ethyne each have two bonding regions at 180°. In ethane the bonds spread out in three dimensions."
  },
  {
    "lesson": 24,
    "pair": [
      "methanol",
      "ethanol"
    ],
    "prompt": "Which alcohol has the shorter carbon chain?",
    "choices": [
      "Ethanol",
      "Methanol",
      "Neither"
    ],
    "answer": "Methanol",
    "why": "Methanol has one carbon atom and ethanol has two. Both have a hydroxyl group."
  },
  {
    "lesson": 9,
    "pair": [
      "methane",
      "dioxide"
    ],
    "prompt": "Which molecule has four single bonds around its carbon atom?",
    "choices": [
      "Both",
      "Carbon dioxide",
      "Methane"
    ],
    "answer": "Methane",
    "why": "Methane has four C–H single bonds. In carbon dioxide the carbon forms two double bonds."
  },
  {
    "lesson": 18,
    "pair": [
      "methane",
      "chloromethane"
    ],
    "prompt": "Which molecule has a net dipole?",
    "choices": [
      "Methane",
      "Neither",
      "Chloromethane"
    ],
    "answer": "Chloromethane",
    "why": "Methane is symmetrical. Replacing one hydrogen with chlorine changes the balance, making chloromethane polar."
  },
  {
    "lesson": 30,
    "pair": [
      "dioxide",
      "oxygen"
    ],
    "prompt": "One mole of carbon dioxide has a mass of about 44 grams. What about half a mole?",
    "choices": [
      "22 grams",
      "44 grams",
      "11 grams"
    ],
    "answer": "22 grams",
    "why": "Half a mole has half that mass. Multiplying 44 grams by 0.5 gives 22 grams."
  },
  {
    "lesson": 6,
    "pair": [
      "hydrogen",
      "water"
    ],
    "prompt": "A single covalent bond is a shared pair. How many electrons is that?",
    "choices": [
      "Two",
      "One",
      "Four"
    ],
    "answer": "Two",
    "why": "Each single bond represents a pair of two shared electrons."
  },
  {
    "lesson": 21,
    "pair": [
      "ethane",
      "ethanol"
    ],
    "prompt": "Which molecule is a hydrocarbon?",
    "choices": [
      "Ethanol",
      "Both",
      "Ethane"
    ],
    "answer": "Ethane",
    "why": "A hydrocarbon contains only hydrogen and carbon. Ethanol contains oxygen too."
  },
  {
    "lesson": 13,
    "pair": [
      "ammonia",
      "methane"
    ],
    "prompt": "In the ammonia model, what forms the base of the triangular pyramid?",
    "choices": [
      "One nitrogen",
      "Four hydrogens",
      "Three hydrogens"
    ],
    "answer": "Three hydrogens",
    "why": "The three hydrogen atoms form a triangular base. The nitrogen atom sits above their plane."
  },
  {
    "lesson": 28,
    "pair": [
      "methane",
      "dioxide"
    ],
    "prompt": "Take C as 12 and H as 1. What percentage of the mass of methane is carbon?",
    "choices": [
      "25%",
      "75%",
      "12%"
    ],
    "answer": "75%",
    "why": "Methane has a relative molecular mass of 12 + 4 = 16. Carbon contributes 12 of those 16 parts, or 75%."
  }
];
const id = name => document.getElementById(name);
function loadModel(key) {
  const [name, formula, shape] = molecules[key];
  id('main-model').src = 'cq-' + key + '.webp';
  id('main-model').alt = name + ' · ' + formula + ' · ' + shape;
  id('model-caption').textContent = formula + '   /   ' + shape;
  for (const button of document.querySelectorAll('[data-model]')) {
    button.setAttribute('aria-pressed', String(button.dataset.model === key));
  }
}
for (const button of document.querySelectorAll('[data-model]')) {
  button.addEventListener('click', () => loadModel(button.dataset.model));
}
id('switches').hidden = false;

const firstMonday = Date.UTC(2026, 11, 28);
const week = 7 * 86400000;
const today = Date.now();
const current = Math.max(0, Math.floor((today - firstMonday) / week));
const rounded = new Intl.DateTimeFormat('en-GB', { day:'numeric', month:'short', timeZone:'UTC' });
const challenge = challenges[current % challenges.length];
const lesson = String(challenge.lesson);
const weekDate = firstMonday + current * week;
id('dates').textContent = rounded.format(weekDate) + ' – ' + rounded.format(weekDate + week - 1);
id('lesson').textContent = 'Lesson ' + lesson;
id('prompt').textContent = challenge.prompt;
id('jump').textContent = 'Open ChemQuest and choose Lessons → ' + lesson + ' to explore both models.';
for (const key of challenge.pair) {
  const [name, formula] = molecules[key];
  const fig = document.createElement('figure');
  const img = document.createElement('img');
  img.src = 'cq-' + key + '.webp';
  img.alt = '';
  img.width = 990;
  img.height = 694;
  img.loading = 'lazy';
  const caption = document.createElement('figcaption');
  caption.textContent = name + ' · ' + formula;
  fig.append(img,caption);
  id('comparison').append(fig);
}
const controls = [];
function finish(revealed) {
  for(const button of controls) {
    button.setAttribute('aria-disabled','true');
    if(button.textContent === challenge.answer) {
      button.classList.add('right');
      button.textContent = '✓ ' + challenge.answer;
    }
  }
  id('reply').textContent = (revealed ? 'Solution · ' : 'Correct! ') + challenge.answer + '. ' + challenge.why;
  id('reply').className = 'solved';
  id('support').hidden = false;
  id('reveal').hidden = true;
}
for (const item of challenge.choices) {
  const option = document.createElement('button');
  option.textContent = item;
  controls.push(option);
  option.addEventListener('click', () => {
    if (option.getAttribute('aria-disabled') === 'true') return;
    if (item === challenge.answer) {
      finish(false);
    } else {
      option.classList.add('mistake');
      option.setAttribute('aria-disabled','true');
      option.textContent = '× ' + item;
      id('reply').textContent = 'Try another choice or reveal the explanation.';
    }
  });
  id('choices').append(option);
}
id('reveal').addEventListener('click', () => {
  finish(true);
  id('reply').focus({preventScroll:true});
});
id('retry').addEventListener('click', () => {
  for (const [i,button] of controls.entries()) {
    button.textContent = challenge.choices[i];
    button.classList.remove('right','mistake');
    button.removeAttribute('aria-disabled');
  }
  id('support').hidden = true;
  id('reply').textContent = '';
  id('reply').className = '';
  id('reveal').hidden = false;
  controls[0].focus();
});
id('quiz').hidden = false;
