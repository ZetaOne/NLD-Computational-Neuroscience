"""The books of the series. Order = order on the site. Add a book here, run art/make_art.py for its motif
and stage (or give it its own), then build.py."""

ME = "Jeevan Kumar Gochhayat"

BOOKS = [
    {
        "slug": "wilson-cowan",
        "title": "Wilson–Cowan: Populations of Neurons",
        "cover_title": ["Wilson–Cowan", "Populations of Neurons"],
        "spine": "Wilson–Cowan",
        "subtitle": "From spiking networks to activity equations and beyond mean field: a guided reading of "
                    "Chow & Karimipanah (2020)",
        "after": "after Chow & Karimipanah (2020) and Wilson & Cowan (1972)",
        "status": "online",
        "blurb": [
            "How do billions of spiking neurons add up to something a few equations can describe? Wilson and "
            "Cowan's answer of 1972, two coupled equations for the activity of an excitatory and an inhibitory "
            "population, became one of the most used models in neuroscience. This book follows Chow and "
            "Karimipanah's review, <i>Before and beyond the Wilson–Cowan equations</i>, from why populations and "
            "where the sigmoid comes from, through the E–I phase plane, oscillations, multistability, neural "
            "fields and hallucination patterns, to spiking mean fields, finite-size fluctuations and path "
            "integrals.",
            "Every simulation is computed by XPPAUT through pyauto-xpp, and the code behind each figure is one "
            "click away. Each chapter has a slide deck, and the study kit has XPP files and notebooks to run.",
        ],
        "site": "https://zetaone.github.io/Wilson-Cowan-Notebook/",
        "read": "https://zetaone.github.io/Wilson-Cowan-Notebook/wilson-cowan.html",
        "pdf": "https://zetaone.github.io/Wilson-Cowan-Notebook/wilson-cowan.pdf",
        "repo": "https://github.com/ZetaOne/Wilson-Cowan-Notebook",
        "stats": {"chapters": 16, "appendices": 3, "pages": 105, "decks": 16},
        "parts": [
            ("From Spikes to Populations", ["Why Populations?", "One Population", "Where the Sigmoid Comes From"]),
            ("The Wilson–Cowan Equations", ["Deriving the Equations", "The E–I Phase Plane", "Oscillations",
                                            "Multistability and Two-Parameter Maps", "Neural Fields",
                                            "Patterns and Hallucinations"]),
            ("Before and Around Wilson–Cowan", ["Before Wilson and Cowan", "Short-Term Memory Models",
                                                "When Rate Models Fail"]),
            ("Beyond Mean Field", ["Mean Field Theory for Spiking Networks", "Fluctuations and Finite Size",
                                   "Effective Action and Path Integrals", "What It Means and What Came Next"]),
        ],
        "appendices": ["Mathematical Toolkit", "The Code", "Notation and Reading List"],
        "first_chapter": 1,
        # cloth, ink (foil), page tint, fg; paper/text/accent: the light book page (dark text on a wash of the stage)
        "colors": {"cloth": "#33402a", "ink": "#e2a75f", "tint": "#1b2016", "fg": "#efd9b4",
                   "paper": "#f1eedf", "text": "#1f2818", "accent": "#7d5321"},
    },
    {
        "slug": "isochrons",
        "title": "Isochrons: Where Phase Lives",
        "cover_title": ["Isochrons", "Where Phase Lives"],
        "spine": "Isochrons",
        "subtitle": "From limit cycles to the global isochrons of a neuron: a guided reading of Osinga & Moehlis (2010)",
        "after": "after Osinga & Moehlis (2010)",
        "status": "online",
        "blurb": [
            "Every oscillator keeps time, and every point that is attracted to it inherits a phase. The curves "
            "of equal phase, the isochrons, organise how a neuron responds to a kick, why some stimuli can stop "
            "it and where phase stops making sense. This book builds the idea from flows, phase portraits and "
            "limit cycles, through Floquet theory, phase response curves, phaseless sets and slow–fast systems, "
            "up to the continuation method with which Osinga and Moehlis computed the global isochrons of a "
            "reduced Hodgkin–Huxley neuron.",
            "Every simulation is computed by XPPAUT through pyauto-xpp, and the code behind each figure is one "
            "click away. Slide decks, a section-by-section guide to the paper, a recipe of the computation and "
            "XPPAUT scripts come with it.",
        ],
        "site": "https://zetaone.github.io/Isochrons-Notebook/",
        "read": "https://zetaone.github.io/Isochrons-Notebook/isochrons-notebook.html",
        "pdf": "https://zetaone.github.io/Isochrons-Notebook/isochrons-notebook.pdf",
        "repo": "https://github.com/ZetaOne/Isochrons-Notebook",
        "stats": {"chapters": 15, "appendices": 3, "pages": 108, "decks": 15},
        "parts": [
            ("Oscillators and Phase", ["Flows, Phase Portraits and Limit Cycles", "A Periodic Orbit Is a Clock",
                                       "How Stable Is a Cycle?", "Asymptotic Phase and Isochrons"]),
            ("The Geometry of Isochrons", ["Stable Manifolds and Foliations", "Phase Response Curves",
                                           "Phaseless Sets", "Slow–Fast Systems", "Four Oscillators, One Method"]),
            ("The Paper", ["Computing Isochrons: The Problem", "Numerical Continuation in a Nutshell",
                           "The Osinga–Moehlis Method", "The Reduced Hodgkin–Huxley Model",
                           "The Global Isochrons of a Neuron", "What It Means and What Came Next"]),
        ],
        "appendices": ["Linear Algebra Toolkit", "The Code", "Notation and Reading List"],
        "first_chapter": 1,
        "colors": {"cloth": "#1e2c3e", "ink": "#dcbc6c", "tint": "#121922", "fg": "#ecdcb8",
                   "paper": "#eceee9", "text": "#142131", "accent": "#735a17"},
    },
    {
        "slug": "statmech",
        "title": "Statistical Mechanics of Neuronal Dynamics",
        "cover_title": ["Statistical Mechanics", "of Neuronal Dynamics"],
        "spine": "Statistical Mechanics of Neuronal Dynamics",
        "subtitle": "Many neurons, few laws: from the Boltzmann distribution to criticality in cortex",
        "after": "a companion to the Wilson–Cowan book",
        "status": "online",
        "blurb": [
            "A companion to the Wilson–Cowan book. It explains how the tools of statistical physics (ensembles, "
            "entropy, master equations, mean fields, path integrals, critical phenomena) describe networks of "
            "neurons, from the basics to current research.",
            "Every picture comes first; every simulation is computed with XPPAUT through pyauto-xpp or with "
            "short NumPy/Numba programs, and the code is one click away.",
        ],
        "site": "https://zetaone.github.io/Statistical-Mechanics-of-Neuronal-Dynamics/",
        "read": "https://zetaone.github.io/Statistical-Mechanics-of-Neuronal-Dynamics/statmech-neuro.html",
        "pdf": "https://zetaone.github.io/Statistical-Mechanics-of-Neuronal-Dynamics/statmech-neuro.pdf",
        "repo": "https://github.com/ZetaOne/Statistical-Mechanics-of-Neuronal-Dynamics",
        "stats": {"chapters": 15, "appendices": 3, "pages": 91, "decks": 15},
        "parts": [
            ("Statistical Mechanics in Brief", ["A Statistical Mechanics Primer"]),
            ("Tools", ["Why Statistical Mechanics for Brains?", "Probability, Entropy and the Ising Model",
                       "Random Processes"]),
            ("Equilibrium: Energy Landscapes and Memory", ["Hopfield Networks as Spin Systems",
                                                           "Storage Capacity and Spin Glasses",
                                                           "Maximum-Entropy Models of Real Neurons"]),
            ("Large Networks in Time", ["Population Density and Integrate-and-Fire Networks", "Balanced Networks",
                                        "Chaos in Random Networks", "Synchrony"]),
            ("Fluctuations and Criticality", ["Finite Size and Correlations", "Field Theory and the Loop Expansion",
                                              "Criticality and Neuronal Avalanches", "Where Next"]),
        ],
        "appendices": ["Mathematical Toolkit", "The Code", "Notation and Reading List"],
        "first_chapter": 0,
        "colors": {"cloth": "#2b2338", "ink": "#e6bd8e", "tint": "#17131e", "fg": "#ecd9c0",
                   "paper": "#efe9ec", "text": "#221a2e", "accent": "#80502c"},
    },
]
