import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
import formation as FM


def test_full_squad_plays_433_in_position():
    pos = ['LB', 'CB', 'CB', 'RB', 'CDM', 'CM', 'CM', 'LW', 'ST', 'RW']
    form, slot, open_ = FM.line_up(pos, [3000] * 10)
    assert form == '4-3-3' and not open_ and all(FM.FORMATIONS[form][k][0] == p for k, p in zip(slot, pos))


def test_attacker_never_defends_and_regular_starts():
    pos = ['LB', 'CB', 'CB', 'CDM', 'CM', 'CM', 'LW', 'ST', 'RW', 'RW']      # no right-back, two right wingers
    form, slot, open_ = FM.line_up(pos, [3000] * 9 + [900])
    roles = {i: FM.FORMATIONS[form][k][0] for i, k in enumerate(slot) if k >= 0}
    assert all(roles.get(i) not in FM.DEF for i, p in enumerate(pos) if p in FM.ATT)
    assert [FM.FORMATIONS[form][k][0] for k in open_] == ['RB'] and slot[9] == -1      # the slot stays open; the 900-minute winger sits
