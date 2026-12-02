# mod-worgoblin-high-elf
## F-154_ahbot-auctions

### Features
- [mod-ah-bot](https://github.com/azerothcore/mod-ah-bot) keeps 5000 auctions up in each auction house instead of its
  default 250 (world SQL)
- Its buyer looks at up to 60 player auctions per bidding interval instead of 1, so one overpriced auction no longer
  blocks it (world SQL)
- No DBC changes, no core patch, nothing for the client

### Requirements
- mod-ah-bot, with its `mod_auctionhousebot` table in the world database. Without it, the SQL fails
- When build-dbc.sh rebuilds the world database from a dump (`EXTRA_SQL_DUMPS`), the dump must have the table: the
  module only creates it when the worldserver starts, after the deploy. Add the module's tables to the dump with
  `updates` rows for `mod_auctionhousebot.sql`, `auctionhousebot_professionItems.sql` and
  `z_filter_disabled_and_trash.sql` (state `MODULE`, empty hash). With `Updates.AllowRehash = 1` the updater then only
  records their hashes instead of running the module's SQL, whose `DROP TABLE` would undo this modpak

### World SQL
- `sql/db-world/base/[F-154]_ahbot_auction_count.sql` sets `minitems` and `maxitems` to 5000 for the Alliance (2),
  Horde (6) and Neutral (7) auction houses. With `AllowTwoSide.Interaction.Auction = 1` every player uses the Neutral
  house, and the bot fills only that one. Change the number in the file for a different count.
- It also sets `buyerbidsperinterval` to 60 for the same houses. The buyer takes player auctions in auction id order
  and stops after that many per interval (every `buyerbiddinginterval` minutes). With the default 1, it looked at the
  oldest auction only, so one priced above what it pays (`buyerprice<quality>` times the vendor sell price) blocked
  every later auction until it sold or expired.
- The same changes can be made live with the console commands `ahbotoptions maxitems 7 5000`,
  `ahbotoptions minitems 7 5000` and `ahbotoptions bidsperinterval 7 60`, which write the same table. The modpak keeps it when build-dbc.sh rebuilds the world
  database from a dump (`EXTRA_SQL_DUMPS`), which would otherwise restore the dump's values.
- The bot lists up to `AuctionHouseBot.ItemsPerCycle` auctions per update cycle (200 by default), so filling up to
  5000 takes a while after a restart.
