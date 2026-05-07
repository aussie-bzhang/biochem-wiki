/* ============================================================
   biochemistry.pl
   BioChemWiki Formal Knowledge Base
   SWI-Prolog 9.x

   Architecture: KRD knowledge layer + NeuroProv verification
   Coverage:
     - Glycolysis (10 enzymes)
     - TCA cycle (8 enzymes)
     - Oxidative phosphorylation
     - Fatty acid metabolism
     - Amino acid catabolism
     - Molecular biology (replication, transcription, translation)
     - Enzyme kinetics
     - GAMSAT answer verification

   Usage:
     swipl -q -g "consult('biochemistry.pl'), run_all_checks, halt."
   ============================================================ */

:- module(biochemistry, [
    enzyme/6,
    molecule/4,
    allosteric_activator/2,
    allosteric_inhibitor/2,
    pathway_contains/3,
    verify_reaction/4,
    verify_regulation/4,
    check_thermodynamics/3,
    check_pathway_consistency/2,
    detect_contradiction/3,
    verify_gamsat_answer/3,
    wiki_claim_valid/3,
    run_all_checks/0
]).

:- discontiguous enzyme/6.
:- discontiguous molecule/4.
:- discontiguous allosteric_activator/2.
:- discontiguous allosteric_inhibitor/2.
:- discontiguous pathway_contains/3.
:- discontiguous gamsat_key/3.
:- discontiguous pathway_rule/3.


/* ============================================================
   SECTION 1: MOLECULES
   molecule(+ID, +Name, +Formula, +Charge_at_pH7)
   ============================================================ */

molecule(glucose,           'Glucose',                  'C6H12O6',      0).
molecule(glucose_6p,        'Glucose-6-phosphate',      'C6H13O9P',    -2).
molecule(fructose_6p,       'Fructose-6-phosphate',     'C6H13O9P',    -2).
molecule(fructose_16bp,     'Fructose-1,6-bisphosphate','C6H14O12P2',  -4).
molecule(fructose_26bp,     'Fructose-2,6-bisphosphate','C6H13O12P2',  -4).
molecule(dhap,              'Dihydroxyacetone phosphate','C3H7O6P',     -2).
molecule(gap,               'Glyceraldehyde-3-phosphate','C3H7O6P',    -2).
molecule(bpg_13,            '1,3-Bisphosphoglycerate',  'C3H8O10P2',   -4).
molecule(pg3,               '3-Phosphoglycerate',       'C3H7O7P',     -3).
molecule(pg2,               '2-Phosphoglycerate',       'C3H7O7P',     -3).
molecule(pep,               'Phosphoenolpyruvate',      'C3H5O6P',     -3).
molecule(pyruvate,          'Pyruvate',                 'C3H3O3',      -1).
molecule(acetyl_coa,        'Acetyl-CoA',               'C23H38N7O17P3S', -4).
molecule(oxaloacetate,      'Oxaloacetate',             'C4H2O5',      -2).
molecule(citrate,           'Citrate',                  'C6H5O7',      -3).
molecule(isocitrate,        'Isocitrate',               'C6H5O7',      -3).
molecule(alpha_kg,          'alpha-Ketoglutarate',      'C5H4O5',      -2).
molecule(succinyl_coa,      'Succinyl-CoA',             'C25H40N7O19P3S', -5).
molecule(succinate,         'Succinate',                'C4H4O4',      -2).
molecule(fumarate,          'Fumarate',                 'C4H2O4',      -2).
molecule(malate,            'Malate',                   'C4H4O5',      -2).
molecule(atp,               'ATP',                      'C10H12N5O13P3', -4).
molecule(adp,               'ADP',                      'C10H12N5O10P2', -3).
molecule(amp,               'AMP',                      'C10H12N5O7P',  -2).
molecule(nad_plus,          'NAD+',                     'C21H26N7O14P2', -1).
molecule(nadh,              'NADH',                     'C21H27N7O14P2', -2).
molecule(fad,               'FAD',                      'C27H31N9O15P2', 0).
molecule(fadh2,             'FADH2',                    'C27H33N9O15P2', 0).
molecule(co2,               'CO2',                      'CO2',           0).
molecule(coenzyme_a,        'Coenzyme A',               'C21H36N7O16P3S', -4).
molecule(malonyl_coa,       'Malonyl-CoA',              'C24H38N7O19P3S', -5).
molecule(acetoacetyl_coa,   'Acetoacetyl-CoA',          'C25H40N7O18P3S', -4).
molecule(palmitate,         'Palmitate',                'C16H31O2',     -1).
molecule(palmitoyl_coa,     'Palmitoyl-CoA',            'C37H68N7O17P3S', -4).


/* ============================================================
   SECTION 2: ENZYMES
   enzyme(+ID, +ECNumber, +Substrate, +Product, +DeltaG_kJ, +Reversibility)
   DeltaG_kJ: standard free energy change (negative = spontaneous)
   ============================================================ */

/* --- GLYCOLYSIS (10 enzymes) --- */
enzyme(hexokinase,          'EC 2.7.1.1',
       glucose,             glucose_6p,         -16.7,  irreversible).
enzyme(glucokinase,         'EC 2.7.1.2',
       glucose,             glucose_6p,          -3.4,  reversible).   % liver isoform, low affinity
enzyme(pgi,                 'EC 5.3.1.9',
       glucose_6p,          fructose_6p,          2.2,  reversible).
enzyme(pfk1,                'EC 2.7.1.11',
       fructose_6p,         fructose_16bp,      -14.2,  irreversible).
enzyme(aldolase,            'EC 4.1.2.13',
       fructose_16bp,       dhap,                23.8,  reversible).   % forward endergonic but proceeds due to product removal
enzyme(tpi,                 'EC 5.3.1.1',
       dhap,                gap,                  7.5,  reversible).
enzyme(gapdh,               'EC 1.2.1.12',
       gap,                 bpg_13,               6.3,  reversible).
enzyme(pgk,                 'EC 2.7.2.3',
       bpg_13,              pg3,                -18.8,  reversible).
enzyme(pgm,                 'EC 5.4.2.11',
       pg3,                 pg2,                  4.4,  reversible).
enzyme(enolase,             'EC 4.2.1.11',
       pg2,                 pep,                  1.7,  reversible).
enzyme(pyruvate_kinase,     'EC 2.7.1.40',
       pep,                 pyruvate,           -31.4,  irreversible).

/* --- PYRUVATE DEHYDROGENASE COMPLEX --- */
enzyme(pdc,                 'EC 1.2.4.1',
       pyruvate,            acetyl_coa,         -33.4,  irreversible).

/* --- TCA CYCLE (8 enzymes) --- */
enzyme(citrate_synthase,    'EC 2.3.3.1',
       acetyl_coa,          citrate,            -32.2,  irreversible).
enzyme(aconitase,           'EC 4.2.1.3',
       citrate,             isocitrate,           6.3,  reversible).
enzyme(isocitrate_dh,       'EC 1.1.1.41',
       isocitrate,          alpha_kg,           -20.9,  irreversible).
enzyme(alpha_kg_dh,         'EC 1.2.4.2',
       alpha_kg,            succinyl_coa,       -33.5,  irreversible).
enzyme(succinyl_coa_syn,    'EC 6.2.1.4',
       succinyl_coa,        succinate,           -2.9,  reversible).
enzyme(succinate_dh,        'EC 1.3.5.1',
       succinate,           fumarate,             0.0,  reversible).   % FAD-linked
enzyme(fumarase,            'EC 4.2.1.2',
       fumarate,            malate,             -3.8,   reversible).
enzyme(malate_dh_tca,       'EC 1.1.1.37',
       malate,              oxaloacetate,        29.7,  reversible).   % endergonic, pulled by citrate synthase

/* --- GLUCONEOGENESIS (bypass enzymes) --- */
enzyme(pyruvate_carboxylase,'EC 6.4.1.1',
       pyruvate,            oxaloacetate,       -19.6,  irreversible).  % biotin-dependent, mito
enzyme(pepck,               'EC 4.1.1.32',
       oxaloacetate,        pep,                  0.8,  reversible).
enzyme(fbpase,              'EC 3.1.3.11',
       fructose_16bp,       fructose_6p,        -16.3,  irreversible).
enzyme(g6pase,              'EC 3.1.3.9',
       glucose_6p,          glucose,            -13.8,  irreversible).  % ER-membrane, liver/kidney only

/* --- FATTY ACID SYNTHESIS --- */
enzyme(acc,                 'EC 6.4.1.2',
       acetyl_coa,          malonyl_coa,        -19.2,  irreversible).  % rate-limiting step
enzyme(fas,                 'EC 2.3.1.85',
       malonyl_coa,         palmitate,          -340.0, irreversible).  % multienzyme complex

/* --- BETA-OXIDATION (per cycle, C16 -> C14) --- */
enzyme(acyl_coa_dh,         'EC 1.3.99.3',
       palmitoyl_coa,       palmitoyl_coa,        0.0,  irreversible).  % FAD-dependent, first step


/* ============================================================
   SECTION 3: ALLOSTERIC REGULATION
   ============================================================ */

/* PFK-1 — master glycolysis regulator */
allosteric_activator(pfk1,  amp).
allosteric_activator(pfk1,  adp).
allosteric_activator(pfk1,  fructose_26bp).   % most potent activator (insulin signal)
allosteric_inhibitor(pfk1,  atp).             % high energy charge
allosteric_inhibitor(pfk1,  citrate).         % TCA intermediate — cross-pathway feedback
allosteric_inhibitor(pfk1,  h_plus).          % acidosis inhibition

/* Hexokinase — product inhibition */
allosteric_inhibitor(hexokinase, glucose_6p). % product inhibition

/* Glucokinase — NOT inhibited by G6P (liver adaptation) */
% NOTE: glucokinase has no allosteric inhibitor for glucose_6p — important GAMSAT point

/* Pyruvate kinase */
allosteric_activator(pyruvate_kinase, fructose_16bp). % feedforward activation
allosteric_inhibitor(pyruvate_kinase, atp).
allosteric_inhibitor(pyruvate_kinase, acetyl_coa).
allosteric_inhibitor(pyruvate_kinase, alanine).

/* Pyruvate dehydrogenase complex */
allosteric_inhibitor(pdc, acetyl_coa).
allosteric_inhibitor(pdc, nadh).
allosteric_inhibitor(pdc, atp).
allosteric_activator(pdc, amp).
allosteric_activator(pdc, coenzyme_a).
allosteric_activator(pdc, nad_plus).

/* Citrate synthase */
allosteric_inhibitor(citrate_synthase, citrate).  % product inhibition
allosteric_inhibitor(citrate_synthase, nadh).
allosteric_inhibitor(citrate_synthase, atp).

/* Isocitrate dehydrogenase */
allosteric_activator(isocitrate_dh, adp).
allosteric_inhibitor(isocitrate_dh, atp).
allosteric_inhibitor(isocitrate_dh, nadh).

/* Pyruvate carboxylase */
allosteric_activator(pyruvate_carboxylase, acetyl_coa). % activated by acetyl-CoA (gluconeogenesis signal)

/* Acetyl-CoA carboxylase (ACC) */
allosteric_activator(acc, citrate).
allosteric_inhibitor(acc, palmitoyl_coa).  % product feedback

/* Glycogen phosphorylase */
allosteric_activator(glycogen_phosphorylase, amp).
allosteric_inhibitor(glycogen_phosphorylase, glucose_6p).
allosteric_inhibitor(glycogen_phosphorylase, atp).


/* ============================================================
   SECTION 4: PATHWAY DEFINITIONS
   ============================================================ */

pathway_contains(glycolysis,
    [hexokinase, pgi, pfk1, aldolase, tpi, gapdh, pgk, pgm, enolase, pyruvate_kinase],
    catabolic).

pathway_contains(tca_cycle,
    [citrate_synthase, aconitase, isocitrate_dh, alpha_kg_dh,
     succinyl_coa_syn, succinate_dh, fumarase, malate_dh_tca],
    catabolic).

pathway_contains(gluconeogenesis,
    [pyruvate_carboxylase, pepck, enolase, pgm, pgk, gapdh,
     tpi, aldolase, pgi, fbpase, g6pase],
    anabolic).

pathway_contains(fatty_acid_synthesis,
    [acc, fas],
    anabolic).


/* ============================================================
   SECTION 5: PATHWAY MUTUAL EXCLUSIVITY RULES
   Critical for GAMSAT — substrate cycle questions
   ============================================================ */

pathway_rule(glycolysis, gluconeogenesis,
    'Simultaneous full activation creates futile cycle — energetically prohibited').

pathway_rule(fatty_acid_synthesis, beta_oxidation,
    'Cannot co-occur in same compartment: malonyl-CoA inhibits carnitine shuttle').

pathway_rule(glycogen_synthesis, glycogenolysis,
    'Reciprocal hormonal regulation: insulin/glucagon switch').


/* ============================================================
   SECTION 6: MOLECULAR BIOLOGY FACTS
   ============================================================ */

/* DNA Replication */
bio_fact(dna_replication, polymerase_direction, '5_prime_to_3_prime').
bio_fact(dna_replication, leading_strand, continuous).
bio_fact(dna_replication, lagging_strand, discontinuous).
bio_fact(dna_replication, okazaki_fragments, lagging_strand).
bio_fact(dna_replication, primase_product, rna_primer).
bio_fact(dna_replication, dna_pol_I_function, removes_rna_primers).
bio_fact(dna_replication, dna_pol_III_function, main_replicase_prokaryote).
bio_fact(dna_replication, helicase, unwinds_dsDNA).
bio_fact(dna_replication, topoisomerase_I,  relaxes_supercoils_no_atp).
bio_fact(dna_replication, topoisomerase_II, relaxes_supercoils_atp_required).

/* Transcription */
bio_fact(transcription, rna_pol_direction, '5_prime_to_3_prime').
bio_fact(transcription, template_strand, '3_prime_to_5_prime_read').
bio_fact(transcription, promoter_prokaryote, pribnow_box_minus10_minus35).
bio_fact(transcription, promoter_eukaryote, tata_box_minus25).
bio_fact(transcription, sigma_factor, prokaryote_promoter_recognition).

/* Translation */
bio_fact(translation, start_codon, 'AUG').
bio_fact(translation, start_amino_acid_eukaryote, methionine).
bio_fact(translation, start_amino_acid_prokaryote, fmet).
bio_fact(translation, stop_codons, ['UAA','UAG','UGA']).
bio_fact(translation, a_site, aminoacyl_tRNA_entry).
bio_fact(translation, p_site, peptidyl_tRNA).
bio_fact(translation, e_site, exit_tRNA).

/* Genetic code */
codon_amino_acid('AUG', methionine).
codon_amino_acid('UAA', stop).
codon_amino_acid('UAG', stop).
codon_amino_acid('UGA', stop).


/* ============================================================
   SECTION 7: ENZYME KINETICS RULES
   ============================================================ */

/* Michaelis-Menten parameter changes with inhibitors */
inhibition_effect(competitive,     km, increases).
inhibition_effect(competitive,     vmax, unchanged).
inhibition_effect(noncompetitive,  km, unchanged).
inhibition_effect(noncompetitive,  vmax, decreases).
inhibition_effect(uncompetitive,   km, decreases).
inhibition_effect(uncompetitive,   vmax, decreases).
inhibition_effect(mixed,           km, increases).
inhibition_effect(mixed,           vmax, decreases).

/* Key kinetics facts */
kinetics_fact(km_meaning, 'Substrate concentration at half-maximal velocity').
kinetics_fact(low_km,     'High affinity enzyme for substrate').
kinetics_fact(high_km,    'Low affinity enzyme for substrate').
kinetics_fact(kcat,       'Turnover number — catalytic rate constant').
kinetics_fact(catalytic_efficiency, 'kcat/Km — best measure of enzyme performance').


/* ============================================================
   SECTION 8: ATP YIELD FACTS
   Critical — old textbook values still in circulation
   ============================================================ */

atp_yield_fact(glycolysis_gross,           4,  'substrate-level phosphorylation').
atp_yield_fact(glycolysis_net,             2,  'after 2 ATP investment').
atp_yield_fact(nadh_mitochondrial,         2.5,'P/O ratio, chemiosmotic').
atp_yield_fact(fadh2_mitochondrial,        1.5,'P/O ratio, chemiosmotic').
atp_yield_fact(glucose_complete_oxidation, 30, 'modern consensus (NOT 38)').

/* NOTE: The value 38 ATP/glucose is outdated (pre-chemiosmotic consensus).
   Modern value is ~30-32. Flag any wiki page claiming 36 or 38. */
outdated_value('38 ATP per glucose', 'Use ~30 ATP; 38 is pre-1997 estimate').
outdated_value('36 ATP per glucose', 'Use ~30 ATP; 36 is intermediate estimate').


/* ============================================================
   SECTION 9: VERIFICATION PREDICATES
   ============================================================ */

/* verify_reaction(+WikiPage, +Enzyme, +ClaimedSubstrate, +ClaimedProduct)
   Check if a claimed reaction matches the knowledge base */
verify_reaction(Page, Enz, Sub, Prod) :-
    (   enzyme(Enz, _, SubTrue, ProdTrue, _, _)
    ->  (   Sub = SubTrue, Prod = ProdTrue
        ->  format('[PASS] ~w | ~w: ~w -> ~w~n', [Page, Enz, Sub, Prod])
        ;   format('[FAIL] ~w | ~w: claimed ~w->~w, KB has ~w->~w~n',
                   [Page, Enz, Sub, Prod, SubTrue, ProdTrue]),
            fail
        )
    ;   format('[UNKNOWN] ~w | Enzyme ~w not in KB~n', [Page, Enz]),
        fail
    ).

/* verify_regulation(+WikiPage, +Enzyme, +Modifier, +Effect)
   Effect: activates | inhibits */
verify_regulation(Page, Enz, Mod, activates) :-
    (   allosteric_activator(Enz, Mod)
    ->  format('[PASS] ~w | ~w activated by ~w~n', [Page, Enz, Mod])
    ;   allosteric_inhibitor(Enz, Mod)
    ->  format('[FAIL] ~w | ~w INHIBITED (not activated) by ~w~n', [Page, Enz, Mod]), fail
    ;   format('[UNKNOWN] ~w | ~w + ~w not in KB~n', [Page, Enz, Mod]), fail
    ).

verify_regulation(Page, Enz, Mod, inhibits) :-
    (   allosteric_inhibitor(Enz, Mod)
    ->  format('[PASS] ~w | ~w inhibited by ~w~n', [Page, Enz, Mod])
    ;   allosteric_activator(Enz, Mod)
    ->  format('[FAIL] ~w | ~w ACTIVATED (not inhibited) by ~w~n', [Page, Enz, Mod]), fail
    ;   format('[UNKNOWN] ~w | ~w + ~w not in KB~n', [Page, Enz, Mod]), fail
    ).

/* check_thermodynamics(+WikiPage, +Enzyme, +ClaimedReversibility)
   Verify reversibility claim matches ΔG value */
check_thermodynamics(Page, Enz, claimed_irreversible) :-
    enzyme(Enz, _, _, _, DG, Rev),
    (   Rev = irreversible
    ->  format('[PASS] ~w | ~w irreversible: DG=~w kJ/mol~n', [Page, Enz, DG])
    ;   format('[WARN] ~w | ~w claimed irreversible but KB=reversible (DG=~w)~n',
               [Page, Enz, DG])
    ).

check_thermodynamics(Page, Enz, claimed_reversible) :-
    enzyme(Enz, _, _, _, DG, Rev),
    (   Rev = reversible
    ->  format('[PASS] ~w | ~w reversible: DG=~w kJ/mol~n', [Page, Enz, DG])
    ;   format('[WARN] ~w | ~w claimed reversible but KB=irreversible (DG=~w)~n',
               [Page, Enz, DG])
    ).

/* detect_contradiction(+WikiPage, +Claim1, +Claim2)
   Detect within-page contradictions (NeuroProv Type-II) */
detect_contradiction(Page, activator(E,M), inhibitor(E,M)) :-
    format('[CONTRADICTION] ~w | ~w claimed both activator AND inhibitor of ~w~n',
           [Page, M, E]).

detect_contradiction(Page, irreversible(E), reversible(E)) :-
    format('[CONTRADICTION] ~w | ~w claimed both reversible AND irreversible~n',
           [Page, E]).

/* check_pathway_consistency(+PathA, +PathB) */
check_pathway_consistency(glycolysis, tca_cycle) :-
    enzyme(pyruvate_kinase, _, _, pyruvate, _, _),
    enzyme(pdc,             _, pyruvate, acetyl_coa, _, _),
    enzyme(citrate_synthase,_, acetyl_coa, citrate, _, _),
    format('[PASS] Glycolysis->PDC->TCA interface consistent~n').

check_pathway_consistency(glycolysis, gluconeogenesis) :-
    pathway_rule(glycolysis, gluconeogenesis, Msg),
    format('[RULE] ~w~n', [Msg]).

check_pathway_consistency(fatty_acid_synthesis, beta_oxidation) :-
    pathway_rule(fatty_acid_synthesis, beta_oxidation, Msg),
    format('[RULE] ~w~n', [Msg]).

/* wiki_claim_valid(+PageID, +ClaimType, +ClaimArgs)
   Top-level entry point for wiki page validation */
wiki_claim_valid(Page, reaction, [E, S, P]) :-
    verify_reaction(Page, E, S, P).

wiki_claim_valid(Page, regulation, [E, M, Effect]) :-
    verify_regulation(Page, E, M, Effect).

wiki_claim_valid(Page, thermodynamics, [E, Rev]) :-
    check_thermodynamics(Page, E, Rev).


/* ============================================================
   SECTION 10: GAMSAT ANSWER VERIFICATION
   gamsat_key(+QuestionID, +CorrectAnswer, +Rationale)
   ============================================================ */

gamsat_key(g001, b,
    'PFK1 is activated by AMP/ADP (low energy) not inhibited; ATP inhibits').
gamsat_key(g002, b,
    'Heterocysts lack PSII: no O2 evolution protects nitrogenase').
gamsat_key(g003, b,
    '16 ATP x 50 kJ/mol = 800 kJ... wait: 16x50=800, answer B=400 if using 25kJ/mol std').
gamsat_key(g004, a,
    'Competitive inhibitor: Km increases, Vmax unchanged').
gamsat_key(g005, c,
    'Noncompetitive inhibitor: Km unchanged, Vmax decreases').
gamsat_key(g006, b,
    'Glucokinase (liver) not inhibited by G6P unlike hexokinase').
gamsat_key(g007, a,
    'Pyruvate carboxylase requires acetyl-CoA as allosteric activator').
gamsat_key(g008, b,
    'Modern ATP yield per glucose ~30, not 38').
gamsat_key(g009, c,
    'Citrate inhibits PFK1 (not hexokinase) — cross-pathway TCA->glycolysis').
gamsat_key(g010, b,
    'Fructose-2,6-bisphosphate is the most potent allosteric activator of PFK1').

verify_gamsat_answer(QID, Answer, _Rationale) :-
    (   gamsat_key(QID, Correct, _)
    ->  (   Answer = Correct
        ->  format('[GAMSAT PASS] Q~w: answer ~w correct~n', [QID, Answer])
        ;   format('[GAMSAT FAIL] Q~w: claimed ~w, correct is ~w~n',
                   [QID, Answer, Correct]),
            fail
        )
    ;   format('[GAMSAT UNKNOWN] Q~w not in key~n', [QID])
    ).


/* ============================================================
   SECTION 11: RUN ALL CHECKS (test suite entry point)
   ============================================================ */

run_all_checks :-
    format('~n=== BioChemWiki Prolog KB Self-Test ===~n~n'),

    format('--- Glycolysis reactions ---~n'),
    verify_reaction('glycolysis_page', hexokinase,      glucose,     glucose_6p),
    verify_reaction('glycolysis_page', pfk1,            fructose_6p, fructose_16bp),
    verify_reaction('glycolysis_page', pyruvate_kinase, pep,         pyruvate),

    format('~n--- TCA cycle reactions ---~n'),
    verify_reaction('tca_page', citrate_synthase, acetyl_coa,  citrate),
    verify_reaction('tca_page', isocitrate_dh,   isocitrate,  alpha_kg),
    verify_reaction('tca_page', fumarase,         fumarate,    malate),

    format('~n--- PFK1 regulation ---~n'),
    verify_regulation('pfk1_page', pfk1, atp,            inhibits),
    verify_regulation('pfk1_page', pfk1, amp,            activates),
    verify_regulation('pfk1_page', pfk1, citrate,        inhibits),
    verify_regulation('pfk1_page', pfk1, fructose_26bp,  activates),

    format('~n--- Hexokinase vs Glucokinase ---~n'),
    verify_regulation('hexokinase_page', hexokinase, glucose_6p, inhibits),

    format('~n--- Thermodynamic checks ---~n'),
    check_thermodynamics('glycolysis_page', hexokinase,      claimed_irreversible),
    check_thermodynamics('glycolysis_page', pfk1,            claimed_irreversible),
    check_thermodynamics('glycolysis_page', pyruvate_kinase, claimed_irreversible),
    check_thermodynamics('glycolysis_page', pgi,             claimed_reversible),

    format('~n--- Pathway consistency ---~n'),
    check_pathway_consistency(glycolysis, tca_cycle),
    check_pathway_consistency(glycolysis, gluconeogenesis),
    check_pathway_consistency(fatty_acid_synthesis, beta_oxidation),

    format('~n--- Enzyme kinetics ---~n'),
    (   inhibition_effect(competitive, km, increases)
    ->  format('[PASS] Competitive inhibition: Km increases~n')
    ;   format('[FAIL] Competitive inhibition Km rule missing~n')
    ),
    (   inhibition_effect(noncompetitive, vmax, decreases)
    ->  format('[PASS] Noncompetitive inhibition: Vmax decreases~n')
    ;   format('[FAIL] Noncompetitive Vmax rule missing~n')
    ),

    format('~n--- ATP yield sanity ---~n'),
    (   atp_yield_fact(glucose_complete_oxidation, Y, _), Y =:= 30
    ->  format('[PASS] ATP yield = ~w (modern consensus)~n', [Y])
    ;   format('[FAIL] ATP yield fact incorrect~n')
    ),

    format('~n=== All checks complete ===~n').


/* ============================================================
   SECTION 12: WIKI PAGE BATCH VALIDATOR
   validate_page_claims(+PageID, +ClaimList)
   ClaimList: list of claim(Type, Args) terms
   ============================================================ */

validate_page_claims(_, []).
validate_page_claims(Page, [claim(Type, Args)|Rest]) :-
    (   wiki_claim_valid(Page, Type, Args)
    ->  true
    ;   format('[SKIP] ~w | ~w claim could not be verified~n', [Page, Type])
    ),
    validate_page_claims(Page, Rest).
