"""Final report (short form): same look as the mid-sem report, one page per idea, every inference stated once.
Run: .venv/Scripts/python -X utf8 src/build_site_report.py  ->  report/Shadow_Squad_Final_Report.pdf
Screenshots in report/site/ come from the live site (headless Edge); figures from outputs/figs."""
import os
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, CondPageBreak, Frame, Image, KeepTogether, NextPageTemplate, PageBreak, PageTemplate, Paragraph, Spacer, Table

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE, REPO = 'https://shadowstrikers.vercel.app', 'https://github.com/Barath-BDK/shadow-squad'
GREEN, GOLD, CREAM, TAN, RULE, INK, INK2 = (colors.HexColor(c) for c in ('#1f4e3d', '#d9962b', '#f5f1e8', '#fbf1de', '#ddd8cc', '#22313a', '#52514e'))
for n in ('Bold', 'Medium', 'Light', 'SemiBold'): pdfmetrics.registerFont(TTFont(f'Poppins-{n}', f'{ROOT}/report/fonts/Poppins-{n}.ttf'))
# Carlito (the mid-sem body font) is metric-identical to Calibri, which Windows ships
for n, f in (('Body', 'calibri'), ('Body-Bold', 'calibrib'), ('Body-Italic', 'calibrii'), ('Body-BoldItalic', 'calibriz')): pdfmetrics.registerFont(TTFont(n, f'C:/Windows/Fonts/{f}.ttf'))
pdfmetrics.registerFontFamily('Body', normal='Body', bold='Body-Bold', italic='Body-Italic', boldItalic='Body-BoldItalic')
TEAM = [('Chris Jason', 'CS23B1012'), ('Nishaanth Bhaskhar', 'CS23I1002'), ('Barath Dharshan', 'CS23I1005'), ('Sooraj Swaminathan', 'CS23I1006')]
W, H = A4; LM = 20 * mm; CW = W - 2 * LM
ST = lambda name, **k: ParagraphStyle(name, **{'fontName': 'Body', 'fontSize': 10.2, 'leading': 14.2, 'textColor': INK, **k})
BODY, CAP, BUL = ST('b', spaceAfter=6), ST('c', fontSize=8.6, leading=11, textColor=INK2, fontName='Body-Italic', spaceAfter=9), ST('bl', fontSize=10, leading=13.4, leftIndent=11, bulletIndent=2, spaceAfter=3)
H1, H2, TAG, CELL, CELLB, HEAD = (ST('h1', fontName='Poppins-Bold', fontSize=14, leading=18, textColor=GREEN), ST('h2', fontName='Poppins-Medium', fontSize=11.2, leading=15, textColor=GREEN, spaceBefore=6, spaceAfter=4, keepWithNext=1),
                                  ST('tag', fontName='Body-Bold', fontSize=7.8, leading=9, textColor=colors.HexColor('#8a5a0c'), alignment=1), ST('cell', fontSize=8.8, leading=11), ST('cellb', fontSize=8.8, leading=11, fontName='Body-Bold'), ST('head', fontSize=8.8, leading=11, fontName='Body-Bold', textColor=colors.white))
P = lambda t, s=BODY: Paragraph(t, s)
link = lambda u: f'<link href="{u}" color="#1f4e3d"><u>{u}</u></link>'
def bullets(items): return [Paragraph(t, BUL, bulletText='•') for t in items]
def section(num, title, tag):
    t = Table([[Paragraph(f'<font color="#d9962b">{num}</font>&nbsp;&nbsp;{title}', H1), Table([[Paragraph(tag, TAG)]], colWidths=[52 * mm], style=[('BACKGROUND', (0, 0), (-1, -1), TAN), ('BOX', (0, 0), (-1, -1), 0.7, GOLD), ('ROUNDEDCORNERS', [5, 5, 5, 5]), ('TOPPADDING', (0, 0), (-1, -1), 2.5), ('BOTTOMPADDING', (0, 0), (-1, -1), 3.5)])]],
              colWidths=[CW - 54 * mm, 54 * mm], style=[('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LINEBELOW', (0, 0), (-1, -1), 1.6, GREEN), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0), ('BOTTOMPADDING', (0, 0), (-1, -1), 5)])
    return [CondPageBreak(60 * mm), Spacer(1, 8), t, Spacer(1, 7)]
def box(title, text):
    return [Table([[[Paragraph(title.upper(), ST('bt', fontSize=9, leading=11, textColor=colors.HexColor('#8a5a0c'), fontName='Body-Bold', spaceAfter=2)), Paragraph(text, ST('bx', fontSize=10, leading=13.8))]]], colWidths=[CW],
                  style=[('BACKGROUND', (0, 0), (-1, -1), TAN), ('LINEBEFORE', (0, 0), (0, -1), 2.6, GOLD), ('LEFTPADDING', (0, 0), (-1, -1), 9), ('RIGHTPADDING', (0, 0), (-1, -1), 9), ('TOPPADDING', (0, 0), (-1, -1), 6), ('BOTTOMPADDING', (0, 0), (-1, -1), 7)]), Spacer(1, 8)]
def tiles(items):
    cells = [[Paragraph(f'<font name="Poppins-Bold" size="16.5" color="#1f4e3d">{a}</font>', ST('tn', leading=20)), Paragraph(t, ST('tl', fontSize=8.8, leading=11))] for a, t in items]; k = len(items)
    return [Table([cells], colWidths=[CW / k] * k, style=[('BACKGROUND', (0, 0), (-1, -1), CREAM), ('LINEABOVE', (0, 0), (-1, 0), 1.6, GREEN), ('LINEAFTER', (0, 0), (-2, -1), 2.5, colors.white), ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('TOPPADDING', (0, 0), (-1, -1), 6), ('BOTTOMPADDING', (0, 0), (-1, -1), 8), ('LEFTPADDING', (0, 0), (-1, -1), 7), ('RIGHTPADDING', (0, 0), (-1, -1), 6)]), Spacer(1, 6)]
TABN, FIGN = [0], [0]
def table(rows, widths, cap, bold_rows=()):
    TABN[0] += 1
    data = [[Paragraph(str(c), HEAD) for c in rows[0]]] + [[Paragraph(str(c), CELLB if i in bold_rows else CELL) for c in r] for i, r in enumerate(rows[1:])]
    sty = [('BACKGROUND', (0, 0), (-1, 0), GREEN), ('LINEBELOW', (0, 1), (-1, -1), 0.5, RULE), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('TOPPADDING', (0, 0), (-1, -1), 3.5), ('BOTTOMPADDING', (0, 0), (-1, -1), 4.5), ('LEFTPADDING', (0, 0), (-1, -1), 5), ('RIGHTPADDING', (0, 0), (-1, -1), 4)]
    sty += [('BACKGROUND', (0, i), (-1, i), CREAM) for i in range(2, len(data), 2)]
    return [KeepTogether([Table(data, colWidths=[w * mm for w in widths], style=sty, repeatRows=1), Spacer(1, 3), Paragraph(f'Table {TABN[0]}. {cap}', CAP)])]
def img(path, w):
    iw, ih = PILImage.open(path).size; return Image(path, width=w, height=w * ih / iw)
def fig(path, cap, w=1.0, border=False):
    FIGN[0] += 1; path = path if os.path.isabs(path) else f'{ROOT}/{path}'; im = img(path, CW * w)
    if border: im = Table([[im]], style=[('BOX', (0, 0), (-1, -1), 0.6, RULE), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0), ('TOPPADDING', (0, 0), (-1, -1), 0), ('BOTTOMPADDING', (0, 0), (-1, -1), 0)])
    return [KeepTogether([im, Spacer(1, 3), Paragraph(f'Figure {FIGN[0]}. {cap}', CAP)])]
def pair(a, b, cap, ratio=(0.5, 0.5)):
    FIGN[0] += 1; g = 4 * mm; wa, wb = (CW - g) * ratio[0], (CW - g) * ratio[1]
    t = Table([[img(f'{ROOT}/{a}', wa), '', img(f'{ROOT}/{b}', wb)]], colWidths=[wa, g, wb], style=[('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0), ('BOX', (0, 0), (0, 0), 0.6, RULE), ('BOX', (2, 0), (2, 0), 0.6, RULE)])
    return [KeepTogether([t, Spacer(1, 3), Paragraph(f'Figure {FIGN[0]}. {cap}', CAP)])]
SH = lambda n: f'report/site/{n}.png'

S = []
# ---------------- 1 ----------------
S += section('1', 'The question and the answer', 'SUMMARY')
S += [P("<b>Question.</b> When an elite club in Europe's top five leagues loses a starter, which player will it sign to replace him? A scout's shortlist is the output: for every starter, the 25 most likely replacements from about 230 candidates, with the reasons.")]
S += [P('<b>Answer.</b> A learning-to-rank engine that combines playing profile, age curve, market value and, above all, the transfer-market habits of the buying club. Tested only on windows it never saw, it beats every simple rule a scout might use, and it held up on a summer that happened after the data was frozen.')]
S += tiles([('30%', 'of real signings in the live engine\'s top 10 over 835 unseen windows (best simple rule 8%)'), ('8 / 22', 'summer-2026 signings in the top 10; ranking by market value found 0'),
            ('40%', 'top-10 recall of engine v2, the ranker blended with market value and hazard'), ('Live', 'every result is browsable on our hosted website')])
S += box('Hosted website and code', f'We built and deployed the whole project as a public website. Every club, starter and shortlist in this report can be opened there.<br/><b>Website:</b> {link(SITE)}<br/><b>Source code:</b> {link(REPO)}')

# ---------------- 2 ----------------
S += section('2', 'Data and pipeline', 'PHASES 1 TO 2')
S += table([['Source', 'What it gives', 'Size'],
            ['FBref (2017-18 to 2021-22)', 'Detailed per-90 playing statistics, 16 style metrics', '18,243 player-seasons'],
            ['Understat (2014-15 to 2025-26)', 'Minutes, xG, xA, shots, key passes: the live engine\'s statistics', '17,672 player-seasons'],
            ['Transfermarkt', 'Clubs, transfers with fees, market values, positions, contracts', '166,335 clean transfers'],
            ['Club and league tables', 'Club strength, elite flag, league of every season', '149 clubs mapped']],
           [48, 82, 40], 'The four sources. Players are linked across sources by name, birth date and club; 98.3% of FBref rows and at least 95% of Understat rows (98-100% from 2015-16) find a Transfermarkt id.')
S += [P('<b>Pipeline.</b> Raw files are cleaned with PySpark into a parquet lake. A <i>window</i> is one club, one position, one summer; its candidate pool is every player of that position in the five leagues (about 228). The label is the player the club actually signed. All evaluation is <b>walk-forward</b>: the engine is trained on seasons before the test season only.')]
S += bullets(['<b>Inference.</b> Only 24% of all signings come from inside our candidate pool; the rest are from outside the five leagues or below 900 minutes. The engine is therefore judged on what it can see, and recall is reported per window, not per signing.',
              '1,529 club-position windows hold 1,717 signings; a random list of 10 would contain the signing about 4% of the time. That is the floor every method is measured against.'])
S += fig('outputs/figs/p5b_data.png', 'Link rate per season (left) and signings per summer window; 2026 (orange) is kept apart as the final test.', 0.95)

# ---------------- 3 ----------------
S += section('3', 'Course methods and what each taught us', 'PHASES 3 TO 7')
S += [P('Each course topic was used on the real question, kept if it helped the ranking, and dropped if it did not. Negative results are reported as plainly as positive ones.')]
S += table([['Topic', 'Method', 'Result', 'Inference'],
            ['Similarity search', 'LSH (random hyperplanes)', 'Signing recall .873 at a fraction of the comparisons', 'Cheap candidate generation loses little'],
            ['Sequential patterns', 'PrefixSpan on career paths', 'Out-of-time lift 1.10 (p = 5e-6)', 'Career paths repeat, but weakly'],
            ['Clustering', 'Bisecting k-means', '22 archetypes; Cramér\'s V .19 with position', 'Style cuts across the position label'],
            ['Clustering', 'Distributed DBSCAN (Spark)', 'Identical to scikit-learn (ARI 1.0), 7% noise', 'The distributed version is exact'],
            ['Graph mining', 'PageRank on the transfer network', 'AUC .58 for who gets bought', 'Network position is a weak signal'],
            ['Recommenders', 'ALS on club-to-league purchases', 'MRR .633 vs popularity .668', 'Collaborative filtering loses here: dropped'],
            ['Frequent itemsets', 'Pattern match of signing profiles', 'AUC .506', 'No usable pattern: dropped'],
            ['Streaming', 'Mini-batch updates', 'r = .89 with the batch model after 10 batches', 'The model can update in-season'],
            ['Transfer learning', 'Style translation across leagues', 'MAE .4944 vs .4951 untranslated', 'Translation adds nothing'],
            ['Regression', 'Hedonic price model', 'R² .71 on 11,745 valuations; peak value age 20', 'Market value is mostly age, minutes, league'],
            ['Causal inference', 'Matched twins (142 pairs)', 'Effect of a move to an elite club on minutes ≈ 0', 'Elite moves do not cost playing time'],
            ['Optimisation', 'Genetic algorithm vs ILP (squad rebuild)', 'Reaches the optimum in 89% of runs, ratio .9997', 'GA is good enough for the website'],
            ['Survival analysis', 'Discrete-time hazard, Cox', 'AUC .686, c-index .654', 'Departure risk is predictable, moderately'],
            ['Explainability', 'SHAP on the ranker', 'Value gap dominates (.357)', 'Price similarity drives the choice'],
            ['Classification', 'Six classifiers (notebook 07)', 'Linear models top tier, MCC .18', 'Signal is weak and mostly linear']],
           [27, 42, 54, 47], 'One line per method. "Dropped" means it did not improve the walk-forward ranking and is not in the engine.')
S += box('Key inference', 'The transfer market is driven more by <b>who a club already deals with and what a player costs</b> than by how he plays. Every method built on detailed playing style (translation, pattern match, ALS) failed to help; every method built on market history and price helped.')
S += table([['Portfolio of picks (Phase 4b)', 'Mean value change next year', 'Hit rate', 'p vs random'],
            ['Under-priced by the hedonic model', '+176%', '63%', '< .001'], ['Under-priced, fresh valuations only', '+115%', '62%', '< .001'],
            ['Shadow Squad top picks', '+27%', '46%', '.31'], ['Random players', '+22%', '39%', ''], ['Highest market value', '-1%', '39%', '.97']],
           [70, 40, 25, 35], 'Buying the players the price model calls cheap is the one strategy that clearly beats random on value growth; buying the most expensive does not grow value at all.', bold_rows=(0,))

# ---------------- 4 ----------------
S += section('4', 'The ranking engine', 'PHASES 5 AND 7')
S += [P('The engine is a LambdaMART ranker (LightGBM) trained per window. The <b>live engine</b> uses Understat statistics so it can score 2025-26 squads; the full engine uses FBref, which stops in 2022. Features were added one at a time and kept only if walk-forward recall rose.')]
S += fig('outputs/figs/p5b_features.png', 'Feature selection: recall@10 before and after each candidate feature. Market-history features are kept; the minutes trend is dropped.', 0.95)
S += bullets(['<b>Market history beats more statistics.</b> Four transfer-market features lift recall@10 from 12.7% to 30.3%. The biggest is <i>hist_league</i> (18.3% to 25.6%): clubs keep buying from the leagues they already buy from. The minutes trend adds nothing (p = .06) and is dropped.'])
S += fig('outputs/figs/p5b_backtest.png', 'Left: share of real signings found by each method over 835 unseen windows. Right: live engine vs the full FBref engine on the same 821 windows.', 0.98)
S += table([['Method (835 unseen windows)', 'In top 10', 'In top 25', 'Median rank'],
            ['Live engine', '30%', '48%', '28'], ['Closest in market value', '8%', '22%', ''], ['Random list', '5%', '12%', ''], ['Full FBref engine (821 common windows)', '14%', '', '']],
           [80, 30, 30, 30], 'Live engine against simple rules. The gap to the FBref engine is significant (permutation p < .001); the 2024-25 holdout alone gives 31%.', bold_rows=(0,))
S += [P('<b>Engine v2</b> is an equal blend of the ranker with two single scores that did well alone: market value and the move-up hazard. On the 82 replacement windows of the full engine it is the best method.')]
S += table([['Method (82 replacement windows)', 'In top 10', 'In top 25', 'Median rank'],
            ['Engine v2 (blend)', '40%', '72%', '14.25'], ['Highest market value', '37%', '67%', '15.25'], ['Single score: hazard', '39%', '66%', '15'], ['Engine v1 (LambdaMART alone)', '30%', '57%', '20']],
           [80, 30, 30, 30], 'Engine v2. For elite replacements market value is a strong baseline, so the blend matters.', bold_rows=(0,))
S += bullets(['<b>Market value is strong only at the top.</b> Over all 898 signings the engine finds 13.6% in its top 10 against 4.8% for market value. For clubs outside the elite, market value finds <b>none</b> (0% vs 11%), and below the median fee it finds 0.3% vs 12.4%.',
              '<b>The engine is honest about uncertainty.</b> Conformal lists hit their target coverage (93% at a 90% target).'])
S += fig('outputs/figs/p7_engine_v2.png', 'Engine v2 against v1 and the baselines on the same windows.', 0.85)

# ---------------- 5 ----------------
S += section('5', 'A summer the model never saw', 'LIVE TEST')
S += [P('The data was frozen on 31 May 2026 and nothing was tuned afterwards. We then checked the 22 early signings of summer 2026 by elite clubs against the shortlists published before the window.')]
S += fig('outputs/figs/p5b_summer_2026.png', 'Summer 2026. Left: share of signings found at each list length. Right: the engine\'s rank (orange, with the range over ten models) vs the market-value rank (blue) for every signing.', 0.98)
S += bullets(['<b>8 of 22 in the top 10 (36%), 12 in the top 25 (55%).</b> Ranking by market value put none in the top 10. The hit rate matches the backtest, so the backtest was not optimistic.',
              'Best calls: Königsdörffer 1st of 195 for Mainz, Reitz 2nd of 220 for Leipzig. Misses: star moves across leagues (Gordon to Barcelona, 36th) and free transfers of veterans, which history features cannot expect.',
              '<b>Drift.</b> Ten of twelve inputs are stable (PSI under 0.1). The two transfer-history counts drift (1.06 and 0.49) because history grows every year; the ranking still works, but a production version should normalise them per season.'])
S += fig('outputs/figs/p5b_risk.png', 'Departure risk of the 368 current starters (left) and the risk model\'s AUC on each unseen season (right).', 0.95)
S += bullets(['<b>Departure risk is a weak but real signal</b>: AUC .57 to .62 in every unseen season (mean .60). Only 9 of 368 starters are above 50%, mostly players over 33. The website therefore shows risk as a shade, not a verdict.'])

# ---------------- 6 ----------------
S += section('6', 'Squads on a pitch, and goalkeepers', 'NEW THIS ROUND')
S += [P('The engine works in seven positions with no side and no keeper. For display, every player is mapped to one of ten positions (GK, LB, CB, RB, CDM, CM, CAM, LW, ST, RW) from his Transfermarkt label; his own label is kept as an alternative position. Each club gets the formation its squad fills best (4-3-3, 4-2-3-1 or 4-4-2), found with the Hungarian algorithm; a slot no regular fits stays open.')]
S += fig('outputs/figs/p5b_formations.png', 'Six live squads as the website draws them. Fuller circle = more likely to leave; dashed circle = no regular for that slot.', 0.92)
S += bullets(['25 of 32 clubs line up in a 4-3-3, 4 in a 4-2-3-1, 3 in a 4-4-2; all 32 get their real first-choice keeper. 53 of 315 starters play a neighbouring slot, almost all small moves inside midfield.',
              '<b>Keepers get their own model</b>, because our statistics cover outfield play only. A walk-forward logistic ranker on market features puts the real keeper signing in the top 10 33% of the time over 58 unseen signings (most minutes 17%, random 8%). Keeper departure risk has mean AUC .66, but falls to chance in 2024-25, so it is shown as a hint only.',
              'The keeper model is separate: all outfield lists and outfield risks are unchanged (checked on all 190 club files).'])
S += fig('outputs/figs/p5b_keepers.png', 'Keeper replacement ranker against simple rules (left) and keeper risk AUC by season (right).', 0.95)

# ---------------- 7 ----------------
S += section('7', 'The hosted website', 'DEPLOYED')
S += box('We hosted this project', f'The full project is deployed as a public website on Vercel and the code is public on GitHub. Anyone can open any elite club, click any starter and see his shadow list, the reasons, a comparison and a budget rebuild, for the live 2026 squads and for every backtest season.<br/><b>Website:</b> {link(SITE)}<br/><b>Source code:</b> {link(REPO)}')
S += [P('<b>How it is built.</b> A Python export (<i>tools/export_web.py</i>) writes one static JSON file per club and season from the lake; the site is React, TypeScript and Tailwind built with Vite. There is no server: the page loads only the club it shows, so it is fast and free to host. Every state has its own URL, so a shortlist can be shared as a link.')]
S += fig(SH('board_keeper'), 'The board (Liverpool, live 2026). The squad in its formation with departure risk as shading; the selected keeper, Alisson, shows his shadow list from the keeper model with ranges and reasons.', 1.0, border=True)
S += fig(SH('board_outfield'), 'An outfield starter (Arsenal). Each candidate shows his rank range across ten models, price, age and why the engine likes him.', 1.0, border=True)
S += fig(SH('backtest_hit'), 'Backtest mode (Manchester City, 2024). The engine ranked Aït-Nouri, the player City actually signed to replace Rico Lewis, first; the site marks real signings as SIGNED.', 1.0, border=True)
S += pair(SH('compare'), SH('rebuild'), 'Compare view (left): the starter against a candidate on the playing profile and value history. Budget rebuild (right): the genetic algorithm picks replacements for several starters under one budget.')
S += pair(SH('results'), SH('pipeline'), 'Results page (left) with the backtest and live-test charts; pipeline page (right) explaining each stage from raw data to the ranker.')
S += pair(SH('topics'), SH('mobile'), 'Course topics page (left), one card per method with its result; the board on a phone (right).', ratio=(0.68, 0.32))

# ---------------- 8 ----------------
S += section('8', 'Limitations', 'HONEST')
S += bullets(['Only signings from inside the five leagues with 900+ minutes can be found; 76% of all signings come from outside that pool.',
              'No contract dates for past seasons, so free transfers of veterans are invisible to the backtest.',
              'FBref statistics stop in 2022; the live engine runs on the thinner Understat set.',
              'Transfer-history counts drift upwards every season and should be normalised in production.',
              'Summer 2026 has only 22 signings so far, so its intervals are wide.'])
S += section('9', 'Conclusion', 'TAKEAWAY')
S += bullets(['<b>Who a club buys from predicts its next signing better than how players play.</b> Market-history features more than doubled recall; style-based methods added nothing.',
              '<b>The engine beats every simple rule on unseen data</b> (30% vs 8% in the top 10) and <b>held up on a truly new window</b> (8 of 22 in summer 2026, 0 for market value).',
              '<b>Engine v2</b> reaches 40% top-10 recall on elite replacements by blending the ranker with market value and the move-up hazard.',
              f'<b>Everything is live</b> at {link(SITE)}, with the code at {link(REPO)}.'])

# ---------------- page furniture ----------------
def cover(c, d):
    c.saveState(); c.setFillColor(GREEN); c.rect(0, H * 0.33, W, H * 0.67, fill=1, stroke=0); c.setFillColor(GOLD); c.rect(0, H * 0.33 - 2.2, W, 2.2, fill=1, stroke=0)
    c.setFillColor(colors.white); c.setFont('Body-Bold', 9); c.drawString(LM, H - 38 * mm, 'ANALYSIS AND SYSTEMS OF BIG DATA   |   COURSE PROJECT')
    c.setFont('Poppins-Bold', 34); c.drawString(LM, H - 66 * mm, 'Shadow Squad'); c.setFont('Poppins-Light', 13.5); c.drawString(LM, H - 82 * mm, 'Who replaces whom? Ranking likely replacements'); c.drawString(LM, H - 89.5 * mm, "across Europe's top five football leagues")
    c.setFont('Body', 10.5); c.drawString(LM, H - 104 * mm, 'Live website:  ' + SITE); c.linkURL(SITE, (LM, H - 106 * mm, LM + 110 * mm, H - 100 * mm)); c.drawString(LM, H - 111 * mm, 'Source code:   ' + REPO); c.linkURL(REPO, (LM, H - 113 * mm, LM + 110 * mm, H - 107 * mm))
    c.setFillColor(GOLD); c.roundRect(LM, H * 0.33 + 16 * mm, 70 * mm, 8.5 * mm, 4, fill=1, stroke=0); c.setFillColor(colors.white); c.setFont('Body-Bold', 9.5); c.drawString(LM + 5 * mm, H * 0.33 + 19 * mm, 'Final Report   |   December 2026')
    y = H * 0.33 - 20 * mm; c.setFillColor(GREEN); c.setFont('Poppins-Bold', 11); c.drawString(LM, y, 'Team members'); y -= 4 * mm; c.setStrokeColor(GREEN); c.setLineWidth(1.4); c.line(LM, y, LM + 96 * mm, y); y -= 5.5 * mm
    c.setFont('Body-Bold', 7.5); c.setFillColor(INK2); c.drawString(LM + 3 * mm, y, 'NAME'); c.drawRightString(LM + 93 * mm, y, 'ROLL NUMBER'); y -= 3 * mm
    for i, (nm, roll) in enumerate(TEAM):
        c.setFillColor(CREAM if i % 2 == 0 else colors.white); c.rect(LM, y - 7.2 * mm, 96 * mm, 8.6 * mm, fill=1, stroke=0); c.setFillColor(INK); c.setFont('Poppins-Medium', 10.5); c.drawString(LM + 3 * mm, y - 4.4 * mm, nm)
        c.setFillColor(GREEN); c.setFont('Poppins-Bold', 10.5); c.drawRightString(LM + 93 * mm, y - 4.4 * mm, roll); y -= 8.6 * mm
    c.setFillColor(INK2); c.setFont('Body', 8.8); c.drawString(LM, 20 * mm, 'Indian Institute of Information Technology, Design and Manufacturing (IIITDM) Kancheepuram'); c.drawString(LM, 15.5 * mm, 'Department of Computer Science and Engineering'); c.restoreState()
def page(c, d):
    c.saveState(); c.setFillColor(GREEN); c.rect(0, H - 10.5 * mm, W, 10.5 * mm, fill=1, stroke=0); c.setFillColor(GOLD); c.rect(0, H - 11.3 * mm, W, 0.8 * mm, fill=1, stroke=0)
    c.setFillColor(colors.white); c.setFont('Body-Bold', 8.8); c.drawString(LM, H - 6.6 * mm, 'SHADOW SQUAD'); c.setFont('Body', 8.8); c.drawRightString(W - LM, H - 6.6 * mm, 'shadowstrikers.vercel.app   |   Final Report')
    c.setStrokeColor(RULE); c.setLineWidth(0.6); c.line(LM, 14 * mm, W - LM, 14 * mm); c.setFillColor(INK2); c.setFont('Body', 8.4); c.drawString(LM, 9.6 * mm, '  ·  '.join(nm for nm, _ in TEAM)); c.setFillColor(GREEN); c.setFont('Body-Bold', 9); c.drawRightString(W - LM, 9.6 * mm, str(d.page)); c.restoreState()

out = f'{ROOT}/report/Shadow_Squad_Final_Report.pdf'
doc = BaseDocTemplate(out, pagesize=A4, title='Shadow Squad: Final Report', author=', '.join(nm for nm, _ in TEAM), leftMargin=LM, rightMargin=LM)
doc.addPageTemplates([PageTemplate('cover', [Frame(LM, 20 * mm, CW, H - 40 * mm, id='c')], onPage=cover), PageTemplate('body', [Frame(LM, 18 * mm, CW, H - 34 * mm, id='b', leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)], onPage=page)])
doc.build([NextPageTemplate('body'), PageBreak()] + S)
print('wrote', out)
