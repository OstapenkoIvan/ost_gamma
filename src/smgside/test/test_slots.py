# Тест: грузит всю систему конфигов как движок (ltx.py), с модом и без, и сравнивает все секции оружия.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../../tools/gear'))
import ltx
MOD = os.path.abspath(os.path.join(os.path.dirname(__file__), '../mod/gamedata'))
FAM = ('wpn_mp9', 'wpn_mp5_nimble', 'wpn_kiparis')

def load(with_mod):
    orig = ltx.VFS.__init__
    def init(self):
        orig(self)
        if with_mod:
            for dp, dn, fn in os.walk(MOD):
                for f in fn:
                    a = os.path.join(dp, f)
                    self.files[os.path.relpath(a, MOD).lower()] = (a, 'Ost SMG Sidearm')
            self._sorted = sorted(self.files)
    ltx.VFS.__init__ = init
    try:
        return ltx.Ini(ltx.VFS(), 'configs/system.ltx')
    finally:
        ltx.VFS.__init__ = orig

a, b = load(False), load(True)
err = 0; moved = []
for s in sorted(b.secs if hasattr(b, 'secs') else b.data):
    if not s.startswith('wpn_') or s.endswith('_hud'):
        continue
    da, db = a.sec(s) or {}, b.sec(s) or {}
    diff = {k for k in set(da) | set(db) if da.get(k) != db.get(k)}
    fam = any(s == f or s.startswith(f + '_') for f in FAM)
    if fam and b.get(s, 'kind', '').startswith('w_smg'):
        if b.get(s, 'slot') != '1' or diff - {'slot'}:
            err += 1; print('ОШИБКА', s, diff, b.get(s, 'slot'))
        else:
            moved.append(s)
    elif diff:
        err += 1; print('ЛИШНЕЕ ИЗМЕНЕНИЕ', s, diff)
for f in FAM:
    if f not in moved:
        err += 1; print('НЕ ПЕРЕНЕСЁН', f)
print('перенесено секций:', len(moved), '| ошибок:', err)
sys.exit(1 if err else 0)
