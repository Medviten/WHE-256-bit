void Add_Worgoblin();
void AddSC_mod_race_costumes();
void AddSC_kyrian_hover();
void AddSC_kyrian_racials();
void AddSC_venthyr_racials();
void AddSC_starting_pet();
void AddSC_turtle_mirror();

// AzerothCore calls Add<module folder name, '-' as '_'>Scripts(): the repository's own name (WHE-256-bit)...
void AddWHE_256_bitScripts()
{
    Add_Worgoblin();
    AddSC_kyrian_hover();
    AddSC_kyrian_racials();
    AddSC_venthyr_racials();
    AddSC_starting_pet();
    AddSC_turtle_mirror();
}

// ...or the module's former name, for installs whose folder is still called mod-worgoblin-high-elf
void Addmod_worgoblin_high_elfScripts()
{
    AddWHE_256_bitScripts();
}
