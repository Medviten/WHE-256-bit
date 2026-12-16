// The Magic Mirror (modpak F-161): using it turns the Turtle World aura on or off, and every character gets one at
// login while they have none (bank included). Without F-161 in the manifest the item does not exist and nothing happens.

#include "ObjectMgr.h"
#include "Player.h"
#include "ScriptMgr.h"
#include "SpellScript.h"

namespace
{
    enum MagicMirror : uint32
    {
        ItemMagicMirror  = 1619000,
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

    class MagicMirrorPlayerScript : public PlayerScript
    {
    public:
        MagicMirrorPlayerScript() : PlayerScript("whe_magic_mirror_player") { }

        void OnPlayerLogin(Player* player) override
        {
            if (!sObjectMgr->GetItemTemplate(ItemMagicMirror) || player->HasItemCount(ItemMagicMirror, 1, true))
                return;

            player->AddItem(ItemMagicMirror, 1);
        }
    };
}

void AddSC_turtle_mirror()
{
    RegisterSpellScript(spell_whe_magic_mirror);
    new MagicMirrorPlayerScript();
}
