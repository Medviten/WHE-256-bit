-- mod-ah-bot keeps 5000 auctions up in each auction house (its default is 250). Each house's
-- minitems and maxitems are both set, so the bot refills to 5000 and never lists more.
-- Auction houses: 2 Alliance, 6 Horde, 7 Neutral. With AllowTwoSide.Interaction.Auction = 1
-- every player uses the Neutral house, and the bot fills only that one.
UPDATE `mod_auctionhousebot` SET `minitems` = 5000, `maxitems` = 5000 WHERE `auctionhouse` IN (2, 6, 7);

-- The buyer looks at up to 60 player auctions per bidding interval (default 1). It takes them in
-- auction id order, so with 1 a single auction priced above what it pays blocks every later one
-- until it sells or expires.
UPDATE `mod_auctionhousebot` SET `buyerbidsperinterval` = 60 WHERE `auctionhouse` IN (2, 6, 7);
