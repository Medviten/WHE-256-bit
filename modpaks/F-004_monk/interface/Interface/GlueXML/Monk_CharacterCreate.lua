--[[
    The Monk class (F-004, class 10) in Character Creation: a button and the class's texts.
    Buttons follow ChrClasses.dbc's order, so the Monk (between Warlock and Druid) would take a stock slot and push the
    Druid off the grid. Its button goes above the top row's middle instead, and the other classes keep the stock slots.
    This file lays out F-100's Hero (above the left end) and F-172's Demon Hunter (above the right end) too, so load it
    after their lines in GlueXML.toc when you have them. The class has no cell in the class icon atlas, so its button
    and big icon use MoP's class icon when the client has it, else a staff.
--]]

local MONK_ICONS = { "Interface\\Icons\\ClassIcon_Monk", "Interface\\Icons\\INV_Staff_02" };

if ( MAX_CLASSES_PER_RACE < 13 ) then
    MAX_CLASSES_PER_RACE = 13;
end
CLASS_ICON_TCOORDS["MONK"] = {0.07, 0.93, 0.07, 0.93};

CLASS_MONK = "Monks are masters of unarmed combat and the inner energy called chi. They can brew their way through any blow as a tank, mend allies with mists as a healer, or strike with lightning fists.";
CLASS_MONK_FEMALE = CLASS_MONK;
CLASS_INFO_MONK0 = "- Role: Tank, Healer, Damage";
CLASS_INFO_MONK1 = "- Light Armor (Leather)";
CLASS_INFO_MONK2 = "- Fights with fist weapons, staves and one-handed weapons";
CLASS_INFO_MONK3 = "- Builds Chi with Jab, spends it on finishing moves";
CLASS_INFO_MONK4 = "- Uses energy and Chi as resources";
MONK_DISABLED = "Monk\nGoblins and Worgen can't become Monks.";

for i=11, MAX_CLASSES_PER_RACE do
    if ( not _G["CharacterCreateClassButton"..i] ) then
        local button = CreateFrame("CheckButton", "CharacterCreateClassButton"..i, CharacterCreateClassButton10:GetParent(), "CharacterCreateClassButtonTemplate");
        button:SetID(i);
        button:Hide();
    end
end

-- The stock slots: where CharacterCreate.xml puts the ten class buttons, read when this file loads (the scripts move
-- buttons only when the class list is built). An anchor to another class button names the slot that button stands in.
local slots = {};
local slotOf = {};
for i=1, 10 do
    slotOf[_G["CharacterCreateClassButton"..i]] = i;
end
for i=1, 10 do
    local point, relativeTo, relativePoint, x, y = _G["CharacterCreateClassButton"..i]:GetPoint(1);
    slots[i] = {point, slotOf[relativeTo] or relativeTo, relativePoint, x, y};
end

local normalTexture = CharacterCreateClassButton1NormalTexture:GetTexture();
local pushedTexture = CharacterCreateClassButton1PushedTexture:GetTexture();
local classIcon = CharacterCreateClassIcon:GetTexture();

local function SetIcon(texture)
    for _, icon in ipairs(MONK_ICONS) do
        if ( texture:SetTexture(icon) ) then
            return;
        end
    end
end

local originalEnumerateClasses = CharacterCreateEnumerateClasses;
function CharacterCreateEnumerateClasses(...)
    originalEnumerateClasses(...);

    local index = 1;
    local extra = {};
    local slotButtons = {};
    for i=1, select("#", ...), 3 do
        local classButton = _G["CharacterCreateClassButton"..index];
        local file = strupper(select(i+1, ...) or "");
        if ( file == "MONK" ) then
            SetIcon(_G["CharacterCreateClassButton"..index.."NormalTexture"]);
            SetIcon(_G["CharacterCreateClassButton"..index.."PushedTexture"]);
            extra[file] = classButton;
        elseif ( file == "HERO" or file == "DEMONHUNTER" ) then
            extra[file] = classButton; -- F-100's and F-172's scripts have set their icons
        else
            -- a button that showed the Monk before the race changed gets the class atlas back
            _G["CharacterCreateClassButton"..index.."NormalTexture"]:SetTexture(normalTexture);
            _G["CharacterCreateClassButton"..index.."PushedTexture"]:SetTexture(pushedTexture);
            if ( #slotButtons < #slots ) then
                table.insert(slotButtons, classButton);
            end
        end
        index = index + 1;
    end

    -- Clear every anchor first, so no button is left anchored to one that is about to be anchored to it.
    for i=1, MAX_CLASSES_PER_RACE do
        _G["CharacterCreateClassButton"..i]:ClearAllPoints();
    end
    for slot, slotButton in ipairs(slotButtons) do
        local anchor = slots[slot];
        local relativeTo = anchor[2];
        if ( type(relativeTo) == "number" ) then
            relativeTo = slotButtons[relativeTo];
        end
        slotButton:SetPoint(anchor[1], relativeTo, anchor[3], anchor[4], anchor[5]);
    end
    -- above the top row's left end, middle and right end
    local parent = CharacterCreateClassButton1:GetParent();
    for file, column in pairs({ HERO = 1, MONK = 3, DEMONHUNTER = 5 }) do
        local button = extra[file];
        if ( button ) then
            local below = slotButtons[math.min(column, #slotButtons)];
            if ( below ) then
                button:SetPoint("BOTTOM", below, "TOP", 0, 6);
            else
                button:SetPoint("BOTTOM", parent, "BOTTOM", 0, 6);
            end
        end
    end
end

local originalSetCharacterClass = SetCharacterClass;
function SetCharacterClass(id)
    originalSetCharacterClass(id);

    local _, classFileName = GetSelectedClass();
    if ( classFileName == "MONK" ) then
        SetIcon(CharacterCreateClassIcon);
    elseif ( classFileName ~= "HERO" and classFileName ~= "DEMONHUNTER" ) then
        CharacterCreateClassIcon:SetTexture(classIcon);
    end
end
