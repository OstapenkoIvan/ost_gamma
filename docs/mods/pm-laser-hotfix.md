# Ost — PM Laser Hotfix

**Исходники:** `src/pmfix/` (один DLTX-файл).

Вылет m_Motions.size у ПМ с китом и лазером (GIMP 461): HUD-модели несовместимы со скелетом анимаций 3DSS. Фикс: item_visual → wpn_pm_custom_hud.ogf (3DSS) с прицельными смещениями 3DSS.
