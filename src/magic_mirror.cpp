// The mirrors Narkk sells in Booty Bay: using one turns its world's phase aura on or off.
// Magic Mirror (modpak F-161, item 1619000, spell 14999018): Turtle World, aura 14999017.
// Cataclysm Mirror (modpak F-153, item 1539000, spell 14999019): Cataclysm World, aura 153001.
// Without the modpak in the manifest its item and spell do not exist and nothing happens.

#include "Player.h"
#include "ScriptMgr.h"
#include "SpellInfo.h"
#include "SpellScript.h"

namespace
{
    uint32 MirrorAura(uint32 spellId)
    {
        switch (spellId)
        {
            case 14999018: return 14999017;
            case 14999019: return 153001;
            default:       return 0;
        }
    }

    class spell_whe_magic_mirror : public SpellScript
    {
        PrepareSpellScript(spell_whe_magic_mirror);

        void HandleDummy(SpellEffIndex /*effIndex*/)
        {
            Player* player = GetCaster() ? GetCaster()->ToPlayer() : nullptr;
            uint32 aura = MirrorAura(GetSpellInfo()->Id);
            if (!player || !aura)
                return;

            if (player->HasAura(aura))
                player->RemoveAurasDueToSpell(aura);
            else
                player->CastSpell(player, aura, true);
        }

        void Register() override
        {
            OnEffectHit += SpellEffectFn(spell_whe_magic_mirror::HandleDummy, EFFECT_0, SPELL_EFFECT_DUMMY);
        }
    };
}

void AddSC_magic_mirror()
{
    RegisterSpellScript(spell_whe_magic_mirror);
}
