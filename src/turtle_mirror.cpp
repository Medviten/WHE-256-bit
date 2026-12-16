// The Magic Mirror (modpak F-161, item 1619000, sold by Narkk in Booty Bay): using it turns the Turtle World aura on or
// off. Without F-161 in the manifest the item and spell do not exist and nothing happens.

#include "Player.h"
#include "ScriptMgr.h"
#include "SpellScript.h"

namespace
{
    enum MagicMirror : uint32
    {
        SpellTurtleWorld = 14999017
    };

    class spell_whe_magic_mirror : public SpellScript
    {
        PrepareSpellScript(spell_whe_magic_mirror);

        void HandleDummy(SpellEffIndex /*effIndex*/)
        {
            Player* player = GetCaster() ? GetCaster()->ToPlayer() : nullptr;
            if (!player)
                return;

            if (player->HasAura(SpellTurtleWorld))
                player->RemoveAurasDueToSpell(SpellTurtleWorld);
            else
                player->CastSpell(player, SpellTurtleWorld, true);
        }

        void Register() override
        {
            OnEffectHit += SpellEffectFn(spell_whe_magic_mirror::HandleDummy, EFFECT_0, SPELL_EFFECT_DUMMY);
        }
    };
}

void AddSC_turtle_mirror()
{
    RegisterSpellScript(spell_whe_magic_mirror);
}
