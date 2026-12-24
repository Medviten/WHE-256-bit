--[[
    The Monk (WHE F-004, class 10) in the stock frames, and its Chi.

    Chi is the player's power slot 4, Happiness on hunter pets, which the client shows divided by 1000: the server keeps
    it in thousandths (a Monk has 4000, 5000 with Ascension), so UnitPower("player", 4) and spell costs read in whole Chi.
--]]

-- Stock tables are keyed by class token and have no entry for this one. Other players can be Monks, so always add it.
RAID_CLASS_COLORS["MONK"] = { r = 0.00, g = 1.00, b = 0.59 }; -- retail's class colour, 00FF96
CLASS_ICON_TCOORDS["MONK"] = { 0.75, 1, 0.75, 1 }; -- an empty cell of UI-Classes-Circles

-- Spell tooltips name a slot 4 cost by this string, which the stock strings lack (no player spell cost Happiness)
HAPPINESS_COST = "%d Chi";
CHI = "Chi";

local _, playerClass = UnitClass("player");
if ( playerClass ~= "MONK" ) then
    return;
end

local CHI_POWER = 4;
local MAX_ORBS = 5;

-- Chi orbs under the player frame, as combo points are drawn on the target frame
local frame = CreateFrame("Frame", "MonkChiFrame", PlayerFrame);
frame:SetWidth(MAX_ORBS * 18);
frame:SetHeight(18);
frame:SetPoint("TOP", PlayerFrame, "BOTTOM", 50, 24);
local orbs = {};
for i=1, MAX_ORBS do
    local orb = frame:CreateTexture(nil, "ARTWORK");
    orb:SetTexture("Interface\\ComboFrame\\ComboPoint");
    orb:SetTexCoord(0, 0.375, 0, 1);
    orb:SetWidth(12);
    orb:SetHeight(16);
    orb:SetPoint("LEFT", frame, "LEFT", (i - 1) * 18, 0);
    orbs[i] = orb;
end

local function MonkChiFrame_Update()
    local chi, maxChi = UnitPower("player", CHI_POWER), UnitPowerMax("player", CHI_POWER);
    for i=1, MAX_ORBS do
        if ( i > maxChi ) then
            orbs[i]:Hide();
        else
            orbs[i]:Show();
            orbs[i]:SetVertexColor(i <= chi and 0 or 0.25, i <= chi and 1 or 0.25, i <= chi and 0.59 or 0.25);
        end
    end
end

frame:RegisterEvent("PLAYER_ENTERING_WORLD");
frame:RegisterEvent("UNIT_HAPPINESS");
frame:RegisterEvent("UNIT_MAXHAPPINESS");
frame:SetScript("OnEvent", function(self, event, unit)
    if ( event == "PLAYER_ENTERING_WORLD" or unit == "player" ) then
        MonkChiFrame_Update();
    end
end);
-- shortcut: the Happiness events may only fire for pets, so a timer redraws too; drop it once tested in game
local elapsedTotal = 0;
frame:SetScript("OnUpdate", function(self, elapsed)
    elapsedTotal = elapsedTotal + elapsed;
    if ( elapsedTotal > 0.2 ) then
        elapsedTotal = 0;
        MonkChiFrame_Update();
    end
end);
